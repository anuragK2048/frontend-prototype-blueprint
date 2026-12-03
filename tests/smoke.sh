#!/usr/bin/env bash
# Smoke checks for the skill's scripts and templates. Stdlib Python + Node only.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
SKILL="$HERE/skills/frontend-prototype-blueprint"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

for f in "$SKILL"/scripts/*.py; do
  python3 "$f" --help >/dev/null
  echo "ok  --help $(basename "$f")"
done

# Phase 0 must fail until the Mode row is filled, then pass.
mkdir -p "$TMP/bp"
cp "$SKILL"/assets/templates/{README.md,run-log.md,gaps.md,traceability.md} "$TMP/bp/"
if python3 "$SKILL/scripts/blueprint_lint.py" "$TMP/bp" --phase 0 >/dev/null; then
  echo "FAIL lint should reject an unfilled Mode row"; exit 1
fi
python3 - "$TMP/bp/run-log.md" <<'PY'
import sys, pathlib
p = pathlib.Path(sys.argv[1])
p.write_text(p.read_text().replace("{{A backend-led / B greenfield / C frontend-led}}", "A backend-led"))
PY
python3 "$SKILL/scripts/blueprint_lint.py" "$TMP/bp" --phase 0 >/dev/null
echo "ok  blueprint_lint phase 0 gate"

if command -v node >/dev/null; then
  for f in "$SKILL"/assets/templates/prototype/*.js; do
    cp "$f" "$TMP/check.mjs"; node --check "$TMP/check.mjs"
    echo "ok  node --check $(basename "$f")"
  done
fi
echo "smoke: all checks passed"
