# ShieldLens for AnomaPay

![Tests](https://img.shields.io/badge/tests-6%20passed-10b981) [![Live Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-f59e0b)](https://kentsmallt.github.io/shieldlens-anomapay/) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> **Live Interactive App (Read-Only BSC Mainnet):** [https://kentsmallt.github.io/shieldlens-anomapay/](https://kentsmallt.github.io/shieldlens-anomapay/)

![ShieldLens Live App Preview](visuals/00_shieldlens_app_preview.png)

> **Onchain Privacy Made Easy on BNB Smart Chain** — Built for the **BNB Chain Privacy Hackathon (AnomaPay Track — $10,000 USD)**.

ShieldLens is a zero-cost, strictly read-only privacy exposure scanner, live BNB Smart Chain telemetry dashboard, and interactive **AnomaPay V2** shielding simulator powered by the **Anoma Resource Machine (ARM)**.

## Why ShieldLens?
Most BNB Chain users don't realize how much financial history a single ERC-20 `transfer()` leaks. On **2026-12-26 (UTC+8)**, our reproducible read-only scanner inspected **20 consecutive live BSC Mainnet blocks** (`#141,455,449` – `#141,455,468`, 8-second span, `0.05 gwei` gas):

| Live BSC Mainnet Metric (8-Second Window) | Observed Value | Privacy Implication |
|---|---|---|
| Total Transactions | **1,425** | High-throughput public ledger |
| Public Direct Payments (BNB + ERC-20 `transfer()`) | **389 (27.3%)** | Sender, receiver, and exact amount permanently public |
| Unique Senders / Receivers Exposed | **1,008 / 421** | Instant wallet-graph construction |
| Repeat Senders / Counterparty Pairs in 8s | **145 / 100** | Trivial address clustering |
| Direct Stablecoin Transfers (USDT / USDC) | **173** (172 USDT, 4 USDC hits) | Payroll, vendor, and OTC flows in plaintext |
| Round-Number Stablecoin Transfers | **50 (28.9%)** | Human-chosen invoice/salary fingerprints |

**AnomaPay V2** (live on BNB Smart Chain) eliminates this leakage with **~13-second shielded transactions (2× faster than V1)**, **35%–60% less gas** (~$0.004/tx at 0.05 gwei), **Passkey sign-in**, **Pay-by-Link**, and **gas abstraction** (pay fees in USDT/USDC).

### Live BSC Privacy Exposure Telemetry

![BSC Privacy Exposure Telemetry](visuals/01_bsc_privacy_exposure_telemetry.png)

## Features
1. **Live BSC Mainnet Privacy Exposure Scanner (`index.html`)**: Paste any BSC `0x...` address to query live read-only JSON-RPC (`eth_getBalance`, `eth_getTransactionCount`, USDT/USDC `balanceOf`) and compute a transparent 0–100 exposure score + **Before vs. After AnomaPay V2** leakage reduction.
2. **Interactive 4-Step AnomaPay V2 Walkthrough**: Step through Public BSC → ARM Shielding (~13s) → Private Pay-by-Link → Selective Disclosure Audit Proof.
3. **Deterministic Python Scoring Library & CLI (`src/privacy_scorer.py`)**: Clean, zero-dependency module with 6/6 passing `pytest` unit tests.
4. **Reproducible Live BSC Telemetry & Visuals**: `scripts/bsc_privacy_telemetry.py` + 3 publication-grade dark-mode charts in `visuals/` + 68s 1080p pitch video in `video/`.

## Quickstart & Verification
```bash
# 1. Run unit tests (6/6 passing)
PYTHONPATH=. pytest -v

# 2. Reproduce live BNB Smart Chain read-only telemetry (zero keys, $0 gas)
python3 scripts/bsc_privacy_telemetry.py

# 3. Run the deterministic privacy scorer CLI demo
python3 src/privacy_scorer.py

# 4. Launch the interactive web app locally
python3 -m http.server 8080
# Open http://localhost:8080/index.html
```

## License
MIT License — open source public good for the BNB Chain & AnomaPay ecosystems.
