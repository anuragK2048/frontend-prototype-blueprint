#!/usr/bin/env python3
"""Turn an existing OpenAPI document (exported from the backend) into an endpoint inventory.

Usage:
  python3 openapi_to_inventory.py SPEC [--format md|json] [--out FILE] [--seed-contract FILE]

SPEC is a path to an OpenAPI 3.x (or Swagger 2) JSON/YAML file, or '-' for stdin (JSON).
  --format md        markdown table, one row per operation (default)
  --format json      list of operation records
  --seed-contract F  also write a JSON copy of SPEC where every operation has an operationId
                     (generated as <tag-or-first-segment>.<method>_<path-slug> when missing),
                     `x-status: exists` and an `x-source: "TODO(blueprint): handler file:line"` marker.
                     Operations whose 2xx response has no schema, or that stream (text/event-stream),
                     also get a TODO x-notes marker. blueprint_lint flags every TODO(blueprint) until an
                     agent replaces it with evidence. Rename operationIds to <domain>.<verb_object> and
                     record the old -> new map in research/api.md before the spec uses them.

Stdlib only; YAML input needs PyYAML. Exit 0 = ok, 2 = unreadable/invalid input.
Getting an OpenAPI export (write it to a scratch dir, never into the repo):
  Python web apps: import the module that defines the app object with the project's own environment
    and PYTHONPATH set to the source root, e.g.  python -c "import json; from pkg.server import app;
    print(json.dumps(app.openapi()))" > openapi.json   (FastAPI; other frameworks have their own export)
  Running server: curl -s http://localhost:PORT/openapi.json > openapi.json  (path varies by framework)
Auth: OpenAPI exports often omit security; "not in spec" means read the auth middleware/dependencies.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")


class InputError(Exception):
    pass


def load(spec: str):
    try:
        text = sys.stdin.read() if spec == "-" else Path(spec).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(f"cannot read {spec}: {exc}") from exc
    if spec != "-" and Path(spec).suffix.lower() in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except ImportError as exc:
            raise InputError("YAML input needs PyYAML (pip install pyyaml) or export the spec as JSON") from exc
        try:
            return yaml.safe_load(text)
        except yaml.YAMLError as exc:
            raise InputError(f"invalid YAML in {spec}: {exc}") from exc
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise InputError(f"invalid JSON in {spec}: {exc}") from exc


def slug(path: str) -> str:
    path = re.sub(r"^/(?:api/)?(?:v\d+/)?", "/", path)  # drop leading /api and /vN segments
    s = re.sub(r"\{([^}]+)\}", r"by_\1", path)
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").lower()
    return s or "root"


def gen_operation_id(method: str, path: str, op: dict) -> str:
    tags = op.get("tags") or []
    first = next((seg for seg in path.split("/") if seg and not seg.startswith("{")
                  and seg != "api" and not re.fullmatch(r"v\d+", seg)), "root")
    group = re.sub(r"[^A-Za-z0-9]+", "_", str(tags[0] if tags else first)).strip("_").lower() or "root"
    return f"{group}.{method}_{slug(path)}"


def ref_name(node) -> str:
    return node["$ref"].rsplit("/", 1)[-1] if isinstance(node, dict) and isinstance(node.get("$ref"), str) else ""


def schema_name(node) -> str:
    if not isinstance(node, dict):
        return ""
    if ref_name(node):
        return ref_name(node)
    if node.get("type") == "array" and isinstance(node.get("items"), dict):
        inner = schema_name(node["items"])
        return f"{inner}[]" if inner else "array"
    for key in ("anyOf", "oneOf", "allOf"):
        if isinstance(node.get(key), list):
            return " | ".join(filter(None, (schema_name(n) for n in node[key]))) or key
    return str(node.get("type", ""))


def body_info(op: dict) -> str:
    rb = op.get("requestBody")
    if isinstance(rb, dict):
        if ref_name(rb):
            return f"$ref {ref_name(rb)}"
        content = rb.get("content") or {}
        parts = [f"{mt}: {schema_name(c.get('schema'))}".rstrip(": ") for mt, c in content.items() if isinstance(c, dict)]
        return "; ".join(parts)
    body = [p for p in op.get("parameters", []) if isinstance(p, dict) and p.get("in") == "body"]  # swagger 2
    return "; ".join(schema_name(p.get("schema")) for p in body)


def responses_info(op: dict) -> str:
    out = []
    for code, resp in (op.get("responses") or {}).items():
        if not isinstance(resp, dict):
            continue
        if ref_name(resp):
            out.append(f"{code} $ref {ref_name(resp)}")
            continue
        content = resp.get("content") or {}
        if isinstance(content, dict) and content:
            mt, c = next(iter(content.items()))
            c = c if isinstance(c, dict) else {}
            name = schema_name(c.get("schema") or c.get("itemSchema"))
            out.append(f"{code} {mt}{(' ' + name) if name else ''}")
        elif isinstance(resp.get("schema"), dict):  # swagger 2
            out.append(f"{code} {schema_name(resp['schema'])}")
        else:
            out.append(str(code))
    return ", ".join(out)


def param_label(p: dict) -> str:
    if ref_name(p):
        return f"$ref:{ref_name(p)}"
    return f"{p.get('in', '?')}:{p.get('name', '?')}{'*' if p.get('required') else ''}"


def auth_label(sec) -> str:
    if sec is None:
        return "not in spec"
    if sec == []:
        return "none"
    if isinstance(sec, list) and any(s == {} for s in sec):
        return "optional"
    return "required"


def iter_ops(spec: dict):
    for path, item in (spec.get("paths") or {}).items():
        if not isinstance(item, dict):
            continue
        shared = item.get("parameters", []) if isinstance(item.get("parameters"), list) else []
        for method in METHODS:
            op = item.get(method)
            if isinstance(op, dict):
                yield str(path), method, op, shared


def record(spec: dict, path: str, method: str, op: dict, shared: list) -> dict:
    own = op.get("parameters", []) if isinstance(op.get("parameters"), list) else []
    params = [p for p in list(shared) + list(own) if isinstance(p, dict)]
    text = str(op.get("summary") or op.get("description") or "").strip()
    return {
        "operationId": op.get("operationId") or gen_operation_id(method, path, op),
        "generated_id": "operationId" not in op,
        "method": method.upper(),
        "path": path,
        "tags": [str(t) for t in (op.get("tags") or [])],
        "summary": text.splitlines()[0] if text else "",
        "params": [param_label(p) for p in params],
        "body": body_info(op),
        "responses": responses_info(op),
        "auth": auth_label(op.get("security", spec.get("security"))),
        "deprecated": bool(op.get("deprecated")),
    }


def to_markdown(recs: list[dict], title: str) -> str:
    lines = [f"# Endpoint inventory: {title}", "",
             f"{len(recs)} operations. `*` = required parameter. Generated by openapi_to_inventory.py; "
             "verify against router source before relying on auth/semantics. Auth \"not in spec\" means the "
             "export declares no security: read the auth middleware/dependencies and confirm the check is "
             "actually reachable.", "",
             "| operationId | Method | Path | Tags | Summary | Params | Body | Responses | Auth |",
             "|---|---|---|---|---|---|---|---|---|"]

    def esc(s) -> str:
        return str(s).replace("|", "\\|").replace("\n", " ")

    for r in recs:
        oid = r["operationId"] + (" (generated)" if r["generated_id"] else "") + (" (deprecated)" if r["deprecated"] else "")
        lines.append("| " + " | ".join(esc(x) for x in (
            f"`{oid}`", r["method"], f"`{r['path']}`", ", ".join(r["tags"]), r["summary"],
            ", ".join(r["params"]), r["body"], r["responses"], r["auth"])) + " |")
    return "\n".join(lines) + "\n"


def seed_contract(spec: dict) -> tuple[dict, list[str]]:
    seeded = copy.deepcopy(spec)
    notes: list[str] = []
    explicit = [op["operationId"] for _, _, op, _ in iter_ops(seeded) if isinstance(op.get("operationId"), str)]
    dupes = sorted({o for o in explicit if explicit.count(o) > 1})
    if dupes:
        notes.append(f"duplicate explicit operationIds kept as-is (fix them in the backend or the contract): {dupes}")
    seen = set(explicit)
    for path, method, op, _ in iter_ops(seeded):
        if not isinstance(op.get("operationId"), str):
            base = oid = gen_operation_id(method, path, op)
            n = 2
            while oid in seen:
                oid, n = f"{base}_{n}", n + 1
            seen.add(oid)
            op["operationId"] = oid
        op.setdefault("x-status", "deprecated" if op.get("deprecated") else "exists")
        op.setdefault("x-source", "TODO(blueprint): handler file:line")
        problem = response_problem(op)
        if problem:
            op.setdefault("x-notes", f"TODO(blueprint): {problem}")
            notes.append(f"{method.upper()} {path}: {problem}")
    return seeded, notes


def response_problem(op: dict) -> str:
    """Why a seeded operation cannot be trusted as 'exists' without reading code ('' if fine)."""
    responses = op.get("responses") if isinstance(op.get("responses"), dict) else {}
    ok = [r for code, r in responses.items() if str(code).startswith("2") and isinstance(r, dict)]
    for r in ok:
        content = r.get("content") if isinstance(r.get("content"), dict) else {}
        if "text/event-stream" in content:
            return "streaming response: document the event envelope from the producer code"
        for media in content.values():
            schema = (media or {}).get("schema") if isinstance(media, dict) else None
            if schema in (None, {}) and not (media or {}).get("itemSchema"):
                return "2xx response schema missing in the export: read the handler"
    return ""


def write(path: str, text: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--out", help="write inventory here instead of stdout")
    ap.add_argument("--seed-contract", help="write a seeded JSON contract here")
    args = ap.parse_args(argv)
    try:
        spec = load(args.spec)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not isinstance(spec, dict) or not isinstance(spec.get("paths"), dict):
        print("error: not an OpenAPI/Swagger document (no 'paths' object)", file=sys.stderr)
        return 2
    recs = [record(spec, *t) for t in iter_ops(spec)]
    title = str((spec.get("info") or {}).get("title", args.spec)) if isinstance(spec.get("info"), dict) else args.spec
    out = to_markdown(recs, title) if args.format == "md" else json.dumps(recs, indent=2, default=str) + "\n"
    if args.out:
        write(args.out, out)
        print(f"wrote {len(recs)} operations to {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(out)
    if args.seed_contract:
        seeded, notes = seed_contract(spec)
        write(args.seed_contract, json.dumps(seeded, indent=2, default=str) + "\n")  # default=str: YAML dates
        for n in notes[:15]:
            print(f"warning: {n}", file=sys.stderr)
        if len(notes) > 15:
            print(f"warning: ... and {len(notes) - 15} more (search the seed for TODO(blueprint))", file=sys.stderr)
        print(f"wrote seeded contract to {args.seed_contract}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
