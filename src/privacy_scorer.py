"""
ShieldLens for AnomaPay — Deterministic On-Chain Privacy Exposure Scorer & V2 Shielding Simulator.
Strictly read-only: no private keys, no signing, no transactions, $0 gas.
"""
from dataclasses import dataclass, asdict
from typing import Dict, List


@dataclass
class WalletSnapshot:
    address: str
    bnb_balance: float
    usdt_balance: float
    usdc_balance: float
    tx_count: int
    repeat_counterparties: int = 0
    round_amount_transfers: int = 0
    public_approvals: int = 0


@dataclass
class PrivacyReport:
    address: str
    exposure_score: int  # 0 (private) -> 100 (maximally exposed)
    risk_tier: str
    dimensions: Dict[str, int]
    post_anomapay_score: int
    exposure_reduction_pct: float
    recommendations: List[str]


def is_round_stablecoin_amount(amount: float) -> bool:
    """Detect human-chosen round stablecoin amounts (e.g., 50, 100, 500, 1000 USDT)."""
    if amount < 1.0:
        return False
    return abs(amount - round(amount)) < 1e-6 and (
        round(amount) % 5 == 0 or round(amount) % 10 == 0 or amount <= 100
    )


def score_wallet_privacy(snapshot: WalletSnapshot) -> PrivacyReport:
    """
    Compute a transparent 0-100 privacy exposure score across 5 dimensions (max 20 pts each).
    Higher score = more financial history publicly linkable on BNB Smart Chain.
    """
    total_stable = max(0.0, snapshot.usdt_balance) + max(0.0, snapshot.usdc_balance)
    total_value_proxy = max(0.0, snapshot.bnb_balance) * 600.0 + total_stable

    # 1. Public Balance Exposure (0..20)
    if total_value_proxy >= 10_000:
        d_balance = 20
    elif total_value_proxy >= 1_000:
        d_balance = 15
    elif total_value_proxy >= 100:
        d_balance = 10
    elif total_value_proxy > 0:
        d_balance = 5
    else:
        d_balance = 0

    # 2. Activity & History Footprint (0..20)
    if snapshot.tx_count >= 500:
        d_history = 20
    elif snapshot.tx_count >= 100:
        d_history = 16
    elif snapshot.tx_count >= 25:
        d_history = 11
    elif snapshot.tx_count >= 5:
        d_history = 6
    elif snapshot.tx_count > 0:
        d_history = 2
    else:
        d_history = 0

    # 3. Direct Stablecoin Exposure (0..20)
    if total_stable >= 5_000:
        d_stable = 20
    elif total_stable >= 500:
        d_stable = 14
    elif total_stable >= 50:
        d_stable = 9
    elif total_stable > 0:
        d_stable = 4
    else:
        d_stable = 0

    # 4. Counterparty Graph Linkability (0..20)
    d_graph = min(20, max(0, snapshot.repeat_counterparties) * 4)

    # 5. Behavioral Fingerprinting: round payments + public approvals (0..20)
    d_behavior = min(20, max(0, snapshot.round_amount_transfers) * 3 + max(0, snapshot.public_approvals) * 2)

    score = min(100, d_balance + d_history + d_stable + d_graph + d_behavior)

    if score >= 75:
        tier = "CRITICAL"
    elif score >= 50:
        tier = "HIGH"
    elif score >= 25:
        tier = "MODERATE"
    else:
        tier = "LOW"

    # Under AnomaPay V2 Shielded Pool on BNB Chain:
    # - Shielded balances, internal transfers, counterparty graph, and transfer amounts are hidden via ARM ZK proofs.
    # - Only the initial shield/unshield boundary tx remains visible onchain.
    post_score = min(score, max(4, round(d_history * 0.25 + (4 if score > 0 else 0)))) if score > 0 else 0
    reduction = round(100.0 * (score - post_score) / score, 1) if score > 0 else 0.0

    recs = []
    if d_stable >= 9:
        recs.append("Shield USDT/USDC into AnomaPay V2 on BNB Smart Chain to hide balances and payroll/vendor amounts.")
    if d_graph >= 8:
        recs.append("Use AnomaPay Pay-by-Link for recurring payouts so counterparties cannot trace your treasury graph.")
    if d_behavior >= 6:
        recs.append("Eliminate round-number ERC-20 transfer() footprints by routing routine payments through Anoma Resource Machine shielded notes.")
    if not recs:
        recs.append("Maintain privacy hygiene by shielding future stablecoin inflows with AnomaPay V2 (~13s finality, gas abstracted in USDT/USDC).")

    return PrivacyReport(
        address=snapshot.address,
        exposure_score=score,
        risk_tier=tier,
        dimensions={
            "balance_visibility": d_balance,
            "tx_history_footprint": d_history,
            "stablecoin_leakage": d_stable,
            "counterparty_linkability": d_graph,
            "behavioral_fingerprinting": d_behavior,
        },
        post_anomapay_score=post_score,
        exposure_reduction_pct=reduction,
        recommendations=recs,
    )


def estimate_anomapay_v2_economics(gas_price_gwei: float, bnb_price_usd: float = 600.0) -> Dict[str, float]:
    """
    Compare AnomaPay V1 vs V2 shielded transfer cost and latency on BNB Smart Chain.
    Benchmarks from AnomaPay V2 launch (Nov 25, 2026):
      - ~13s typical tx time (2x faster than V1 ~26s)
      - 35% typical gas reduction, up to 60% max gas reduction
    """
    v1_gas_units = 320_000
    v2_typical_gas_units = round(v1_gas_units * 0.65)  # 35% less gas
    v2_best_gas_units = round(v1_gas_units * 0.40)     # 60% less gas

    def to_usd(units: int) -> float:
        bnb_cost = (units * gas_price_gwei) / 1e9
        return round(bnb_cost * bnb_price_usd, 6)

    return {
        "gas_price_gwei": gas_price_gwei,
        "v1_gas_units": v1_gas_units,
        "v2_typical_gas_units": v2_typical_gas_units,
        "v2_best_gas_units": v2_best_gas_units,
        "v1_cost_usd": to_usd(v1_gas_units),
        "v2_typical_cost_usd": to_usd(v2_typical_gas_units),
        "v2_best_cost_usd": to_usd(v2_best_gas_units),
        "v1_latency_sec": 26.0,
        "v2_latency_sec": 13.0,
        "speedup_factor": 2.0,
    }


if __name__ == "__main__":
    import json
    sample = WalletSnapshot(
        address="0xSampleBscTreasury000000000000000000000001",
        bnb_balance=4.2,
        usdt_balance=18500.0,
        usdc_balance=4200.0,
        tx_count=312,
        repeat_counterparties=6,
        round_amount_transfers=8,
        public_approvals=5,
    )
    print(json.dumps({
        "report": asdict(score_wallet_privacy(sample)),
        "economics_at_0.05_gwei": estimate_anomapay_v2_economics(0.05),
    }, indent=2))
