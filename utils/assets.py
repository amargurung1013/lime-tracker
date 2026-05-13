from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .theme import DARK_LIME, LIME, TEXT_DARK, WHITE


def ensure_assets(root: Path) -> None:
    icon_dir = root / "assets" / "icons"
    image_dir = root / "assets" / "images"
    icon_dir.mkdir(parents=True, exist_ok=True)
    image_dir.mkdir(parents=True, exist_ok=True)

    logo = image_dir / "logo.png"
    if logo.exists():
        return

    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((20, 20, 236, 236), radius=58, fill=LIME)
    draw.rounded_rectangle((48, 64, 208, 192), radius=28, fill=WHITE)
    draw.ellipse((78, 92, 178, 192), fill=DARK_LIME)
    draw.rectangle((78, 92, 178, 142), fill=DARK_LIME)
    draw.text((96, 100), "$", fill=TEXT_DARK, font=ImageFont.load_default(size=58))
    img.save(logo)

    for name, char in {
        "dashboard": "D",
        "analytics": "A",
        "budget": "B",
        "history": "T",
        "settings": "S",
        "profile": "P",
    }.items():
        path = icon_dir / f"{name}.png"
        icon = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        d = ImageDraw.Draw(icon)
        d.rounded_rectangle((8, 8, 88, 88), radius=22, fill=LIME)
        d.text((37, 29), char, fill=TEXT_DARK, font=ImageFont.load_default(size=32))
        icon.save(path)
