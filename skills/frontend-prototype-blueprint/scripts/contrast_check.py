#!/usr/bin/env python3
"""Check WCAG 2.x contrast ratios for colour pairs (text/background, UI glyphs).

Usage:
  python3 contrast_check.py FG BG [FG BG ...] [--min 4.5]
  python3 contrast_check.py --pairs pairs.txt [--min 4.5]

Colours are #rgb, #rrggbb or #rrggbbaa (alpha is ignored; flatten translucent colours first).
pairs.txt: one pair per line, "FG BG [label]"; '#' starts a comment only when followed by a space.
Thresholds: 4.5 normal text, 3.0 large text (>= 24px, or >= 18.66px bold) and UI components/glyphs.
Exit 0 = all pairs pass, 1 = at least one pair below --min, 2 = bad input. Stdlib only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def parse(color: str) -> tuple[float, float, float]:
    m = HEX_RE.match(color.strip())
    if not m:
        raise ValueError(f"not a hex colour: {color!r}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def luminance(rgb: tuple[float, float, float]) -> float:
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg: str, bg: str) -> float:
    a, b = luminance(parse(fg)), luminance(parse(bg))
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("colors", nargs="*", help="FG BG pairs")
    ap.add_argument("--pairs", help="file with one 'FG BG [label]' pair per line")
    ap.add_argument("--min", type=float, default=4.5, help="minimum ratio (default 4.5)")
    args = ap.parse_args(argv)
    pairs: list[tuple[str, str, str]] = []
    if len(args.colors) % 2:
        print("error: colours must come in FG BG pairs", file=sys.stderr)
        return 2
    pairs += [(args.colors[i], args.colors[i + 1], "") for i in range(0, len(args.colors), 2)]
    if args.pairs:
        try:
            lines = Path(args.pairs).read_text(encoding="utf-8").splitlines()
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        for n, line in enumerate(lines, 1):
            line = re.split(r"\s#\s", " " + line, maxsplit=1)[0].strip()
            if not line:
                continue
            parts = line.split(None, 2)
            if len(parts) < 2:
                print(f"error: {args.pairs}:{n}: expected 'FG BG [label]'", file=sys.stderr)
                return 2
            pairs.append((parts[0], parts[1], parts[2] if len(parts) > 2 else ""))
    if not pairs:
        print("error: no colour pairs given", file=sys.stderr)
        return 2
    failed = 0
    for fg, bg, label in pairs:
        try:
            r = ratio(fg, bg)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        ok = r >= args.min
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'} {r:5.2f}:1  {fg} on {bg}" + (f"  {label}" if label else ""))
    print(f"=> {len(pairs) - failed}/{len(pairs)} pairs >= {args.min}:1")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
