# SUBMISSION READY — BNB Chain Privacy Hackathon (AnomaPay Track, $10,000 USD)

**Target**: BNB Chain Privacy Hackathon — **AnomaPay: Onchain Privacy Made Easy ($10,000 USD)**
**HackQuest URL**: https://hackquest.io/en/hackathons/BNB-Privacy-Hackathon
**Official Blog**: https://www.bnbchain.org/en/blog/introducing-the-bnb-chain-privacy-hackathon-with-65-000-in-base-prizes
**Deadline**: **2027-01-16 07:59 Asia/Taipei** (2027-01-15 23:59 UTC)
**Cost / Gas**: **$0** (strictly read-only BSC RPC, zero private keys, zero transactions)
**Repository Root**: this repository

---

## 1. Verified Local Assets (All Built & Tested)
- Interactive Web App: `index.html` (verified local HTTP 200 + all 3 images HTTP 200)
- Live BSC Mainnet Telemetry: `data/live_bsc_telemetry.json` (20 real BSC blocks `#141,455,449–#141,455,468`, 1,425 txs)
- Python Privacy Scorer & Unit Tests: `src/privacy_scorer.py` + `tests/test_privacy_scorer.py` (**6/6 pytest PASSED**)
- 3 Publication-Grade Charts:
  - `visuals/01_bsc_privacy_exposure_telemetry.png`
  - `visuals/02_anomapay_v2_architecture_diff.png`
  - `visuals/03_anomapay_v1_vs_v2_economics.png`
- 68-Second 1080p Pitch Video + Subtitles:
  - `video/shieldlens-anomapay-pitch.mp4` (883 KB, 1920×1080, H.264, faststart)
  - `video/pitch-en.srt`
- Documentation: `README.md`, `RESEARCH-AND-ARCHITECTURE.md`, `LICENSE` (MIT)

---

## 2. Step-by-Step Publish & Submit Checklist (For CEO / Owner Approval)

### Step A — Publish Open-Source GitHub Repo + GitHub Pages (Free, $0)
*(Not pushed yet pending approval — run once approved):*
```bash
cd shieldlens-anomapay
git init -b main
git add .
git commit -m "feat: ShieldLens for AnomaPay — BNB Chain Privacy Hackathon submission"
gh repo create kentsmallt/shieldlens-anomapay --public --source=. --remote=origin --push
gh api repos/kentsmallt/shieldlens-anomapay/pages -X POST -f source[branch]=main -f source[path]=/
```
Expected Live URLs after push:
- **Codebase URL**: `https://github.com/kentsmallt/shieldlens-anomapay`
- **App Website URL**: `https://kentsmallt.github.io/shieldlens-anomapay/`
*(Verify both return HTTP 200 before pasting into HackQuest.)*

### Step B — Upload 68s Pitch Video
Upload `video/shieldlens-anomapay-pitch.mp4` (with optional `video/pitch-en.srt`) to YouTube (Unlisted/Public) or Loom, or attach directly to the X launch post.

### Step C — Post X Launch Tweet (Required by BNB Chain Hackathon Rules)
**Ready-to-Post Copy (268 chars — fits standard X limit):**
> We scanned 20 live @BNBCHAIN blocks (8s): 389 direct payments exposed 1,008 senders & 28.9% round-number stablecoin transfers.
>
> Meet ShieldLens for @anoma Pay — audit any BSC wallet read-only, see your Privacy Exposure Score, and shield USDT/USDC in ~13s with AnomaPay V2.
>
> Live demo: https://kentsmallt.github.io/shieldlens-anomapay/
> Code: https://github.com/kentsmallt/shieldlens-anomapay
> #BNBChain #AnomaPay #PrivacyHackathon

### Step D — HackQuest Submission Form Fields
- **Hackathon**: BNB Privacy Hackathon (`https://hackquest.io/en/hackathons/BNB-Privacy-Hackathon`)
- **Partner Track**: `AnomaPay — Onchain Privacy Made Easy ($10,000)`
- **Project Name**: `ShieldLens for AnomaPay`
- **Tagline (Short Description)**: `Live read-only BNB Chain wallet privacy exposure scanner & interactive AnomaPay V2 shielding simulator.`
- **Full Description**:
  > ShieldLens makes onchain privacy immediately visible and effortless to adopt on BNB Smart Chain. Built for the AnomaPay track, ShieldLens combines: (1) a live read-only BSC Mainnet privacy exposure scanner that audits any 0x address across 5 transparent dimensions (0–100 score) and quantifies Before vs. After AnomaPay V2 leakage reduction; (2) an interactive 4-step AnomaPay V2 (Anoma Resource Machine) shielding & Pay-by-Link simulator demonstrating ~13s finality, 35%–60% gas savings, and USDT/USDC gas abstraction; (3) fresh reproducible BSC Mainnet telemetry across 20 live blocks (#141,455,449–#141,455,468) showing 1,008 exposed senders and 28.9% round-number stablecoin transfers in just 8 seconds; and (4) a tested open-source Python scoring library + copy-ready `@anomaorg/anoma-pay-sdk` TypeScript quickstart.
- **GitHub / Codebase Link**: `https://github.com/kentsmallt/shieldlens-anomapay`
- **App Website Link**: `https://kentsmallt.github.io/shieldlens-anomapay/`
- **Video Pitch Link**: *(paste uploaded YouTube/Loom/X video URL)*
- **X Post Link**: *(paste Step C tweet URL)*
- **Contact / Team**: `0xnut6@mail.grokbot.com` | Telegram: `boxer56` | Discord: `kenutz`
