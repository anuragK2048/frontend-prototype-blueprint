# Backend implementation guide: {{PROJECT_NAME}}

How to close every backend gap (`GAP-B*`) so that the contract's `partial`/`proposed` operations become `exists`. The order follows the waves in the implementation plan (`implementation-plan.md` in this folder). This guide describes changes. It contains no code.

## Cross-cutting conventions (match the existing backend)

| Concern | Convention (with evidence) |
|---|---|
| Routing / naming | {{e.g. /api/v1/<domain>/…, snake_case fields (file:line)}} |
| Auth and ownership | {{mechanism; ownership check pattern (file:line)}} |
| Errors | {{envelope and codes (file:line)}} |
| Pagination | {{cursor/limit, or "none yet - see ADR-NNNN"}} |
| Realtime | {{transport, envelope, invariants (link project ADRs/architecture docs)}} |

## Do-not-break invariants

{{bullets from the project's architecture docs/ADRs that the gaps touch, each linked}}

## Mandatory repo rules

{{every "must" rule from the target repo's agent rules file (AGENTS.md / CLAUDE.md or equivalent) that applies to backend changes, each with its verification command, e.g. architecture-model sync, schema/ERD regeneration, required test gates}}

## Gaps

### {{GAP-Bnn}}: {{title}} ({{blocker / major / minor}})

- **Current behaviour:** {{…}} (`{{file:line}}`; for security, confirm the check is reachable)
- **Target operations:** {{domain.verb_object}} (`x-status: {{partial/proposed}}`)
- **Change:** {{the contract delta in words: fields, params, status codes}}
- **Data / migration impact:** {{tables, columns, indexes, backfill. Describe only, don't write it.}}
- **Auth / ownership:** {{rule}}
- **Events affected:** {{none / which, and the invariants that apply}}
- **Backward compatibility:** {{how existing clients keep working}}
- **Observability:** {{logs, metrics, traces to add}}
- **Acceptance criteria:** {{copied from gaps.md}}
- **Verification (suggested):** {{parity test, unit/integration tests, manual check}}
- **Definition of done:** the contract flips to `exists` with `x-source`, and the gap is marked closed in `gaps.md`.
