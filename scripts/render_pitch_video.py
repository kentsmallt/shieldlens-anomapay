#!/usr/bin/env python3
"""Render a crisp 60-second 1080p MP4 pitch video + SRT subtitles for HackQuest submission."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
VIS = BASE / "visuals"
VID = BASE / "video"
VID.mkdir(parents=True, exist_ok=True)
FRAMES = VID / "_frames"
FRAMES.mkdir(exist_ok=True)

W, H = 1920, 1080
BG = (11, 15, 25)
GOLD = (240, 185, 11)
GREEN = (16, 185, 129)
TEXT = (241, 245, 249)
MUTED = (148, 163, 184)

def load_font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_title_slide(out_path, badge, title, lines, accent=GOLD):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([90, 90, 1830, 990], outline=(38, 50, 74), width=3, fill=(19, 26, 42))
    draw.text((150, 150), badge, fill=accent, font=load_font(30, True))
    draw.text((150, 220), title, fill=TEXT, font=load_font(62, True))
    y = 370
    for line in lines:
        draw.text((150, y), line, fill=MUTED if not line.startswith("•") else TEXT, font=load_font(36, False))
        y += 82
    draw.text((150, 910), "ShieldLens for AnomaPay | BNB Chain Privacy Hackathon (AnomaPay Track)", fill=MUTED, font=load_font(24))
    img.save(out_path)

def fit_chart_slide(chart_path, out_path, caption):
    img = Image.new("RGB", (W, H), BG)
    ch = Image.open(chart_path).convert("RGB")
    ch.thumbnail((1780, 900))
    x = (W - ch.width) // 2
    y = 40
    img.paste(ch, (x, y))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 960, W, H], fill=(15, 23, 42))
    draw.text((90, 995), caption, fill=GOLD, font=load_font(30, True))
    img.save(out_path)

slides = [
    ("s1.png", 10, lambda p: make_title_slide(
        p,
        "BNB CHAIN PRIVACY HACKATHON  ·  ANOMAPAY TRACK ($10,000)",
        "ShieldLens for AnomaPay",
        [
            "Making Onchain Privacy Easy to Understand & Use on BNB Smart Chain",
            "• Live Read-Only BSC Wallet Privacy Exposure Scanner (0-100 Score)",
            "• Interactive 4-Step AnomaPay V2 Shielding & Pay-by-Link Simulator",
            "• Powered by Live BSC Mainnet Telemetry (Blocks #141,455,449 - #141,455,468)",
            "• Zero Keys · $0 Gas · Open-Source Python + Web App + SDK Blueprint",
        ], GOLD)),
    ("s2.png", 15, lambda p: fit_chart_slide(
        VIS / "01_bsc_privacy_exposure_telemetry.png", p,
        "Live BSC Telemetry: 1,008 senders exposed & 28.9% round-number stablecoin transfers in just 8 seconds")),
    ("s3.png", 15, lambda p: fit_chart_slide(
        VIS / "02_anomapay_v2_architecture_diff.png", p,
        "AnomaPay V2 (ARM): Hide balances, amounts & counterparty graph — with Passkey + Pay-by-Link")),
    ("s4.png", 12, lambda p: fit_chart_slide(
        VIS / "03_anomapay_v1_vs_v2_economics.png", p,
        "AnomaPay V2 Economics: 13s finality (2x faster) & up to 60% gas savings (~$0.004/tx at 0.05 gwei)")),
    ("s5.png", 8, lambda p: make_title_slide(
        p,
        "TRY IT LIVE  ·  OPEN SOURCE  ·  MIT LICENSE",
        "Privacy Should Be One Tap Away",
        [
            "• Paste any BSC 0x address -> instant Privacy Exposure Score + Before/After diff",
            "• 6/6 automated pytest unit tests passing + reproducible BSC RPC collector",
            "• Ready-to-copy @anomaorg/anoma-pay-sdk TypeScript integration for BSC (Chain 56)",
            "• Built for BNB Chain Privacy Hackathon — AnomaPay: Onchain Privacy Made Easy",
        ], GREEN)),
]

concat_lines = []
for name, dur, fn in slides:
    fp = FRAMES / name
    fn(fp)
    concat_lines.append(f"file '{fp}'\nduration {dur}")
concat_lines.append(f"file '{FRAMES / slides[-1][0]}'")
concat_file = FRAMES / "concat.txt"
concat_file.write_text("\n".join(concat_lines) + "\n")

srt_content = """1
00:00:00,000 --> 00:00:10,000
ShieldLens for AnomaPay makes onchain privacy easy to see, measure, and adopt on BNB Smart Chain.

2
00:00:10,000 --> 00:00:25,000
In just 8 seconds of live BSC Mainnet blocks, 389 direct payments exposed 1,008 senders and 28.9% round-number stablecoin transfers.

3
00:00:25,000 --> 00:00:40,000
AnomaPay V2 uses the Anoma Resource Machine to shield USDT and USDC balances, amounts, and counterparty graphs natively on BNB Chain.

4
00:00:40,000 --> 00:00:52,000
With 13-second finality, gas abstraction in USDT, and up to 60% gas reduction, private BSC payments cost under half a cent.

5
00:00:52,000 --> 00:01:00,000
Explore ShieldLens live, audit any BSC wallet read-only, and integrate @anomaorg/anoma-pay-sdk in minutes.
"""
(VID / "pitch-en.srt").write_text(srt_content)

out_mp4 = VID / "shieldlens-anomapay-pitch.mp4"
cmd = [
    "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
    "-vf", "fps=30,format=yuv420p",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-movflags", "+faststart",
    str(out_mp4),
]
subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print("Rendered video:", out_mp4, "size:", out_mp4.stat().st_size, "bytes")
