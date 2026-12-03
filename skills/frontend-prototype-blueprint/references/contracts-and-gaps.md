# P7 Contracts, gaps, ADRs and traceability

Contents: 1. Format choice · 2. Layout and templates · 3. Extensions · 4. Procedure · 5. Events · 6. Gap register · 7. ADRs · 8. Traceability · 9. Suggested verification (for implementers) · 10. Gate

The contract is **frontend-driven**. It describes what the production UI needs, marks what the backend already provides, and specifies precisely what must change. Backend agents implement against it. Frontend agents generate types and clients from it.

## 1. Format choice

| Situation | Format |
|---|---|
| The project already maintains a contract (OpenAPI, GraphQL SDL, protobuf) | **Extend it** in its own language. Keep its existing operation IDs (the lint only warns on their format). For SDL/proto, also keep `contracts/operations.txt` and `events.txt` (one ID per line) so the lint can check references. |
| REST (default) | **OpenAPI 3.1**, YAML, split per domain with `$ref`. Bundle it for tools that need one file. |
| SSE streams | An OpenAPI operation with a `text/event-stream` response whose `schema` is the event envelope (OpenAPI 3.2 offers `itemSchema`; use it only if your tooling supports it). Event payload schemas carry `x-event: <NAME>`. |
| WebSocket or message broker | **AsyncAPI 3.0** in `contracts/asyncapi.yaml`. Message keys are the wire event names, and operation keys are the subscribable IDs. |

Record the format and the realtime transport in an ADR.

## 2. Layout and templates

```
contracts/
  README.md                 how to read it; endpoint matrix; events; "not used by the UI"; bundling notes
  openapi.yaml              root: info, servers, security, tags, paths -> $ref into paths/*
  paths/<domain>.yaml       path items keyed by short names; every operation has operationId + x-* fields
  schemas/<domain>.yaml     entities, requests, responses, enums
  schemas/common.yaml       error envelope and shared types
  schemas/events.yaml       envelope + per-event payloads (x-event), for SSE
  asyncapi.yaml             only for WebSocket/broker
```

| Template (`assets/templates/contracts/`) | Target |
|---|---|
| `openapi.yaml` | `contracts/openapi.yaml` |
| `paths-domain.yaml` | `contracts/paths/<domain>.yaml` |
| `schemas-domain.yaml` | `contracts/schemas/<domain>.yaml` |
| `schemas-common.yaml` | `contracts/schemas/common.yaml` |
| `schemas-events.yaml` | `contracts/schemas/events.yaml` |
| `asyncapi.yaml` | `contracts/asyncapi.yaml` |
| `README.md` | `contracts/README.md` |

The templates use an example `projects` domain showing `exists`, `partial` and `proposed` operations and an SSE stream. Replace the example entirely.

Operation IDs follow `<domain>.<verb_object>` (`projects.get`), the same IDs used by `ds.call`, `contract-meta.js`, traceability and the implementation plan. Never rename an ID after P7 without updating every reference; the lint will catch the stale ones.

## 3. Extensions

Every operation carries these fields. `x-status`, `x-ui` and `x-req` also go on event payloads.

| Field | Values | Rule |
|---|---|---|
| `x-status` | `exists` · `partial` · `proposed` · `deprecated` | Required. `deprecated` also sets `deprecated: true`. |
| `x-gaps` | `[GAP-B04, …]` | Required for `partial` and `proposed` |
| `x-source` | `src/api/projects.py:212` | Required for `exists` and `partial`: real `file:line` of the handler. Never leave a seed placeholder. |
| `x-ui` | `[SCR-07, CMP-report-pill]` | Consumers in the spec and prototype |
| `x-req` | `[FR-008]` | Requirements served |
| `x-client` | `{kind: query\|mutation\|stream, cacheKey, staleMs, retry, invalidates, timeoutMs}` | Client policy for production |
| `x-fallback` | text | Interim UI behaviour while the gap is open (mirrors `gaps.md`) |
| `x-notes` | text | For `partial`: the exact delta (fields to add, behaviour to change) |

## 4. Procedure

1. **Seed what exists.**
   - With an OpenAPI export (exported into a scratch dir): `python3 <skill-dir>/scripts/openapi_to_inventory.py <export.json> --seed-contract <scratch>/seed.json`.
   - Split the seed into domain files.
   - Apply the research rename map to the operation IDs.
   - Replace every `TODO(blueprint)` marker with real `file:line` evidence (`x-source`) or a schema read from the handler (`x-notes`). The lint fails while any marker remains at phase 8, and an `exists` operation without `x-source` fails at phase 7.
   - Without an export, transcribe `research/api.md`.
2. **Collect UI needs:** the prototype's literal `ds.call(` / `ds.subscribe(` IDs, `data/contract-meta.js`, and every spec "Data" section. Each need maps to one of:
   - an existing operation (`exists`)
   - an existing operation that must change (`partial`, with `x-notes`)
   - a new operation (`proposed`, with full schemas and examples)

   Keep the prototype's IDs so the references stay valid.
