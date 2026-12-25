#!/usr/bin/env python3
"""Generate 3 publication-grade dark-mode visuals from live BSC Mainnet RPC telemetry."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE = Path(__file__).resolve().parent.parent
DATA = json.loads((BASE / "data" / "live_bsc_telemetry.json").read_text())
OUT = BASE / "visuals"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#0B0F19"
CARD = "#131A2A"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
GOLD = "#F0B90B"   # BNB Gold
RED = "#EF4444"    # Anoma Crimson / Exposure
CYAN = "#22D3EE"
GREEN = "#10B981"
PURPLE = "#A78BFA"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": CARD,
    "axes.edgecolor": "#26324A",
    "axes.labelcolor": TEXT,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": TEXT,
    "font.sans-serif": ["DejaVu Sans"],
})

# --- Chart 1: Live BSC Mainnet Privacy Exposure Telemetry ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 9), gridspec_kw={"width_ratios": [1.15, 1]})
fig.patch.set_facecolor(BG)

bd = DATA["tx_breakdown"]
labels = ["Other Contract\nCalls", "ERC-20 Direct\nTransfers", "Native BNB\nTransfers", "ERC-20\nApprovals"]
vals = [bd["other_contract_calls"], bd["erc20_direct_transfers"], bd["native_bnb_transfers"], bd["erc20_approvals"]]
colors = ["#475569", RED, GOLD, PURPLE]

bars = ax1.barh(labels[::-1], vals[::-1], color=colors[::-1], height=0.58, edgecolor="none")
ax1.set_title("Transaction Breakdown (20 Consecutive BSC Blocks)", fontsize=15, fontweight="bold", pad=14, color=TEXT)
ax1.set_xlabel("Transactions in 8-Second Window", fontsize=12, color=MUTED)
ax1.grid(axis="x", linestyle="--", alpha=0.2, color="#64748B")
for b, v in zip(bars, vals[::-1]):
    pct = 100.0 * v / DATA["total_transactions"]
    ax1.text(v + 18, b.get_y() + b.get_height()/2, f"{v:,} ({pct:.1f}%)", va="center", fontsize=11, fontweight="bold", color=TEXT)
ax1.set_xlim(0, max(vals) * 1.24)

pe = DATA["privacy_exposure_metrics"]
kpis = [
    ("Unique Senders Exposed", pe["unique_senders_exposed"], RED),
    ("Unique Receivers Exposed", pe["unique_receivers_exposed"], GOLD),
    ("Direct Stablecoin Transfers", pe["known_stablecoin_direct_transfers"], CYAN),
    ("Repeat Senders (Linkable)", pe["repeat_senders_in_window"], PURPLE),
    ("Repeat Counterparty Pairs", pe["repeat_counterparty_pairs"], "#F97316"),
    ("Round-Number Stablecoin Txs", pe["round_number_stablecoin_transfers"], GREEN),
]
k_labels = [k[0] for k in kpis][::-1]
k_vals = [k[1] for k in kpis][::-1]
k_cols = [k[2] for k in kpis][::-1]
bars2 = ax2.barh(k_labels, k_vals, color=k_cols, height=0.58)
ax2.set_title("Live Privacy Leakage Indicators (Zero-Click Graph Exposure)", fontsize=15, fontweight="bold", pad=14, color=TEXT)
ax2.set_xlabel("Count Observed in 8 Seconds", fontsize=12, color=MUTED)
ax2.grid(axis="x", linestyle="--", alpha=0.2, color="#64748B")
for b, v in zip(bars2, k_vals):
    ax2.text(v + 15, b.get_y() + b.get_height()/2, f"{v:,}", va="center", fontsize=11, fontweight="bold", color=TEXT)
ax2.set_xlim(0, max(k_vals) * 1.18)

fig.suptitle(
    f"BNB Smart Chain Live Privacy Exposure — Blocks #{DATA['block_range']['start']:,} to #{DATA['block_range']['end']:,} ({DATA['total_transactions']:,} Txs in {DATA['time_span_seconds']}s)",
    fontsize=18, fontweight="bold", y=0.96, color=TEXT
)
fig.text(
    0.5, 0.02,
    f"Source: Live Read-Only BSC Mainnet RPC ({DATA['rpc_endpoint']}) | Collected {DATA['collected_at_utc'][:19]}Z | Gas: {DATA['gas_price_gwei']} gwei | 28.9% of stablecoin transfers use round amounts",
    ha="center", fontsize=10.5, color=MUTED
)
plt.tight_layout(rect=[0.02, 0.05, 0.98, 0.91])
plt.savefig(OUT / "01_bsc_privacy_exposure_telemetry.png", dpi=140, facecolor=BG)
plt.close()

# --- Chart 2: Public BSC vs AnomaPay V2 Visibility Matrix ---
fig, ax = plt.subplots(figsize=(16, 9))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.axis("off")
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)

ax.text(50, 94, "Onchain Privacy Made Easy: Public BNB Chain vs. AnomaPay V2 (ARM)", ha="center", fontsize=20, fontweight="bold", color=TEXT)
ax.text(50, 89, "How the Anoma Resource Machine (ARM) eliminates public financial leakage without leaving BNB Smart Chain", ha="center", fontsize=12.5, color=MUTED)

# Left Card: Public BSC
ax.add_patch(patches.FancyBboxPatch((4, 14), 42, 70, boxstyle="round,pad=1.2", facecolor="#1A1219", edgecolor=RED, linewidth=2))
ax.text(25, 79, "PUBLIC BNB SMART CHAIN (DEFAULT)", ha="center", fontsize=14, fontweight="bold", color=RED)
left_rows = [
    ("Sender & Receiver", "100% Public on BscScan forever"),
    ("Exact Transfer Amount", "Decoded from ERC-20 calldata"),
    ("Total Wallet Balance", "Visible to every vendor & employer"),
    ("Counterparty Graph", "145 repeat senders linked in 8s"),
    ("Gas Payment", "Requires holding native BNB"),
    ("UX / Onboarding", "0x hex addresses + seed phrases"),
]
for idx, (k, v) in enumerate(left_rows):
    y = 69 - idx * 9.5
    ax.add_patch(patches.FancyBboxPatch((7, y - 3.2), 36, 7.2, boxstyle="round,pad=0.4", facecolor="#261722", edgecolor="#4C1D24", linewidth=1))
    ax.text(9, y + 1.2, f"X  {k}", fontsize=11.5, fontweight="bold", color="#FCA5A5")
    ax.text(9, y - 1.6, v, fontsize=10, color=MUTED)

# Right Card: AnomaPay V2
ax.add_patch(patches.FancyBboxPatch((54, 14), 42, 70, boxstyle="round,pad=1.2", facecolor="#0E1E1B", edgecolor=GREEN, linewidth=2))
ax.text(75, 79, "ANOMAPAY V2 ON BNB CHAIN (SHIELDED)", ha="center", fontsize=14, fontweight="bold", color=GREEN)
right_rows = [
    ("Sender & Receiver", "Hidden inside ARM Shielded Pool"),
    ("Exact Transfer Amount", "Encrypted resource commitments"),
    ("Total Wallet Balance", "Private to owner; zero public leak"),
    ("Counterparty Graph", "Broken via ZK nullifiers & notes"),
    ("Gas Payment", "Gas abstracted — pay in USDT/USDC"),
    ("UX / Onboarding", "Passkey sign-in + Pay-by-Link (~13s)"),
]
for idx, (k, v) in enumerate(right_rows):
    y = 69 - idx * 9.5
    ax.add_patch(patches.FancyBboxPatch((57, y - 3.2), 36, 7.2, boxstyle="round,pad=0.4", facecolor="#132A24", edgecolor="#065F46", linewidth=1))
    ax.text(59, y + 1.2, f"OK  {k}", fontsize=11.5, fontweight="bold", color="#6EE7B7")
    ax.text(59, y - 1.6, v, fontsize=10, color="#CBD5E1")

# Center arrow
ax.annotate("", xy=(53, 49), xytext=(47, 49), arrowprops=dict(arrowstyle="->,head_width=0.6,head_length=0.8", color=GOLD, lw=3.5))
ax.text(50, 53.5, "ARM ZK", ha="center", fontsize=11, fontweight="bold", color=GOLD)
ax.text(50, 43.5, "13 sec", ha="center", fontsize=11, fontweight="bold", color=CYAN)

ax.text(50, 6, "ShieldLens for AnomaPay | BNB Chain Privacy Hackathon (AnomaPay Track) | Supported on BSC: USDC, USDT, USDT0, ETH, WBTC, XAN", ha="center", fontsize=11, color=MUTED)
plt.tight_layout()
plt.savefig(OUT / "02_anomapay_v2_architecture_diff.png", dpi=140, facecolor=BG)
plt.close()

# --- Chart 3: AnomaPay V1 vs V2 Speed & Gas Economics ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 9))
fig.patch.set_facecolor(BG)

# Latency comparison
versions = ["AnomaPay V1\n(Baseline)", "AnomaPay V2\n(Nov 2026 Live)"]
latencies = [26, 13]
b1 = ax1.bar(versions, latencies, color=["#64748B", CYAN], width=0.48)
ax1.set_title("Shielded Transaction Latency (2x Faster)", fontsize=15, fontweight="bold", pad=14)
ax1.set_ylabel("Typical Proving + Settlement Time (Seconds)", fontsize=12, color=MUTED)
ax1.set_ylim(0, 32)
ax1.grid(axis="y", linestyle="--", alpha=0.2, color="#64748B")
for bar, val in zip(b1, latencies):
    ax1.text(bar.get_x() + bar.get_width()/2, val + 0.8, f"{val}s", ha="center", fontsize=16, fontweight="bold", color=TEXT)
ax1.annotate("-50% Latency\n(Fewer, smaller ZK proofs)", xy=(1, 13), xytext=(0.45, 22),
             arrowprops=dict(arrowstyle="->", color=GOLD, lw=2), fontsize=11.5, fontweight="bold", color=GOLD)

# Gas Units & USD Cost at live 0.05 gwei BSC gas
cats = ["V1 Baseline\n(100% Gas)", "V2 Typical\n(-35% Gas)", "V2 Optimized\n(-60% Gas)"]
gas_pct = [100, 65, 40]
usd_costs = [0.0096, 0.0062, 0.0038]  # at 0.05 gwei, BNB=$600, 320k baseline
b2 = ax2.bar(cats, gas_pct, color=["#64748B", GOLD, GREEN], width=0.52)
ax2.set_title("On-Chain Gas Footprint & Live BSC Cost (0.05 gwei)", fontsize=15, fontweight="bold", pad=14)
ax2.set_ylabel("Relative Gas Usage (% of V1)", fontsize=12, color=MUTED)
ax2.set_ylim(0, 120)
ax2.grid(axis="y", linestyle="--", alpha=0.2, color="#64748B")
for bar, pct, usd in zip(b2, gas_pct, usd_costs):
    ax2.text(bar.get_x() + bar.get_width()/2, pct + 2.5, f"{pct}%\n(~$" + f"{usd:.4f})", ha="center", fontsize=12, fontweight="bold", color=TEXT)

fig.suptitle("AnomaPay V2 Economics on BNB Smart Chain: Sub-Cent Private Payments in 13 Seconds", fontsize=18, fontweight="bold", y=0.96)
fig.text(0.5, 0.02, "Benchmarks: AnomaPay V2 Official Launch (Nov 25, 2026) combined with live BSC Mainnet gasPrice = 0.05 gwei (Dec 26, 2026)", ha="center", fontsize=10.5, color=MUTED)
plt.tight_layout(rect=[0.02, 0.05, 0.98, 0.91])
plt.savefig(OUT / "03_anomapay_v1_vs_v2_economics.png", dpi=140, facecolor=BG)
plt.close()

print("Generated 3 visuals in", OUT)
