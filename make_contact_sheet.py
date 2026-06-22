#!/usr/bin/env python3
from __future__ import annotations

import math
import os
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parent
GENERATED_DIR = ROOT / "generated" / "bini_body_lora"
CONTACT_DIR = ROOT / "contact_sheets" / "bini_body_lora"
STATUS_DIRS = {
    "selected": ROOT / "selected" / "bini_body_lora",
    "rejected": ROOT / "rejected" / "bini_body_lora",
}


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as f:
        header = f.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return (1024, 1024)
    return struct.unpack(">II", header[16:24])


def status_for(path: Path) -> str:
    for status, directory in STATUS_DIRS.items():
        if (directory / path.name).exists():
            return status
    return "unreviewed"


def make_sheet(images: list[Path], sheet_index: int) -> Path:
    CONTACT_DIR.mkdir(parents=True, exist_ok=True)
    cols = 5
    thumb_w = 220
    thumb_h = 300
    label_h = 44
    gap = 18
    pad = 24
    rows = math.ceil(len(images) / cols)
    width = pad * 2 + cols * thumb_w + (cols - 1) * gap
    height = pad * 2 + rows * (thumb_h + label_h) + (rows - 1) * gap + 58

    chunks = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#111318"/>',
        '<style>text{font-family:Inter,Arial,sans-serif}.file{font-size:14px;fill:#f4f4f5}.meta{font-size:12px;fill:#a1a1aa}.badge{font-size:11px;font-weight:700}</style>',
        f'<text x="{pad}" y="34" fill="#f4f4f5" font-size="22" font-weight="700">Bini Body LoRA Contact Sheet {sheet_index}</text>',
    ]

    y0 = pad + 46
    for i, image in enumerate(images):
        col = i % cols
        row = i // cols
        x = pad + col * (thumb_w + gap)
        y = y0 + row * (thumb_h + label_h + gap)
        source_w, source_h = png_size(image)
        scale = min(thumb_w / source_w, thumb_h / source_h)
        draw_w = int(source_w * scale)
        draw_h = int(source_h * scale)
        img_x = x + (thumb_w - draw_w) // 2
        img_y = y + (thumb_h - draw_h) // 2
        rel = os.path.relpath(image, CONTACT_DIR).replace(os.sep, "/")
        status = status_for(image)
        color = {"selected": "#22c55e", "rejected": "#ef4444", "unreviewed": "#71717a"}[status]

        chunks.extend(
            [
                f'<rect x="{x - 4}" y="{y - 4}" width="{thumb_w + 8}" height="{thumb_h + label_h + 8}" rx="8" fill="#1b1f2a"/>',
                f'<image href="{rel}" x="{img_x}" y="{img_y}" width="{draw_w}" height="{draw_h}" preserveAspectRatio="xMidYMid meet"/>',
                f'<text class="file" x="{x}" y="{y + thumb_h + 20}">{image.name}</text>',
                f'<rect x="{x}" y="{y + thumb_h + 28}" width="84" height="18" rx="9" fill="{color}"/>',
                f'<text class="badge" x="{x + 10}" y="{y + thumb_h + 41}" fill="#ffffff">{status}</text>',
            ]
        )

    chunks.append("</svg>")
    out = CONTACT_DIR / f"contact_sheet_{sheet_index:02d}.svg"
    out.write_text("\n".join(chunks), encoding="utf-8")
    return out


def main() -> None:
    images = sorted(GENERATED_DIR.glob("*.png"))
    if not images:
        raise SystemExit(f"No PNG files found in {GENERATED_DIR}")

    per_sheet = 25
    outputs = []
    for sheet_index, start in enumerate(range(0, len(images), per_sheet), 1):
        outputs.append(make_sheet(images[start : start + per_sheet], sheet_index))

    print("Created contact sheets:")
    for output in outputs:
        print(f"  {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
