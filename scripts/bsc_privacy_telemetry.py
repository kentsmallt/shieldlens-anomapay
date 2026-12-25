#!/usr/bin/env python3
"""
Read-only BNB Smart Chain Mainnet Privacy Exposure Telemetry Collector.
Zero keys, zero transactions, zero gas. Queries public BSC JSON-RPC endpoints.
"""
import json
from pathlib import Path
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone

RPC_URLS = [
    "https://bsc-dataseed.binance.org/",
    "https://bsc-rpc.publicnode.com",
    "https://bsc-dataseed1.defibit.io/",
]

# Well-known BSC mainnet ERC-20 contracts (lowercased)
KNOWN_TOKENS = {
    "0x55d398326f99059ff775485246999027b3197955": ("USDT", 18),
    "0x8ac76a51cc950d9822d68b83fe1ad97b32cd580d": ("USDC", 18),
    "0xbb4cdb9cbd36b01bd1cbaebf2de08d9173bc095c": ("WBNB", 18),
    "0xe9e7cea3dedca5984780bafc599bd69add087d56": ("BUSD", 18),
    "0x2170ed0880ac9a755fd29b2688956bd959f933f8": ("ETH", 18),
    "0x7130d2a12b9bcbfae4f2634d864a1ee1ce3ead9c": ("BTCB", 18),
}

TRANSFER_SIG = "0xa9059cbb"  # ERC-20 transfer(address,uint256)
TRANSFER_FROM_SIG = "0x23b872dd"  # ERC-20 transferFrom(address,address,uint256)
APPROVE_SIG = "0x095ea7b3"

def rpc_call(method, params):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    last_err = None
    for url in RPC_URLS:
        try:
            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json", "User-Agent": "ShieldLens-AnomaPay/1.0"},
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode())
                if "result" in data and data["result"] is not None:
                    return data["result"], url
        except Exception as e:
            last_err = e
    raise RuntimeError(f"All BSC RPC endpoints failed for {method}: {last_err}")

def main():
    latest_hex, rpc_used = rpc_call("eth_blockNumber", [])
    latest_block = int(latest_hex, 16)
    gas_price_hex, _ = rpc_call("eth_gasPrice", [])
    gas_price_wei = int(gas_price_hex, 16)
    gas_price_gwei = gas_price_wei / 1e9

    num_blocks = 20
    blocks = []
    total_txs = 0
    native_transfers = 0
    erc20_direct_transfers = 0
    erc20_approvals = 0
    contract_calls = 0
    stablecoin_txs = 0
    token_counts = Counter()
    senders = Counter()
    receivers = Counter()
    pairs = Counter()
    round_stable_amounts = 0
    total_stable_decoded = 0
    block_timestamps = []

    for offset in range(num_blocks):
        blk_num = latest_block - offset
        blk, _ = rpc_call("eth_getBlockByNumber", [hex(blk_num), True])
        if not blk:
            continue
        ts = int(blk["timestamp"], 16)
        block_timestamps.append(ts)
        txs = blk.get("transactions", [])
        blocks.append({"number": blk_num, "timestamp": ts, "tx_count": len(txs), "gas_used": int(blk["gasUsed"], 16)})
        total_txs += len(txs)

        for tx in txs:
            frm = (tx.get("from") or "").lower()
            to = (tx.get("to") or "").lower()
            inp = (tx.get("input") or "0x").lower()
            val = int(tx.get("value", "0x0"), 16)

            if frm:
                senders[frm] += 1
            if to:
                receivers[to] += 1
            if frm and to:
                pairs[(frm, to)] += 1

            if inp == "0x" or len(inp) <= 2:
                native_transfers += 1
            else:
                contract_calls += 1
                selector = inp[:10]
                if selector == TRANSFER_SIG:
                    erc20_direct_transfers += 1
                    if to in KNOWN_TOKENS:
                        sym, dec = KNOWN_TOKENS[to]
                        token_counts[sym] += 1
                        if sym in ("USDT", "USDC", "BUSD"):
                            stablecoin_txs += 1
                            # Decode amount from calldata (bytes 36..68 -> hex chars 74..138)
                            if len(inp) >= 138:
                                raw_amt = int(inp[74:138], 16) / (10 ** dec)
                                total_stable_decoded += 1
                                if raw_amt >= 1 and abs(raw_amt - round(raw_amt)) < 1e-6:
                                    round_stable_amounts += 1
                elif selector == APPROVE_SIG:
                    erc20_approvals += 1
                elif to in KNOWN_TOKENS:
                    sym, _ = KNOWN_TOKENS[to]
                    token_counts[sym] += 1

    block_timestamps.sort()
    span_sec = max(1, block_timestamps[-1] - block_timestamps[0]) if len(block_timestamps) >= 2 else num_blocks * 0.75
    avg_block_time = round(span_sec / max(1, len(block_timestamps) - 1), 3)

    repeat_senders = sum(1 for _, c in senders.items() if c >= 2)
    repeat_pairs = sum(1 for _, c in pairs.items() if c >= 2)
    exposed_payment_txs = native_transfers + erc20_direct_transfers

    summary = {
        "collected_at_utc": datetime.now(timezone.utc).isoformat(),
        "rpc_endpoint": rpc_used,
        "chain_id": 56,
        "chain_name": "BNB Smart Chain Mainnet",
        "block_range": {"start": latest_block - num_blocks + 1, "end": latest_block, "count": len(blocks)},
        "time_span_seconds": span_sec,
        "avg_block_time_seconds": avg_block_time,
        "gas_price_gwei": round(gas_price_gwei, 4),
        "total_transactions": total_txs,
        "tx_breakdown": {
            "native_bnb_transfers": native_transfers,
            "erc20_direct_transfers": erc20_direct_transfers,
            "erc20_approvals": erc20_approvals,
            "other_contract_calls": contract_calls - erc20_direct_transfers - erc20_approvals,
        },
        "privacy_exposure_metrics": {
            "public_direct_payment_txs": exposed_payment_txs,
            "public_direct_payment_pct": round(100.0 * exposed_payment_txs / max(1, total_txs), 2),
            "unique_senders_exposed": len(senders),
            "unique_receivers_exposed": len(receivers),
            "repeat_senders_in_window": repeat_senders,
            "repeat_counterparty_pairs": repeat_pairs,
            "known_stablecoin_direct_transfers": stablecoin_txs,
            "round_number_stablecoin_transfers": round_stable_amounts,
            "round_number_stablecoin_pct": round(100.0 * round_stable_amounts / max(1, total_stable_decoded), 2),
            "known_token_hits": dict(token_counts),
        },
        "anomapay_v2_benchmarks": {
            "v1_typical_latency_sec": 26,
            "v2_typical_latency_sec": 13,
            "v2_gas_reduction_typical_pct": 35,
            "v2_gas_reduction_max_pct": 60,
            "bsc_tvl_usd_defillama": 3719202694,
            "supported_tokens": ["USDC", "USDT", "USDT0", "ETH", "XAUm", "MON", "STABLE", "WBTC", "XAN"],
        },
        "blocks": blocks,
    }

    out_path = Path(__file__).resolve().parent.parent / "data" / "live_bsc_telemetry.json"
    with open(out_path, "w") as f:
        json.dump(summary, f, indent=2)

    print(json.dumps({k: v for k, v in summary.items() if k != "blocks"}, indent=2))

if __name__ == "__main__":
    main()
