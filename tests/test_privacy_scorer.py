import json
from pathlib import Path
from src.privacy_scorer import (
    WalletSnapshot,
    score_wallet_privacy,
    is_round_stablecoin_amount,
    estimate_anomapay_v2_economics,
)


def test_zero_activity_wallet_is_low_risk():
    snap = WalletSnapshot(address="0x0", bnb_balance=0.0, usdt_balance=0.0, usdc_balance=0.0, tx_count=0)
    rep = score_wallet_privacy(snap)
    assert rep.exposure_score == 0
    assert rep.risk_tier == "LOW"
    assert rep.post_anomapay_score == 0


def test_high_exposure_treasury_wallet_critical():
    snap = WalletSnapshot(
        address="0xTreasury",
        bnb_balance=10.0,
        usdt_balance=25000.0,
        usdc_balance=5000.0,
        tx_count=600,
        repeat_counterparties=8,
        round_amount_transfers=10,
        public_approvals=4,
    )
    rep = score_wallet_privacy(snap)
    assert rep.exposure_score == 100
    assert rep.risk_tier == "CRITICAL"
    assert rep.post_anomapay_score <= 15
    assert rep.exposure_reduction_pct >= 85.0
    assert len(rep.recommendations) >= 3


def test_anomapay_always_reduces_or_preserves_score():
    for tx in [1, 20, 150, 800]:
        snap = WalletSnapshot(
            address="0xTest",
            bnb_balance=1.5,
            usdt_balance=800.0,
            usdc_balance=200.0,
            tx_count=tx,
            repeat_counterparties=3,
            round_amount_transfers=2,
            public_approvals=2,
        )
        rep = score_wallet_privacy(snap)
        assert 0 <= rep.post_anomapay_score <= rep.exposure_score <= 100


def test_round_stablecoin_detection():
    assert is_round_stablecoin_amount(100.0) is True
    assert is_round_stablecoin_amount(500.0) is True
    assert is_round_stablecoin_amount(25.0) is True
    assert is_round_stablecoin_amount(137.4281) is False
    assert is_round_stablecoin_amount(0.5) is False


def test_v2_economics_benchmarks():
    econ = estimate_anomapay_v2_economics(gas_price_gwei=0.05, bnb_price_usd=600.0)
    assert econ["v2_latency_sec"] == 13.0
    assert econ["speedup_factor"] == 2.0
    assert econ["v2_typical_gas_units"] < econ["v1_gas_units"]
    assert econ["v2_best_gas_units"] < econ["v2_typical_gas_units"]
    assert econ["v2_typical_cost_usd"] < econ["v1_cost_usd"]


def test_live_bsc_telemetry_json_exists_and_valid():
    p = Path(__file__).resolve().parent.parent / "data" / "live_bsc_telemetry.json"
    assert p.exists()
    data = json.loads(p.read_text())
    assert data["chain_id"] == 56
    assert data["total_transactions"] > 0
    assert data["block_range"]["count"] == 20
    assert data["privacy_exposure_metrics"]["unique_senders_exposed"] > 0
