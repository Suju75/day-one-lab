"""Day-One Lab re:Invent 2026 scorecard image (1200x675, rendered at 2x)."""
import json, sys
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

SRC = sys.argv[1]
OUT = sys.argv[2]
S = 2  # supersample
W, H = 1200 * S, 675 * S

F = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(F + name, size * S)

d = json.load(open(SRC))
cards = [c for c in d["cards"] if c["launch"] != "nova-2-lite"]  # not a re:Invent 2026 launch
n = Counter(c["status"] for c in cards)
total = len(cards)
tested = d["generated_at"][:10]

BG, PANEL, LINE = "#0d1117", "#161b22", "#2a313c"
TXT, MUTED = "#e6edf3", "#8b949e"
COL = {"works": "#3fb950", "snag": "#d29922", "gated": "#a371f7", "no_api": "#8b949e"}
LABEL = {"works": "Work", "snag": "Work, with a snag", "gated": "Gated for this account", "no_api": "Announced, no API yet"}
ORDER = ["works", "snag", "gated", "no_api"]

img = Image.new("RGB", (W, H), BG)
g = ImageDraw.Draw(img)
x0 = 64 * S

# Header
g.text((x0, 52 * S), "DAY-ONE LAB  ·  RE:INVENT 2026 SEASON SCORECARD", font=font("Inter-SemiBold.otf", 17), fill=MUTED)
g.text((x0, 84 * S), f"I tested {total} new AWS launches in a normal account.", font=font("InterDisplay-Bold.otf", 46), fill=TXT)
g.text((x0, 138 * S), "Here's what actually works.", font=font("InterDisplay-Bold.otf", 46), fill=TXT)

# Stacked bar
by, bh, bw = 222 * S, 26 * S, W - 2 * x0
x = x0
for k in ORDER:
    w = round(bw * n[k] / total)
    if k == ORDER[-1]: w = x0 + bw - x
    g.rounded_rectangle((x, by, x + w - 3 * S, by + bh), radius=5 * S, fill=COL[k])
    x += w

# Four numbers
cw = bw // 4
for i, k in enumerate(ORDER):
    cx = x0 + i * cw
    g.text((cx, 270 * S), str(n[k]), font=font("InterDisplay-Bold.otf", 64), fill=COL[k])
    g.text((cx, 350 * S), LABEL[k], font=font("Inter-Medium.otf", 17), fill=TXT)

# Surprises panel
py = 400 * S
g.rounded_rectangle((x0, py, W - x0, py + 196 * S), radius=14 * S, fill=PANEL, outline=LINE, width=S)
g.text((x0 + 28 * S, py + 22 * S), "3 THINGS THE ANNOUNCEMENTS DON'T TELL YOU", font=font("Inter-SemiBold.otf", 15), fill=MUTED)
items = [
    ("gated", "GPT-6 on Bedrock", "is listed ACTIVE, but the call says \"not available for this account\"."),
    ("snag", "Amazon Nova Act", "has no us-west-2 endpoint. It only works in us-east-1."),
    ("snag", "Device Farm", "announced iOS simulators. Only Android emulators are listed."),
]
for j, (k, name, rest) in enumerate(items):
    yy = py + (62 + j * 42) * S
    g.ellipse((x0 + 28 * S, yy + 7 * S, x0 + 40 * S, yy + 19 * S), fill=COL[k])
    bold = font("Inter-Bold.otf", 21)
    g.text((x0 + 54 * S, yy), name, font=bold, fill=TXT)
    nx = x0 + 54 * S + g.textlength(name + " ", font=bold)
    g.text((nx, yy), rest, font=font("Inter-Regular.otf", 21), fill=TXT)

# Footer
fy = 625 * S
g.text((x0, fy), f"One real call per launch, from a brand-new personal account (created Dec 11, 2026), us-west-2. Tested {tested}.",
       font=font("Inter-Regular.otf", 14), fill=MUTED)
right = "day-one-lab.amplify.app  ·  Sujal Jethva"
rf = font("Inter-SemiBold.otf", 14)
g.text((W - x0 - g.textlength(right, font=rf), fy), right, font=rf, fill=TXT)

img.resize((1200, 675), Image.LANCZOS).save(OUT)
print(OUT, dict(n), total)
