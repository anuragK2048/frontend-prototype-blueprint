# {{PROJECT_NAME}}: frontend-driven API contract

The contract is the source of truth for what the production UI needs. Runtime code stays authoritative for what exists today. Every operation is marked:

| `x-status` | Meaning | Backend action |
|---|---|---|
| `exists` | Implemented as described (`x-source` = file:line) | None. Keep it compatible. |
| `partial` | Exists but lacks fields or behaviour (`x-notes` = exact delta) | Close the linked GAP |
| `proposed` | Does not exist yet (full schema here) | Implement it per the linked GAP |
| `deprecated` | Still exists; the UI no longer uses it | Remove later |

## Files

{{tree: openapi.yaml, paths/*.yaml, schemas/*.yaml, (asyncapi.yaml)}}

## Endpoint matrix

| operationId | Method & path | Status | Gaps | Used by (x-ui) | Client policy |
|---|---|---|---|---|---|
| {{domain.verb_object}} | {{GET /api/v1/...}} | {{exists}} | {{—}} | {{SCR-nn, CMP-…}} | {{query · stale 30s · retry}} |

## Events

{{envelope summary, ordering/resume rules, end-of-stream rule, size limits, table of event types with x-ui}}

## Not used by the UI

{{backend routes deliberately left out of the contract, with reasons}}

## Bundling and validation (suggested for implementers)

- Bundle: {{e.g. `npx @redocly/cli bundle contracts/openapi.yaml -o contracts/dist/openapi.json` (check your version's flags)}}
- Parity, conformance and fixture checks: see `../guides/testing-strategy.md`
