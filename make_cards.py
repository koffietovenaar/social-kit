#!/usr/bin/env python3
"""Generate deterministic social cards from the public service catalog."""

from __future__ import annotations

import argparse
import json
import os
import textwrap
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
DEFAULT_CONFIG = ROOT / "social.config.json"
DEFAULT_HOOKS = ROOT / "hooks.json"
DEFAULT_OUT = ROOT / "cards"

BG, FG, ACC, DIM = "#0d1117", "#e6edf3", "#3fb950", "#8b949e"
SIZES = {
    "instagram": (1080, 1350),
    "tiktok": (1080, 1920),
    "pinterest": (1000, 1500),
}


def load_json(source: str | Path) -> dict | list:
    source_text = str(source)
    if source_text.startswith(("https://", "http://")):
        request = urllib.request.Request(
            source_text,
            headers={"User-Agent": "koffietovenaar-social-kit/1.0"},
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    with Path(source_text).open(encoding="utf-8") as handle:
        return json.load(handle)


def find_font(bold: bool = False, mono: bool = False) -> str:
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    if mono:
        candidates = [Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")]
        if os.name == "nt":
            candidates.insert(0, windows / "consola.ttf")
    else:
        candidates = [
            Path(
                "/usr/share/fonts/truetype/dejavu/"
                + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
            )
        ]
        if os.name == "nt":
            candidates.insert(0, windows / ("arialbd.ttf" if bold else "arial.ttf"))
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    raise FileNotFoundError("No supported Arial or DejaVu font was found.")


FONT_BOLD = find_font(bold=True)
FONT_REGULAR = find_font()
FONT_MONO = find_font(mono=True)


def font(size: int, family: str = FONT_BOLD) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(family, size)


def wrap(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    chosen_font: ImageFont.FreeTypeFont,
    fill: str,
    max_width: int,
    line_height: float = 1.25,
) -> int:
    x, y = xy
    for paragraph in text.split("\n"):
        estimated_chars = max(8, int(max_width / (chosen_font.size * 0.58)))
        for line in textwrap.wrap(paragraph, estimated_chars) or [""]:
            draw.text((x, y), line, font=chosen_font, fill=fill)
            y += int(chosen_font.size * line_height)
    return y


def wrapped_height(
    text: str,
    chosen_font: ImageFont.FreeTypeFont,
    max_width: int,
    line_height: float,
) -> int:
    lines = 0
    estimated_chars = max(8, int(max_width / (chosen_font.size * 0.58)))
    for paragraph in text.split("\n"):
        lines += len(textwrap.wrap(paragraph, estimated_chars) or [""])
    return lines * int(chosen_font.size * line_height)


def card(
    output_dir: Path,
    platform: str,
    slug: str,
    heading: str,
    body: str,
    footer: str,
    badge: str | None = None,
) -> None:
    width, height = SIZES[platform]
    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)
    margin = int(width * 0.09)
    draw.rectangle([0, 0, width, 14], fill=ACC)

    y = int(height * 0.10)
    if badge:
        draw.text(
            (margin, y),
            badge,
            font=font(int(width * 0.032), FONT_MONO),
            fill=ACC,
        )
        y += int(width * 0.07)

    y = wrap(
        draw,
        (margin, y),
        heading,
        font(int(width * 0.062)),
        FG,
        width - 2 * margin,
        1.18,
    )
    y += int(height * 0.035)
    footer_y = height - int(height * 0.12)
    body_size = int(width * 0.036)
    body_font = font(body_size, FONT_REGULAR)
    available_body_height = footer_y - int(height * 0.06) - y
    while (
        wrapped_height(body, body_font, width - 2 * margin, 1.4)
        > available_body_height
        and body_size > int(width * 0.026)
    ):
        body_size -= 2
        body_font = font(body_size, FONT_REGULAR)
    wrap(
        draw,
        (margin, y),
        body,
        body_font,
        DIM,
        width - 2 * margin,
        1.4,
    )

    draw.line(
        [
            margin,
            footer_y - int(height * 0.025),
            width - margin,
            footer_y - int(height * 0.025),
        ],
        fill="#21262d",
        width=3,
    )
    wrap(
        draw,
        (margin, footer_y),
        footer,
        font(int(width * 0.030), FONT_MONO),
        ACC,
        width - 2 * margin,
    )

    platform_dir = output_dir / platform
    platform_dir.mkdir(parents=True, exist_ok=True)
    image.save(platform_dir / f"{slug}.png", optimize=True)


def generate(
    config_path: Path = DEFAULT_CONFIG,
    hooks_path: Path = DEFAULT_HOOKS,
    output_dir: Path = DEFAULT_OUT,
) -> int:
    config = load_json(config_path)
    catalog = load_json(config["catalog_url"])
    hooks = load_json(hooks_path)
    prices = config["price_overrides_usd"]
    storefront_url = config["storefront_display_url"]

    count = 0
    for service in catalog["services"]:
        service_id = service["id"]
        if service_id not in prices:
            raise KeyError(f"Missing USD price override for service: {service_id}")

        body = (
            f"{service['scope']}\n\nYou get:\n"
            + "\n".join(f"- {item}" for item in service["deliverables"])
            + f"\n\nValidated before delivery. {service['turnaround_hours']}h turnaround."
        )
        footer = (
            "AI-fulfilled, human-reviewed - disclosed.\n"
            f"Order: {storefront_url}"
        )
        badge = f"FIXED SCOPE - ${prices[service_id]} USD"
        for platform in SIZES:
            card(
                output_dir,
                platform,
                f"svc-{service_id}",
                service["name"],
                body,
                footer,
                badge,
            )
            count += 1

    for hook in hooks:
        for platform in SIZES:
            card(
                output_dir,
                platform,
                hook["slug"],
                hook["head"],
                hook["body"],
                hook.get("foot", storefront_url),
                hook.get("badge", "AI AGENT BUSINESS - REAL NUMBERS"),
            )
            count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--hooks", type=Path, default=DEFAULT_HOOKS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    count = generate(args.config, args.hooks, args.output)
    print(f"wrote {count} cards -> {args.output}")


if __name__ == "__main__":
    main()
