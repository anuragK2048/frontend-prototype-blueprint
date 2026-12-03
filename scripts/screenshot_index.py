#!/usr/bin/env python3
"""Create an INDEX.md skeleton (and optional contact sheets) for a folder of UI screenshots.

Usage:
  python3 screenshot_index.py DIR [--product NAME] [--force] [--contact-sheet] [--cols 3] [--per-sheet 9]
                                  [--width 1600]

- Creates DIR if needed and writes DIR/INDEX.md listing every .png/.jpg/.jpeg/.webp/.gif (sorted)
  with empty columns to fill. An existing INDEX.md is never overwritten unless --force; rows for new
  files are inserted at the end of its Screens table instead.
- --contact-sheet (needs Pillow) rewrites DIR/_contact/sheet-NN.png grids with filename labels, so a
  reviewing agent can look at 9 screenshots in one image read instead of nine.
Exit 0 = ok, 1 = contact sheets requested but not possible (INDEX.md is still written), 2 = bad input.
Stdlib only, except Pillow for contact sheets.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
HEADER = (
    "| File | Page / URL | What it shows | UI/UX patterns (layout, components, interactions, microcopy) | Relevance tags |\n"
    "|---|---|---|---|---|\n"
)


def images(folder: Path) -> list[Path]:
    return sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in EXT)


def cell(name: str) -> str:
    return "`" + name.replace("|", "\\|").replace("`", "'") + "`"


def write_index(folder: Path, product: str, force: bool) -> str:
    idx = folder / "INDEX.md"
    files = images(folder)
    others = [p.name for p in folder.iterdir() if p.is_file() and p.suffix.lower() not in EXT | {".md"}]
    note = f" (ignored {len(others)} non-image file(s), e.g. {others[0]})" if others else ""
    if idx.exists() and not force:
        text = idx.read_text(encoding="utf-8", errors="replace")
        missing = [f for f in files if cell(f.name) not in text and f"({f.name})" not in text]
        if missing:
            rows = "".join(f"| {cell(f.name)} |  |  |  |  |\n" for f in missing)
            anchor = "\n## Top patterns worth adopting"
            if anchor in text:  # keep new rows inside the Screens table
                head, tail = text.split(anchor, 1)
                text = head.rstrip("\n") + "\n" + rows + "\n" + anchor.lstrip("\n") + tail
            else:
                text = text.rstrip("\n") + "\n\n" + HEADER + rows
            idx.write_text(text, encoding="utf-8")
        return f"INDEX.md exists; added {len(missing)} new file row(s){note}"
    body = [
        f"# {product}: UI screenshot index", "",
        "Captured for UX research. Third-party UI: reference only, never copy branding or assets.", "",
        "## Screens", "", HEADER.rstrip("\n"),
        *[f"| {cell(f.name)} |  |  |  |  |" for f in files], "",
        "## Top patterns worth adopting", "", "1. ", "",
        "## Weaknesses / things to avoid", "", "- ", "",
        "## Account actions taken", "", "- none", "",
        "## Personal data visible (redact before sharing)", "", "- none", "",
    ]
    idx.write_text("\n".join(body), encoding="utf-8")
    return f"wrote INDEX.md with {len(files)} file row(s){note}"


def contact_sheets(folder: Path, cols: int, per_sheet: int, width: int) -> tuple[bool, str]:
    try:
        from PIL import Image, ImageDraw  # type: ignore
    except ImportError:
        return False, "Pillow not installed: contact sheets skipped (pip install pillow)"
    files = images(folder)
    if not files:
        return True, "no images: no contact sheets"
    out_dir = folder / "_contact"
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("sheet-*.png"):
        old.unlink()
    cell_w = width // cols
    label_h = 22
    written, skipped = 0, []
    for start in range(0, len(files), per_sheet):
        thumbs = []
        for f in files[start:start + per_sheet]:
            try:
                with Image.open(f) as src:
                    im = src.convert("RGB")
            except Exception:
                skipped.append(f.name)
                continue
            im.thumbnail((cell_w - 8, 10_000))
            thumbs.append((f.name, im))
        if not thumbs:
            continue
        rows = (len(thumbs) + cols - 1) // cols
        row_h = [max(t[1].height for t in thumbs[r * cols:(r + 1) * cols]) + label_h + 8 for r in range(rows)]
        sheet = Image.new("RGB", (width, sum(row_h)), "white")
        draw = ImageDraw.Draw(sheet)
        y = 0
        for r in range(rows):
            for c, (name, im) in enumerate(thumbs[r * cols:(r + 1) * cols]):
                x = c * cell_w + 4
                draw.text((x, y + 4), name[:60], fill=(20, 20, 20))
                sheet.paste(im, (x, y + label_h))
            y += row_h[r]
        written += 1
        sheet.save(out_dir / f"sheet-{written:02d}.png")
    msg = f"wrote {written} contact sheet(s) to {out_dir}"
    if skipped:
        msg += f"; could not read {len(skipped)} image(s): {', '.join(skipped[:5])}"
    return True, msg


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("--product", help="product/area name for the title (default: folder name)")
    ap.add_argument("--force", action="store_true", help="overwrite an existing INDEX.md")
    ap.add_argument("--contact-sheet", action="store_true")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--per-sheet", type=int, default=9)
    ap.add_argument("--width", type=int, default=1600)
    args = ap.parse_args(argv)
    folder = Path(args.dir)
    if folder.exists() and not folder.is_dir():
        print(f"error: {folder} is not a directory", file=sys.stderr)
        return 2
    folder.mkdir(parents=True, exist_ok=True)  # capture agents create the skeleton before capturing
    if args.cols < 1 or args.per_sheet < 1 or args.width // max(args.cols, 1) < 60:
        print("error: need --cols >= 1, --per-sheet >= 1 and --width/--cols >= 60 px per cell", file=sys.stderr)
        return 2
    print(write_index(folder, args.product or folder.name, args.force))
    if args.contact_sheet:
        ok, msg = contact_sheets(folder, args.cols, args.per_sheet, args.width)
        print(msg, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
