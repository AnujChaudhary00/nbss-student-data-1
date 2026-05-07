"""Generates carousel slide content and exports slide images using Pillow."""
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SLIDE_W, SLIDE_H = 1080, 1080
BG_COLOR = (15, 23, 42)
TEXT_COLOR = (248, 250, 252)
ACCENT_COLOR = (99, 102, 241)
PADDING = 80
LINE_HEIGHT = 72
FONT_SIZE = 52
COUNTER_SIZE = 32


def _wrap_text(text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    lines, line = [], []
    for word in words:
        candidate = " ".join(line + [word])
        bbox = font.getbbox(candidate)
        if bbox[2] - bbox[0] > max_width and line:
            lines.append(" ".join(line))
            line = [word]
        else:
            line.append(word)
    if line:
        lines.append(" ".join(line))
    return lines


def _make_slide(text: str, slide_num: int, total: int) -> Image.Image:
    img = Image.new("RGB", (SLIDE_W, SLIDE_H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    font = ImageFont.load_default(size=FONT_SIZE)
    counter_font = ImageFont.load_default(size=COUNTER_SIZE)

    max_width = SLIDE_W - PADDING * 2
    lines = _wrap_text(text, font, max_width)[:12]

    total_text_h = len(lines) * LINE_HEIGHT
    y = (SLIDE_H - total_text_h) // 2

    for ln in lines:
        draw.text((PADDING, y), ln, font=font, fill=TEXT_COLOR)
        y += LINE_HEIGHT

    draw.text((PADDING, SLIDE_H - PADDING - COUNTER_SIZE), f"{slide_num}/{total}",
              font=counter_font, fill=ACCENT_COLOR)
    return img


def build_carousel_content(story: dict) -> dict:
    slides = [{"type": "cover", "text": story.get("neutral_headline", "")}]

    key_facts_raw = story.get("key_facts", "[]")
    key_facts = json.loads(key_facts_raw) if isinstance(key_facts_raw, str) else key_facts_raw
    for fact in key_facts:
        slides.append({"type": "fact", "text": fact})

    sources_raw = story.get("sources_json", "[]")
    sources_list = json.loads(sources_raw) if isinstance(sources_raw, str) else sources_raw
    source_names = ", ".join(s.get("name", "") for s in sources_list if isinstance(s, dict))
    slides.append({"type": "sources", "text": "Sources: " + source_names})

    return {
        "slides": slides,
        "caption": story.get("summary", ""),
        "hashtags": "#News #NewsBriefAI #CurrentAffairs",
    }


def export_carousel_images(slides: list, output_dir: str, prefix: str = "slide") -> list:
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    paths = []
    total = len(slides)
    for i, slide in enumerate(slides, 1):
        img = _make_slide(slide.get("text", ""), i, total)
        path = os.path.join(output_dir, f"{prefix}_{i:02d}.png")
        img.save(path)
        paths.append(path)
    return paths
