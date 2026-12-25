# ShieldLens for AnomaPay: Technical Research & Architecture

## 1. The Onchain Privacy Problem on BNB Smart Chain
BNB Smart Chain secures **$3.72B in DeFi TVL** (DeFiLlama live API, Dec 26, 2026) and processes sub-second blocks (`0.421s` average observed across blocks `#141,455,449–#141,455,468`) at `0.05 gwei` gas. That low-cost throughput makes BSC a dominant rail for USDT/USDC payments—yet every standard ERC-20 `transfer(address,uint256)` call broadcasts:
- Exact sender and recipient addresses permanently on BscScan,
- Plaintext transfer amounts directly in calldata (`0xa9059cbb...`),
- Full historical wallet balances and repeat counterparty edges.

In our live 8-second BSC mainnet snapshot (`data/live_bsc_telemetry.json`):
- **27.3%** of all transactions (389 of 1,425) were direct public payments.
- **173** were direct USDT/USDC transfers, of which **28.9% (50 transfers)** were exact round-number stablecoin amounts—a classic heuristic used by chain-analytics clusters to fingerprint payroll, freelance payouts, and OTC settlements.
- **145 repeat senders** and **100 repeat counterparty pairs** appeared within just 8 seconds.

## 2. How AnomaPay V2 Solves This Natively on BNB Chain
Rather than forcing users to bridge to an isolated privacy chain, **AnomaPay V2** deploys the **Anoma Resource Machine (ARM)** directly on BNB Smart Chain (Chain ID 56) alongside Ethereum, Arbitrum, Monad, and Stable:
- **Shielded Pool for Existing Assets**: Supports USDT, USDC, USDT0, ETH, WBTC, XAUm, XAN natively.
- **V2 Performance Breakthrough (Nov 25, 2026)**: Smaller, fewer ZK proofs reduce typical shielded transaction time to **~13 seconds (2× faster than V1)** and cut gas consumption by **35% (typical) to 60% (optimized)**. At live BSC `0.05 gwei` gas, a V2 shielded transfer costs **~$0.0038–$0.0062**.
- **Gas Abstraction & Passkey UX**: Users onboard with a Passkey or EVM wallet, pay recipients via a **Pay-by-Link** instead of raw `0x` addresses, and pay gas fees in the stablecoin being sent (no native BNB required).

## 3. ShieldLens Scoring Model (5 Dimensions, 0–100)
Implemented identically in `src/privacy_scorer.py` and `index.html`:
1. **Public Balance Visibility (0–20)**: Scales with publicly visible BNB + USDT/USDC value.
2. **Transaction History Footprint (0–20)**: Scales with public nonce (`eth_getTransactionCount`).
3. **Direct Stablecoin Leakage (0–20)**: Scales with unshielded USDT/USDC balances.
4. **Counterparty Graph Linkability (0–20)**: Scales with repeat counterparty edges.
5. **Behavioral Fingerprinting (0–20)**: Scales with round-number stablecoin transfers and public ERC-20 approvals.

When a user migrates routine stablecoin flows into AnomaPay V2's shielded pool, balances, internal transfers, amounts, and counterparty graphs become cryptographically hidden—reducing a typical active BSC treasury's exposure score by **~85%–91%** while preserving optional selective disclosure receipts for accounting/compliance.
