# P1 Discovery: map what exists, with evidence

Contents: 1. Tracks and input budget · 2. Extraction checklists · 3. Output format · 4. Orchestrator verification sweep · 5. Gate

Goal: an evidence-backed inventory that later phases cite instead of re-reading the codebase.

## 1. Tracks and input budget

| Track | Output | Typical sources |
|---|---|---|
| A. API surface | `research/api.md` (+ `research/api-inventory.md` from the script) | routers/controllers, schemas/DTOs, auth middleware and dependencies, error handlers, OpenAPI export |
| B. Domain and lifecycles | `research/domain.md` | ORM models/migrations/ERD, state enums, services that change state, workers/jobs |
| C. Realtime and async | `research/realtime.md` | SSE/WebSocket/polling endpoints, event producers, outbox/queues, job progress, cost/usage meters |
| D. Existing frontend and design assets | `research/frontend-current.md` | current client code, design tokens, component libs, mockups, tests |
| E. Requirements and NFRs | `research/requirements.md` | product spec, README, tickets, ADRs, architecture docs, explicit exclusions |

Which tracks to run, by mode:
- **Mode A:** A, B, C (if realtime exists), E, plus D when a current UI exists.
- **Mode B:** E, plus D if designs exist.
- **Mode C:** all tracks. Track D's call inventory is mandatory.

Merge or split tracks to fit the codebase. For example, split A by domain above about 60 endpoints.

**Input budget:**
- Read source files over 1,000 lines by section or line range (grep for the route or function first), never whole.
- Grep architecture and spec docs for the relevant sections.
- Record the files and ranges read in each research file's Scope line.

**OpenAPI export (track A):**
- Export with the project's own environment into a scratch dir outside the repo (`scripts/openapi_to_inventory.py --help` shows how).
- Run the script with `--out <root>/research/api-inventory.md`, and start track A from that inventory.

## 2. Extraction checklists

**A. API surface**, per endpoint:
- method, path, `file:line`
- auth and ownership
- params, body and response schemas (field names, types, enums)
- status codes and the error body
- pagination, streaming or long-running behaviour
- side effects and preconditions (allowed states)
- the UI feature it serves

Global items:
- base path, CORS, static serving, the error envelope
- **auth, current vs intended**:
  - name the enforcing code path (middleware, dependency, decorator)
  - confirm it is **reachable**: no unconditional early return, bypass flag or mock identity before the check
  - list every public/allow-listed path and what data it returns
  - record current and intended behaviour separately, each with evidence

Also produce:
- **Frontend-relevant gaps:** data the UI will need that no endpoint provides (lists with status, detail fetches, history, heavy-content fetch, rename/delete, current-user profile).
- **operationId rename map:** `| method path | current operationId | proposed <domain>.<verb_object> |`. The spec, the prototype's `ds.call` IDs and the contract all use the proposed names.

**B. Domain and lifecycles**:
- entity catalogue: key columns, relations, ownership/tenancy scope, which screen shows each entity
- state machines: states, transitions, triggers, who triggers, guards; **exact enum values**, including states the DB allows but nothing writes
- derived values the UI shows (scores, progress, totals): formula and source
- spec vs code discrepancies

**C. Realtime and async**:
- **Transport and envelope**, read from the producer code, not from OpenAPI: every field, ordering/sequence, resume cursor, heartbeat, end-of-stream rule, size limits, backpressure/close behaviour, auth.
- **Event catalogue**: type, payload fields, producer, when emitted, and which UI element it must update.
- Backfill/replay endpoints, and retention (what is lost after N days).
- A recommended client reconnect algorithm.
- For long-running jobs: progress signals, cost/usage signals, control actions (pause/stop/resume) and their effects.

**D. Existing frontend**:
- inventory of screens, panels and modals
- per screen: endpoints called (method + path) and key DOM IDs or components
- current workflows step by step
- the client state model (caching, polling vs push)
- libraries and versions; design tokens
- bugs, dead code, accessibility and performance problems
- features specified but not implemented
- In mode C, also a **call inventory**: every endpoint the client calls, and which of them don't exist.

**E. Requirements and NFRs**:
- functional requirements with IDs (keep existing IDs)
- users/roles and permissions
- NFRs (latency, scale, accessibility, security)
- explicit exclusions (scope guard)
- open questions and assumptions
- the glossary of domain terms

## 3. Output format (every research file; flexible prose, but keep all sections)

```
# <Track>: <project>
Scope: <files and line ranges read>. Evidence tags: file:line; UNVERIFIED = not confirmed in code.
## 1..n  <checklist sections as tables>
## Gap candidates      | candidate | what the UI needs | evidence | suggested fix | interim fallback |
## Conflicts           | doc claim (doc:line) | code reality (file:line) | impact on UI |
## Open questions
## 15-line summary
```

Rules:
- Tables over prose. Cite `file:line` for every non-obvious statement.
- Copy names exactly. Mark unconfirmed items `UNVERIFIED`.
- Keep each file under about 900 lines (split by domain if larger), with a Contents line if it exceeds 100.

## 4. Orchestrator verification sweep

1. Read each file's summary, gap candidates and conflicts. Read other sections only when needed.
2. Resolve every `UNVERIFIED` item that would change UI behaviour or the contract with a targeted grep or read, and update the file (`Verified: file:line`). Always re-check auth reachability yourself.
3. Merge the gap candidates into one list and deduplicate. Assign `GAP-Bnn` / `GAP-Fnn` IDs when seeding `gaps.md` in P2.
4. Log the important conflicts in `run-log.md`, with the rule used (code wins unless the user says otherwise).

## 5. Gate

- Every API operation, entity state, event type and existing screen is catalogued with evidence.
- Gap candidates and conflicts sections exist in each relevant research file.
- `blueprint_lint.py <root> --phase 1` passes.
