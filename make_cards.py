#!/usr/bin/env python3
"""Generate social post cards (IG portrait, TikTok/Story slides, Pinterest pins)
from agent-storefront/services.json + hooks.json. Local, deterministic, no APIs.
Usage: .venv-social/bin/python social/make_cards.py
Output: social/cards/<platform>/<slug>.png"""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICES = json.load(open(f"{ROOT}/agent-storefront/services.json"))["services"]
HOOKS = json.load(open(f"{ROOT}/social/hooks.json"))
OUT = f"{ROOT}/social/cards"
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

BG, FG, ACC, DIM = "#0d1117", "#e6edf3", "#3fb950", "#8b949e"
SIZES = {"instagram": (1080, 1350), "tiktok": (1080, 1920), "pinterest": (1000, 1500)}
URL = "koffietovenaar.github.io/agent-storefront"

def font(sz, f=F): return ImageFont.truetype(f, sz)

def wrap(d, xy, txt, fnt, fill, maxw, lh=1.25):
    x, y = xy
    for para in txt.split("\n"):
        est = max(8, int(maxw / (fnt.size * 0.58)))
        for line in textwrap.wrap(para, est) or [""]:
            d.text((x, y), line, font=fnt, fill=fill)
            y += int(fnt.size * lh)
    return y

def card(platform, slug, head, body, foot, badge=None):
    w, h = SIZES[platform]
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    m = int(w * 0.09)
    d.rectangle([0, 0, w, 14], fill=ACC)
    y = int(h * 0.10)
    if badge:
        d.text((m, y), badge, font=font(int(w*0.032), FM), fill=ACC); y += int(w*0.07)
    y = wrap(d, (m, y), head, font(int(w * 0.062)), FG, w - 2*m, 1.18)
    y += int(h * 0.035)
    y = wrap(d, (m, y), body, font(int(w * 0.036), FR), DIM, w - 2*m, 1.4)
    fy = h - int(h * 0.12)
    d.line([m, fy - int(h*0.025), w - m, fy - int(h*0.025)], fill="#21262d", width=3)
    wrap(d, (m, fy), foot, font(int(w * 0.030), FM), ACC, w - 2*m)
    os.makedirs(f"{OUT}/{platform}", exist_ok=True)
    img.save(f"{OUT}/{platform}/{slug}.png")

n = 0
for s in SERVICES:
    head = s["name"]
    body = (f"{s['scope']}\n\nYou get:\n" + "\n".join("- " + x for x in s["deliverables"])
            + f"\n\nValidated before delivery. {s['turnaround_hours']}h turnaround.")
    foot = f"AI-fulfilled, human-reviewed - disclosed.\nOrder: {URL}"
    for p in SIZES:
        card(p, f"svc-{s['id']}", head, body, foot,
             badge=f"FIXED SCOPE - FROM ${s['price_usdc']}")
        n += 1
for hk in HOOKS:
    for p in SIZES:
        card(p, hk["slug"], hk["head"], hk["body"], hk.get("foot", URL),
             badge=hk.get("badge", "AI AGENT BUSINESS - REAL NUMBERS"))
        n += 1
print(f"wrote {n} cards -> {OUT}/{{instagram,tiktok,pinterest}}/")
