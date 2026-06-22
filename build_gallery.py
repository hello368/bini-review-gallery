#!/usr/bin/env python3
from __future__ import annotations

import html
import json
import struct
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
GENERATED_DIR = ROOT / "generated" / "bini_body_lora"
CONTACT_DIR = ROOT / "contact_sheets" / "bini_body_lora"
SELECTED_DIR = ROOT / "selected" / "bini_body_lora"
REJECTED_DIR = ROOT / "rejected" / "bini_body_lora"
REVIEWS_DIR = ROOT / "reviews"


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as f:
        header = f.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return (0, 0)
    return struct.unpack(">II", header[16:24])


def status_for(path: Path) -> str:
    if (SELECTED_DIR / path.name).exists():
        return "selected"
    if (REJECTED_DIR / path.name).exists():
        return "rejected"
    return "unreviewed"


def read_caption(path: Path) -> str:
    txt = path.with_suffix(".txt")
    return txt.read_text(encoding="utf-8").strip() if txt.exists() else ""


def card(image: Path) -> str:
    status = status_for(image)
    caption = read_caption(image)
    width, height = png_size(image)
    badge_class = f"status {status}"
    return f"""
      <article class="card" data-status="{html.escape(status)}">
        <a href="{html.escape(rel(image))}" target="_blank" rel="noreferrer">
          <img src="{html.escape(rel(image))}" alt="{html.escape(image.name)}" loading="lazy">
        </a>
        <div class="card-meta">
          <strong>{html.escape(image.name)}</strong>
          <span class="{badge_class}">{html.escape(status)}</span>
        </div>
        <div class="dims">{width}x{height}</div>
        <details>
          <summary>caption</summary>
          <p>{html.escape(caption)}</p>
        </details>
      </article>
    """


def main() -> None:
    images = sorted(GENERATED_DIR.glob("*.png"))
    contacts = sorted(CONTACT_DIR.glob("*.svg")) + sorted(CONTACT_DIR.glob("*.png")) + sorted(CONTACT_DIR.glob("*.jpg"))
    selected = sum(1 for image in images if status_for(image) == "selected")
    rejected = sum(1 for image in images if status_for(image) == "rejected")
    unreviewed = len(images) - selected - rejected
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    manifest = {
        "generated_at": generated_at,
        "total": len(images),
        "selected": selected,
        "rejected": rejected,
        "unreviewed": unreviewed,
        "images": [
            {
                "file": rel(image),
                "caption": read_caption(image),
                "status": status_for(image),
                "size": png_size(image),
            }
            for image in images
        ],
    }
    (ROOT / "gallery_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    contact_html = "\n".join(
        f'<a class="contact" href="{html.escape(rel(path))}" target="_blank" rel="noreferrer"><img src="{html.escape(rel(path))}" alt="{html.escape(path.name)}"><span>{html.escape(path.name)}</span></a>'
        for path in contacts
    )
    image_html = "\n".join(card(image) for image in images)

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Bini Body LoRA Review Gallery</title>
  <style>
    :root {{
      color-scheme: dark;
      --bg: #101114;
      --panel: #181b22;
      --panel2: #20242e;
      --text: #f4f4f5;
      --muted: #a1a1aa;
      --line: #303540;
      --selected: #22c55e;
      --rejected: #ef4444;
      --unreviewed: #71717a;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: var(--bg); color: var(--text); }}
    header {{ padding: 28px 24px 18px; border-bottom: 1px solid var(--line); position: sticky; top: 0; background: rgba(16,17,20,.95); backdrop-filter: blur(10px); z-index: 5; }}
    h1 {{ margin: 0 0 12px; font-size: 28px; letter-spacing: 0; }}
    .summary {{ display: flex; gap: 10px; flex-wrap: wrap; align-items: center; color: var(--muted); }}
    .pill {{ display: inline-flex; gap: 6px; align-items: center; border: 1px solid var(--line); border-radius: 999px; padding: 6px 10px; background: var(--panel); }}
    main {{ padding: 24px; }}
    h2 {{ margin: 0 0 14px; font-size: 20px; }}
    section {{ margin-bottom: 34px; }}
    .contacts {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px; }}
    .contact {{ display: block; color: var(--text); text-decoration: none; background: var(--panel); border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }}
    .contact img {{ width: 100%; display: block; background: #0b0c10; }}
    .contact span {{ display: block; padding: 10px 12px; color: var(--muted); }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 16px; }}
    .card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 8px; overflow: hidden; min-width: 0; }}
    .card img {{ width: 100%; aspect-ratio: 2 / 3; object-fit: contain; display: block; background: #0b0c10; }}
    .card-meta {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 10px 10px 4px; }}
    .card-meta strong {{ font-size: 13px; overflow-wrap: anywhere; }}
    .status {{ border-radius: 999px; padding: 3px 7px; font-size: 11px; font-weight: 700; color: white; }}
    .status.selected {{ background: var(--selected); }}
    .status.rejected {{ background: var(--rejected); }}
    .status.unreviewed {{ background: var(--unreviewed); }}
    .dims {{ padding: 0 10px 8px; color: var(--muted); font-size: 12px; }}
    details {{ border-top: 1px solid var(--line); padding: 8px 10px 10px; color: var(--muted); font-size: 12px; }}
    details p {{ margin: 8px 0 0; line-height: 1.45; }}
    summary {{ cursor: pointer; color: var(--text); }}
    .links a {{ color: #93c5fd; margin-right: 14px; }}
  </style>
</head>
<body>
  <header>
    <h1>Bini Body LoRA Review Gallery</h1>
    <div class="summary">
      <span class="pill">updated {html.escape(generated_at)}</span>
      <span class="pill">generated {len(images)}</span>
      <span class="pill">selected {selected}</span>
      <span class="pill">rejected {rejected}</span>
      <span class="pill">unreviewed {unreviewed}</span>
      <span class="links"><a href="reviews/review_notes.md">review_notes.md</a><a href="gallery_manifest.json">manifest</a></span>
    </div>
  </header>
  <main>
    <section>
      <h2>Contact Sheets</h2>
      <div class="contacts">{contact_html}</div>
    </section>
    <section>
      <h2>Generated Images</h2>
      <div class="grid">{image_html}</div>
    </section>
  </main>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"Built index.html with {len(images)} images, {len(contacts)} contact sheets")


if __name__ == "__main__":
    main()