3. **Mirror the code exactly** for `exists`/`partial`: field names, every enum value (including values nothing writes yet), status codes, the error envelope and auth. Record inconsistencies (e.g. two names for one ID field, 200 `[]` on not-found) as gaps; never fix them silently in the contract.
4. **Design proposed operations for minimal backend friction:**
   - follow the existing naming, pagination, error and auth conventions
   - make additive changes where possible
   - name the existing service or query to reuse
5. Add **`x-client`** per operation: kind, cache key, staleness, retry (never retry 4xx except 408/429), invalidations, long timeouts.
6. **Fixtures:** validate the prototype fixtures against the response schemas (Ajv 2020 or equivalent) when available; otherwise spot-check 3–5 per domain. Fix mismatches in the fixtures (via the prototype owner) unless the contract is wrong.
7. **Parity:**
   - every backend route is in the contract or listed under "Not used by the UI" in `contracts/README.md`
   - every `exists`/`partial` operation has `x-source`
   - every `partial`/`proposed` operation has `x-gaps`
   - every `contract-meta.js` key exists in the contract

## 5. Events (realtime)

Specify, from the producer code:
- the envelope (every field, versioning)
- ordering and sequence semantics
- resume cursor and backfill endpoints
- heartbeat
- the end-of-stream rule
- size limits and splitting
- slow-consumer behaviour
- auth and ownership
- retention (what is lost after N days, and the durable REST fallbacks)

Then add one payload schema per event type, with `x-event`, `x-status`, `x-ui` and producer notes. Missing durable read endpoints for event-only data (history, breakdowns, decisions) are typical `major` gaps.

## 6. Gap register (`<root>/gaps.md`, from `assets/templates/gaps.md`)

One row per gap, defined in the **first column** (the lint reads definitions there).

| Column | Content |
|---|---|
| ID | `GAP-Bnn` (backend/API/data), `GAP-Fnn` (frontend/infra/tooling) |
| Priority | **blocker** blocks a core spec flow · **major** important for completeness · **minor** nice to have |
| Summary | One sentence |
| Evidence | `file:line` of the current behaviour |
| Contract change | Operation IDs (`proposed`/`partial`) that close it |
| Interim fallback | What the UI does until it closes (implementable today) |
| Screens | Affected SCR IDs |
| ADR | If a decision is needed |
| Acceptance criteria | Testable statements for the backend implementer |
| Status | open / in-progress / closed |

The register also has a "Spec ↔ code conflicts" table; the UI follows the code.

**Parallel authoring:**
- Give each contract agent a reserved ID range **above the highest ID currently in `gaps.md`** (e.g. the next ten numbers), plus a staging file `<root>/gaps/<domain>.md` from `assets/templates/gaps-domain.md`.
- The lint treats staged rows as definitions, so references resolve during the batch.
- Afterwards the orchestrator merges the staged rows into `gaps.md` (deduplicating), deletes the staging files, and re-runs the lint.

## 7. ADRs

- Write one for each decision with long-term cost: prototype stack, contract format, realtime transport, auth/session model, pagination, client state architecture, error-envelope normalisation, export strategy.
- The **auth/session ADR** must include a "Current behaviour" section with `file:line` evidence of what the code actually enforces (reachability included).
- Use the MADR-minimal template (`assets/templates/adr.md`), status **Proposed**.
- Place ADRs in the repo's ADR folder with its numbering, or in `<root>/adr/` if the repo has none. Reference them as `ADR-NNNN`, and only after the file exists.
- Never edit accepted ADRs. Supersede them with a new one.

## 8. Traceability (`<root>/traceability.md`, from `assets/templates/traceability.md`)

```
| Req | Screen | Component | Operations | Events | Gaps | ADRs | Tests (suggested) | Status | Notes |
```

The lint parses the **Operations** and **Events** columns: IDs only, comma-separated, with notes in **Notes**.
- One row per (screen, component) pair that touches data.
- Every `proposed`/`partial` operation appears in at least one row.
- Every in-scope requirement appears in a row, or in the out-of-scope table with a reason.

## 9. Suggested verification (for implementers; do not write these tests here)

Describe these in `guides/testing-strategy.md`:
- **Backend ⇄ contract parity:** boot the app and compare its routes and generated OpenAPI with `contracts/`.
- **Frontend ⇄ contract parity:** every client call and handled event exists in the contract, and every subscribed event has a handler.
- **Live conformance:** property-based contract testing against a running server, or a validating proxy.
- **Fixture conformance:** mock fixtures validated against the schemas in CI.

## 10. Gate

- `blueprint_lint.py <root> --phase 7` reports 0 errors.
- Every `ds.call`/`ds.subscribe` ID and `contract-meta.js` key resolves.
- Every `partial`/`proposed` operation has a GAP with acceptance criteria and a fallback.
- `contracts/README.md` has the endpoint matrix.
