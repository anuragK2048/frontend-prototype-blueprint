#!/usr/bin/env python3
"""Validate a frontend-prototype blueprint folder (structure, links, IDs, traceability).

Usage:
  python3 blueprint_lint.py <blueprint_root> [--phase N] [--prototype DIR] [--contracts DIR]
                            [--adr-dir DIR] [--ds-name ds] [--strict] [--json]

Exit codes: 0 = no errors (warnings allowed unless --strict), 1 = lint errors,
            2 = bad invocation (missing paths), 3 = internal error (please report).
Checks grow with --phase: required files (and that they are not empty), SCR/WF headings in the spec,
the P4 pattern table (or "P3 skipped" in run-log.md), QA reports, contract x-status/x-gaps/x-source,
prototype ds.call/ds.subscribe ids and contract-meta keys vs the contract, traceability ids, GAP/ADR
references, relative links. From --phase 8, unfilled {{placeholders}} are errors.
Stdlib only. PyYAML is used when installed. Without it, YAML contracts fall back to a regex
scan for operationIds; from --phase 7 on that is an error, because status/gap checks cannot run.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

try:  # optional dependency
    import yaml  # type: ignore
except Exception:  # pragma: no cover - depends on environment
    yaml = None

GAP_RE = re.compile(r"\bGAP-[A-Z]\d{2,3}\b")
ADR_RE = re.compile(r"\bADR-(\d{4})\b")
SCR_RE = re.compile(r"\bSCR-\d{2,3}\b")
CMP_RE = re.compile(r"\bCMP-[a-z0-9]+(?:-[a-z0-9]+)*\b")
PLACEHOLDER_RE = re.compile(r"\{\{[^{}\n]{1,200}\}\}|TODO\(blueprint\)")
OPID_RE = re.compile(r"^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*$")
TASK_RE = re.compile(r"\b(?:BE|FE|INF)-\d{2,3}\b")
WF_RE = re.compile(r"\bWF-\d{2,3}\b")
PATTERN_RE = re.compile(r"\bI-\d{2,3}\b")
MIN_BYTES = 120  # a required markdown file smaller than this is treated as empty
# inline links/images: [text](dest) with optional "title"; dest may be <...> or contain one level of (...)
LINK_RE = re.compile(r"\[[^\]\n]*\]\((?:<([^>\n]+)>|((?:[^()\s]|\([^()\s]*\))+))(?:\s+\"[^\"]*\")?\)")
REFDEF_RE = re.compile(r"^\s{0,3}\[(?!\^)[^\]\n]+\]:\s*<?([^\s>]+)>?")  # [ref]: dest (not footnotes)
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
SETEXT_RE = re.compile(r"^\s{0,3}(=+|-+)\s*$")
FENCE_OPEN_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
VALID_STATUS = {"exists", "partial", "proposed", "deprecated"}
SOURCE_EXT = {".html", ".htm", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".vue", ".svelte"}
CONTRACT_EXT = {".yaml", ".yml", ".json"}
# directories never scanned (relative to the scanned base, so a blueprint living under e.g. build/ still works)
TREE_SKIP = {"node_modules", ".git", "vendor", "dist", "build", "coverage", ".next", ".cache", "__pycache__"}
PROTO_SKIP = TREE_SKIP | {"qa"}  # prototype/qa/ holds QA reports and screenshots, not source

SPEC_FILES = ["spec/README.md", "spec/01-product-ux-principles.md", "spec/02-information-architecture.md",
              "spec/03-workflows.md", "spec/04-feature-specs.md", "spec/05-data-and-realtime.md",
              "spec/06-design-system.md", "spec/07-quality.md"]
GUIDE_FILES = ["guides/backend-implementation.md", "guides/frontend-architecture.md",
               "guides/testing-strategy.md", "guides/implementation-plan.md"]
# Phase -> artifacts that must exist from that phase on (paths relative to blueprint root).
REQUIRED = [
    (0, "README.md"), (0, "run-log.md"),
    (1, "research"),
    (2, "spec"), *[(2, f) for f in SPEC_FILES], (2, "gaps.md"),
    (5, "prototype"), (5, "prototype/PROTOTYPE.md"), (5, "prototype/AGENTS-BRIEF.md"),
    (6, "prototype/qa"),
    (7, "contracts"), (7, "contracts/README.md"), (7, "traceability.md"),
    (8, "guides"), *[(8, f) for f in GUIDE_FILES], (8, "review.md"),
]


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def rel(p: Path, root: Path) -> str:
    try:
        return str(p.relative_to(root))
    except ValueError:
        return str(p)


def read_text(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def iter_files(base: Path, skip: set[str], suffixes: set[str] | None = None) -> list[Path]:
    """Walk base, pruning skipped directory names (relative to base), following no dir symlinks."""
    out: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in skip)
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if suffixes is not None and p.suffix.lower() not in suffixes:
                continue
            if p.is_file():  # drops dangling symlinks
                out.append(p)
    return out


def strip_fences(text: str) -> list[str]:
    """Return lines with fenced code blocks blanked out (CommonMark-style open/close rules)."""
    out: list[str] = []
    fence_char, fence_len = "", 0
    for line in text.splitlines():
        if fence_len:
            m = re.match(r"^\s{0,3}(`+|~+)\s*$", line)
            if m and m.group(1)[0] == fence_char and len(m.group(1)) >= fence_len:
                fence_char, fence_len = "", 0
            out.append("")
            continue
        m = FENCE_OPEN_RE.match(line)
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence_char, fence_len = m.group(1)[0], len(m.group(1))
            out.append("")
            continue
        out.append(line)
    return out


def github_slug(heading: str) -> str:
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return text.replace(" ", "-")


def headings(lines: list[str]) -> list[str]:
    found: list[str] = []
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m:
            found.append(m.group(2))
        elif i + 1 < len(lines) and line.strip() and not line.lstrip().startswith(("|", "-", "*", ">")) \
                and SETEXT_RE.match(lines[i + 1]):
            found.append(line.strip())
    return found


def heading_slugs(path: Path) -> set[str]:
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    for h in headings(strip_fences(read_text(path))):
        base = github_slug(h)
        n = counts.get(base, 0)
        slugs.add(base if n == 0 else f"{base}-{n}")
        counts[base] = n + 1
    return slugs


def md_files(root: Path) -> list[Path]:
    return iter_files(root, TREE_SKIP, {".md"})


def check_links(root: Path, rep: Report, phase: int = 8) -> None:
    """Broken relative links are errors, except links into artifacts of phases not reached yet
    (templates link ahead, e.g. README -> guides/implementation-plan.md during phase 2)."""
    slug_cache: dict[Path, set[str]] = {}
    future = [(root / item).resolve() for p, item in REQUIRED if p > phase]
    for md in md_files(root):
        for lineno, line in enumerate(strip_fences(read_text(md)), 1):
            targets = [unquote(a or b) for a, b in LINK_RE.findall(re.sub(r"`[^`]*`", "", line))]
            m = REFDEF_RE.match(line)
            if m:
                targets.append(unquote(m.group(1)))
            for target in targets:
                if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("//"):
                    continue  # external or app-specific scheme (http:, mailto:, file: ...)
                path_part, _, anchor = target.partition("#")
                path_part = path_part.split("?", 1)[0]
                dest = md if not path_part else (md.parent / path_part).resolve()
                where = f"{rel(md, root)}:{lineno}"
                if path_part and not dest.exists():
                    if any(dest == f or f in dest.parents for f in future):
                        continue  # artifact of a later phase; checked once that phase is linted
                    rep.err(f"broken link {target!r} at {where}")
                    continue
                if anchor and dest.suffix.lower() == ".md" and dest.is_file():
                    slugs = slug_cache.setdefault(dest, heading_slugs(dest))
                    if anchor.lower() not in slugs:
                        rep.warn(f"anchor #{anchor} not found in {rel(dest, root)} (link at {where})")


def load_structured(path: Path, text: str, rep: Report):
    if path.suffix.lower() == ".json":
        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            rep.err(f"invalid JSON in {path.name}: {exc}")
            return None
    if yaml is None:
        return None
    try:
        return yaml.safe_load(text)
    except Exception as exc:  # yaml.YAMLError
        rep.err(f"invalid YAML in {path.name}: {exc}")
        return None


def walk(node, fn, _seen=None):
    """Depth-first visit; safe against YAML anchor cycles."""
    seen = set() if _seen is None else _seen
    if isinstance(node, (dict, list)):
        if id(node) in seen:
            return
        seen.add(id(node))
    fn(node)
    if isinstance(node, dict):
        for v in node.values():
            walk(v, fn, seen)
    elif isinstance(node, list):
        for v in node:
            walk(v, fn, seen)


def as_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [s for s in re.split(r"[,/\s]+", value) if s]
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value]
    return [str(value)]


def op_meta(file: str, node: dict, parsed: bool, kind: str = "operation") -> dict:
    return {"file": file, "status": node.get("x-status"), "gaps": as_list(node.get("x-gaps")),
            "ui": as_list(node.get("x-ui")), "source": node.get("x-source"), "parsed": parsed, "kind": kind}


def collect_contracts(cdir: Path, root: Path, rep: Report, phase: int):
    """Return (ops: dict id -> meta, events: set, raw_text_by_file).

    Operations: any object with an `operationId` (OpenAPI), AsyncAPI `operations` keys, and lines of
    operations.txt. Events: any object with `x-event: NAME`, AsyncAPI channel/message keys, and lines
    of events.txt (the .txt lists exist for GraphQL/gRPC/other contract languages).
    """
    ops: dict[str, dict] = {}
    events: set[str] = set()
    texts: dict[Path, str] = {}
    yaml_regex_files: list[str] = []
    for f in iter_files(cdir, TREE_SKIP):
        if f.name in {"operations.txt", "events.txt"}:
            for line in read_text(f).splitlines():
                line = line.split("#", 1)[0].strip()
                if not line:
                    continue
                if f.name == "events.txt":
                    events.add(line)
                else:
                    ops.setdefault(line, {"file": rel(f, root), "status": None, "gaps": [], "ui": [],
                                          "parsed": False, "kind": "operation"})
            continue
        if f.suffix.lower() not in CONTRACT_EXT:
            continue
        text = read_text(f)
        if not text.strip():
            rep.warn(f"empty contract file {rel(f, root)}")
            continue
        texts[f] = text
        data = load_structured(f, text, rep)
        if data is None and f.suffix.lower() in {".yaml", ".yml"} and yaml is None:
            yaml_regex_files.append(rel(f, root))
            for oid in re.findall(r"^\s*operationId:\s*['\"]?([^\s'\"#]+)", text, re.M):
                ops.setdefault(oid, {"file": rel(f, root), "status": None, "gaps": [], "ui": [],
                                     "parsed": False, "kind": "operation"})
            events.update(re.findall(r"^\s*x-event:\s*['\"]?([^\s'\"#]+)", text, re.M))
            continue
        if not isinstance(data, (dict, list)):
            continue

        def visit(node, _f=f):
            if not isinstance(node, dict):
                return
            if isinstance(node.get("x-event"), str):
                events.add(node["x-event"])
            if isinstance(node.get("operationId"), str):
                oid = node["operationId"]
                if oid in ops and ops[oid].get("parsed"):
                    rep.err(f"duplicate operationId {oid!r} in {rel(_f, root)} (also in {ops[oid]['file']})")
                ops[oid] = op_meta(rel(_f, root), node, True)

        walk(data, visit)
        if isinstance(data, dict) and "asyncapi" in data:
            for key, op in (data.get("operations") or {}).items():
                ops.setdefault(str(key), op_meta(rel(f, root), op if isinstance(op, dict) else {}, True, "event-op"))
            comps = data.get("components") if isinstance(data.get("components"), dict) else {}
            events.update(str(k) for k in (comps.get("messages") or {}))
            channels = data.get("channels") if isinstance(data.get("channels"), dict) else {}
            events.update(str(k) for k in channels)
            for ch in channels.values():
                if isinstance(ch, dict) and isinstance(ch.get("messages"), dict):
                    events.update(str(k) for k in ch["messages"])
    if yaml_regex_files:
        msg = ("PyYAML is not installed, so YAML contracts were scanned by regex only and x-status/x-gaps/x-ui "
               f"checks did not run ({len(yaml_regex_files)} file(s)); install it with: pip install pyyaml")
        (rep.err if phase >= 7 else rep.warn)(msg)
    return ops, events, texts


def parse_tables(md: Path) -> list[tuple[list[str], list[list[str]]]]:
    """Return [(headers, rows)] for each pipe table (rows must start with '|') in a markdown file."""
    tables, header, rows = [], None, []
    for line in strip_fences(read_text(md)) + [""]:
        s = line.strip()
        if s.startswith("|"):
            body = s[1:-1] if s.endswith("|") and len(s) > 1 else s[1:]
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", body)]
            if header is None:
                header = [c.lower().strip("* ") for c in cells]
            elif all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            else:
                rows.append(cells)
        else:
            if header is not None:
                tables.append((header, rows))
            header, rows = None, []
    return tables


def cell_tokens(cell: str) -> list[str]:
    cell = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell)
    cell = re.sub(r"\([^)]*\)", " ", cell)
    return [t for t in re.split(r"[,;/\s]+", cell.replace("`", "").replace("*", ""))
            if t and t not in {"—", "-", "–", "n/a", "none"}]


def scan_prototype(pdir: Path, ds_name: str, rep: Report, root: Path):
    screens: dict[str, str] = {}
    cmps: dict[str, str] = {}
    calls: dict[str, str] = {}
    gap_refs: dict[str, str] = {}
    call_re = re.compile(r"\b" + re.escape(ds_name) + r"\.(?:call|subscribe)\(\s*(['\"`])([^'\"`]+)\1")
    any_call_re = re.compile(r"\b" + re.escape(ds_name) + r"\.(?:call|subscribe)\(\s*([^\s)'\"`][^,)]*)")
    attr = r"=\{?\\?['\"`]"
    for f in iter_files(pdir, PROTO_SKIP, SOURCE_EXT):
        if f.name.endswith(".min.js"):
            continue
        text = read_text(f)
        name = rel(f, root)
        code = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(("//", "*", "/*")))
        for m in re.finditer(r"data-screen" + attr + r"(SCR-\d{2,3})", text):
            screens.setdefault(m.group(1), name)
        for m in re.finditer(r"data-cmp" + attr + r"([^'\"`\\\s>]+)", text):
            if re.fullmatch(r"CMP-[a-z0-9]+(?:-[a-z0-9]+)*", m.group(1)):
                cmps.setdefault(m.group(1), name)
            else:
                rep.warn(f"data-cmp {m.group(1)!r} in {name} is not CMP-kebab-case and is ignored")
        for m in call_re.finditer(code):
            ident = m.group(2)
            if "${" in ident or any(ch.isspace() for ch in ident):
                rep.warn(f"dynamic {ds_name}.call/subscribe id {ident!r} in {name} cannot be checked; use literal ids")
                continue
            calls.setdefault(ident, name)
        for m in any_call_re.finditer(code):
            rep.warn(f"non-literal {ds_name}.call/subscribe argument {m.group(1).strip()!r} in {name} cannot be "
                     "checked; pass the operation id as a string literal")
        for g in GAP_RE.findall(text):
            gap_refs.setdefault(g, name)
    return screens, cmps, calls, gap_refs


def run(args) -> tuple[dict, Report, int]:
    root = Path(args.root).resolve()
    rep = Report()
    for label, value in (("--prototype", args.prototype), ("--contracts", args.contracts), ("--adr-dir", args.adr_dir)):
        if value and not Path(value).is_dir():
            print(f"error: {label} {value} is not a directory", file=sys.stderr)
            return {}, rep, 2

    # 1. structure ---------------------------------------------------------
    for phase, item in REQUIRED:
        if args.phase < phase:
            continue
        p = root / item
        if not p.exists():
            rep.err(f"missing required artifact for phase {phase}: {item}")
        elif p.is_file() and p.suffix == ".md" and len(read_text(p).strip()) < MIN_BYTES:
            rep.err(f"{item} looks empty (< {MIN_BYTES} characters)")
    run_log = read_text(root / "run-log.md")
    m = re.search(r"^\|\s*Mode\s*\|([^\n]*)", run_log, re.M)
    if m and "{{" in m.group(1):
        rep.err("run-log.md: the Mode row is not filled in (record mode A/B/C first)")
    if args.phase >= 1 and (root / "research").is_dir():
        if not any(len(read_text(f).strip()) >= MIN_BYTES for f in (root / "research").glob("*.md")):
            rep.err("research/ has no non-empty .md file")
    if args.phase >= 2:
        spec04 = strip_fences(read_text(root / "spec" / "04-feature-specs.md"))
        if (root / "spec" / "04-feature-specs.md").exists() and not any(SCR_RE.search(h) for h in headings(spec04)):
            rep.err("spec/04-feature-specs.md has no SCR-nn screen heading")
        spec03 = strip_fences(read_text(root / "spec" / "03-workflows.md"))
        if (root / "spec" / "03-workflows.md").exists() and not any(WF_RE.search(h) for h in headings(spec03)):
            rep.err("spec/03-workflows.md has no WF-nn workflow heading")
    if args.phase >= 4 and (root / "spec").is_dir():
        spec01 = PLACEHOLDER_RE.sub("", read_text(root / "spec" / "01-product-ux-principles.md"))
        if not PATTERN_RE.search(spec01) and not re.search(r"P3 skipped", run_log, re.I):
            rep.err("phase 4: spec/01 has no I-nn pattern table and run-log.md does not record 'P3 skipped'")
    if args.phase >= 6 and (root / "prototype" / "qa").is_dir() and not list((root / "prototype" / "qa").glob("QA-PASS*.md")):
        rep.err("prototype/qa/ has no QA-PASS<N>.md report")
    if args.phase >= 8 and (root / "guides" / "implementation-plan.md").exists() \
            and not TASK_RE.search(PLACEHOLDER_RE.sub("", read_text(root / "guides" / "implementation-plan.md"))):
        rep.err("guides/implementation-plan.md defines no BE-/FE-/INF- tasks")

    # 2. links -------------------------------------------------------------
    check_links(root, rep, args.phase)

    # 3. ids ---------------------------------------------------------------
    texts = {md: read_text(md) for md in md_files(root)}
    prose = {md: "\n".join(strip_fences(t)) for md, t in texts.items()}  # fenced examples are not references
    gaps_md = root / "gaps.md"
    defined_gaps: set[str] = set()
    # definitions: first column of tables (or headings) in gaps.md and in gaps/*.md (per-domain staging files)
    gap_files = ([gaps_md] if gaps_md.exists() else []) + sorted((root / "gaps").glob("*.md"))
    for gf in gap_files:
        for _header, rows in parse_tables(gf):
            for row in rows:
                if row:
                    defined_gaps.update(GAP_RE.findall(row[0]))
        for h in headings(strip_fences(read_text(gf))):
            defined_gaps.update(GAP_RE.findall(h))
    # gap definitions are due from P2 (discovery may cite provisional IDs before the register is filled)
    gap_check = gaps_md.exists() and args.phase >= 2
    if gap_check:
        for md in texts:
            for g in sorted(set(GAP_RE.findall(prose[md]))):
                if g not in defined_gaps:
                    rep.err(f"{g} referenced in {rel(md, root)} but not defined in gaps.md")
    elif any(GAP_RE.search(t) for t in prose.values()):
        rep.warn("GAP ids are referenced but GAP checks are skipped (gaps.md missing or --phase < 2)")

    adr_dir = Path(args.adr_dir).resolve() if args.adr_dir else None
    if adr_dir is None:
        repo = next((c for c in (root, *root.parents) if (c / ".git").exists()), root)
        for cand in (repo / "adr", repo / "docs" / "adr", repo / "doc" / "adr", repo / "docs" / "decisions", root / "adr"):
            if cand.is_dir():
                adr_dir = cand
                break
    adr_numbers = set()
    if adr_dir and adr_dir.is_dir():
        adr_numbers = {m.group(1) for p in adr_dir.glob("*.md") if (m := re.match(r"(\d{4})", p.name))}
    for md in texts:
        for num in sorted(set(ADR_RE.findall(prose[md]))):
            if num not in adr_numbers:
                rep.err(f"ADR-{num} referenced in {rel(md, root)} but no {num}-*.md in {adr_dir or 'any ADR dir'}")

    spec_screens: set[str] = set()
    if (root / "spec").is_dir():
        for md in sorted((root / "spec").glob("*.md")):
            for h in headings(strip_fences(texts.get(md, read_text(md)))):
                spec_screens.update(SCR_RE.findall(h))

    # 4. contracts ---------------------------------------------------------
    cdir = Path(args.contracts).resolve() if args.contracts else root / "contracts"
    ops: dict[str, dict] = {}
    events: set[str] = set()
    if cdir.is_dir():
        ops, events, ctexts = collect_contracts(cdir, root, rep, args.phase)
        if args.phase >= 7 and not ops:
            rep.err(f"no contract operations found under {rel(cdir, root)} (operationId / AsyncAPI operations / operations.txt)")
        for cfile, ctext in ctexts.items():
            for g in sorted(set(GAP_RE.findall(ctext))):
                if gap_check and g not in defined_gaps:
                    rep.err(f"{g} referenced in {rel(cfile, root)} but not defined in gaps.md")
            hits = PLACEHOLDER_RE.findall(ctext)
            if hits:
                (rep.err if args.phase >= 8 else rep.warn)(
                    f"{len(hits)} unfilled placeholder(s) in {rel(cfile, root)} e.g. {hits[0]!r}")
        for oid, meta in sorted(ops.items()):
            if meta.get("kind") == "operation" and not OPID_RE.match(oid):
                rep.warn(f"operationId {oid!r} is not <domain>.<verb_object> (rename unless it belongs to an existing contract)")
            if not meta.get("parsed"):
                continue
            status = meta.get("status")
            src = meta.get("source")
            if isinstance(status, str) and status in {"exists", "partial"}:
                if not src:
                    rep.err(f"operation {oid} is {status} but has no x-source (file:line evidence)")
                elif not re.search(r":\d+", str(src)):
                    rep.warn(f"operation {oid} x-source {src!r} is not file:line evidence")
            if status is None:
                if meta.get("kind") == "operation":
                    rep.warn(f"operation {oid} ({meta['file']}) has no x-status")
            elif not isinstance(status, str) or status not in VALID_STATUS:
                rep.err(f"operation {oid} has invalid x-status {status!r} (use one of {sorted(VALID_STATUS)})")
                continue
            if status in {"partial", "proposed"} and not meta.get("gaps"):
                rep.err(f"operation {oid} is {status} but lists no x-gaps")
            for g in meta.get("gaps", []):
                if gap_check and g not in defined_gaps:
                    rep.err(f"operation {oid} x-gaps {g} not defined in gaps.md")

    # 5. prototype ---------------------------------------------------------
    pdir = Path(args.prototype).resolve() if args.prototype else root / "prototype"
    p_screens: dict[str, str] = {}
    p_cmps: dict[str, str] = {}
    p_calls: dict[str, str] = {}
    if pdir.is_dir():
        p_screens, p_cmps, p_calls, p_gaps = scan_prototype(pdir, args.ds_name, rep, root)
        for g, f in sorted(p_gaps.items()):
            if gap_check and g not in defined_gaps:
                rep.err(f"{g} referenced in prototype file {f} but not defined in gaps.md")
        if ops or events:
            for c, f in sorted(p_calls.items()):
                if c not in ops and c not in events:
                    rep.err(f"prototype calls {args.ds_name}.call/subscribe({c!r}) in {f} but it is not in the contracts")
            meta_files = [f for f in iter_files(pdir, PROTO_SKIP, SOURCE_EXT) if f.stem == "contract-meta"]
            for cm in meta_files:
                for line in read_text(cm).splitlines():
                    if line.lstrip().startswith(("//", "*", "/*")):
                        continue
                    for key in re.findall(r"""^\s*['"]([\w.:-]+)['"]\s*:""", line):
                        if key not in ops and key not in events:
                            rep.err(f"{rel(cm, root)} key {key!r} is not in the contracts")
        if args.phase >= 5:
            for s in sorted(spec_screens - set(p_screens)):
                rep.warn(f"{s} is specified but no element has data-screen=\"{s}\" in the prototype")
            if spec_screens:
                for s in sorted(set(p_screens) - spec_screens):
                    rep.warn(f"prototype screen {s} ({p_screens[s]}) has no SCR heading in spec/")

    # 6. traceability ------------------------------------------------------
    trace = root / "traceability.md"
    t_cmps: set[str] = set()
    t_ops: set[str] = set()
    if trace.exists():
        found_matrix = False
        for header, rows in parse_tables(trace):
            idx = {name: i for i, name in enumerate(header)}
            op_col = next((i for n, i in idx.items() if n.startswith("operation") or n == "contract"), None)
            ev_col = next((i for n, i in idx.items() if n.startswith("event")), None)
            if op_col is None and ev_col is None:
                continue
            found_matrix = True
            for row in rows:
                t_cmps.update(CMP_RE.findall(" ".join(row)))
                for col, kind in ((op_col, "operation"), (ev_col, "event")):
                    if col is None or col >= len(row):
                        continue
                    for tok in cell_tokens(row[col]):
                        if kind == "operation":
                            t_ops.add(tok)
                            if ops and tok not in ops:
                                rep.err(f"traceability operation {tok!r} not found in contracts")
                        elif (events or ops) and tok not in events and tok not in ops:
                            rep.err(f"traceability event {tok!r} not found in contracts")
        if not found_matrix and args.phase >= 7:
            rep.err("traceability.md has no table with an 'Operations' (or 'Contract') column")
        if pdir.is_dir() and args.phase >= 5:
            for c in sorted(t_cmps - set(p_cmps)):
                rep.warn(f"{c} listed in traceability but no data-cmp=\"{c}\" in the prototype")
            if t_cmps:
                for c in sorted(set(p_cmps) - t_cmps):
                    rep.warn(f"prototype component {c} ({p_cmps[c]}) is not in traceability.md")
        for oid, meta in sorted(ops.items()):
            st = meta.get("status")
            if isinstance(st, str) and st in {"proposed", "partial"} and oid not in t_ops and oid not in p_calls:
                rep.warn(f"{st} operation {oid} is not referenced by traceability or the prototype")

    known_ui = set(p_cmps) | set(p_screens) | spec_screens | t_cmps
    if known_ui:
        for oid, meta in sorted(ops.items()):
            for ref in meta.get("ui", []):
                if ref not in known_ui:
                    rep.warn(f"operation {oid} x-ui {ref!r} matches no known SCR/CMP id")

    # 7. placeholders ------------------------------------------------------
    for md, text in texts.items():
        if "inspiration" in md.relative_to(root).parts:
            continue
        hits = PLACEHOLDER_RE.findall(re.sub(r"`[^`\n]*`", "", prose[md]))
        if hits:
            (rep.err if args.phase >= 8 else rep.warn)(
                f"{len(hits)} unfilled placeholder(s) in {rel(md, root)} e.g. {hits[0]!r}")

    summary = {
        "root": str(root), "phase": args.phase,
        "counts": {"gaps": len(defined_gaps), "operations": len(ops), "events": len(events),
                   "prototype_screens": len(p_screens), "prototype_components": len(p_cmps),
                   "prototype_calls": len(p_calls), "spec_screens": len(spec_screens)},
        "errors": rep.errors, "warnings": rep.warnings,
    }
    failed = bool(rep.errors) or (args.strict and bool(rep.warnings))
    return summary, rep, 1 if failed else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", help="blueprint root folder (e.g. docs/blueprint)")
    ap.add_argument("--phase", type=int, default=8, choices=range(0, 9), metavar="0-8",
                    help="highest completed phase (limits required artifacts and checks; default 8)")
    ap.add_argument("--prototype", help="prototype dir (default <root>/prototype)")
    ap.add_argument("--contracts", help="contracts dir (default <root>/contracts)")
    ap.add_argument("--adr-dir", help="ADR dir (default: first of <repo>/adr, <repo>/docs/adr, <repo>/doc/adr, "
                                      "<repo>/docs/decisions, <root>/adr)")
    ap.add_argument("--ds-name", default="ds", help="data-source object name used in prototype calls (default ds)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = ap.parse_args(argv)
    if not Path(args.root).is_dir():
        print(f"error: {args.root} is not a directory", file=sys.stderr)
        return 2
    try:
        summary, rep, code = run(args)
    except Exception as exc:  # never hide a crash behind exit 1
        if args.json:
            print(json.dumps({"internal_error": repr(exc)}))
        print(f"internal error: {exc!r}", file=sys.stderr)
        return 3
    if code == 2:
        return 2
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"blueprint_lint: {summary['root']} (phase {args.phase})")
        print("  " + ", ".join(f"{k}={v}" for k, v in summary["counts"].items()))
        for e in rep.errors:
            print(f"  ERROR   {e}")
        for w in rep.warnings:
            print(f"  WARNING {w}")
        print(f"  => {len(rep.errors)} error(s), {len(rep.warnings)} warning(s): {'FAIL' if code else 'OK'}")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
