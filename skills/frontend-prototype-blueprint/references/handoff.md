# P8 Handoff: guides that let agents build production end to end

Contents: 1. The four guides · 2. Implementation plan rules · 3. Backend guide rules · 4. Frontend architecture guide (suggested) · 5. Testing strategy (suggested) · 6. README dashboard · 7. Final review · 8. Gate

The handoff is complete when a fresh agent, given only `<root>/README.md`, can implement the backend gaps and then the production frontend **without new discovery**. Templates are in `assets/templates/guides/`.

## 1. The four guides (`<root>/guides/`)

| Guide | Nature | Answers |
|---|---|---|
| `implementation-plan.md` | **Plan** | What to build, in which order and waves, against which spec, contract and acceptance criteria |
| `backend-implementation.md` | **Guide** | How to close each GAP-B: contract operation, data/migration impact, auth, events, mandatory repo rules, verification, definition of done |
| `frontend-architecture.md` | **Suggested** | A production architecture that carries the prototype's UX, and the migration path from the prototype |
| `testing-strategy.md` | **Suggested** | Test types, what each proves, coverage of acceptance criteria and operations, tools. No tests are written by this skill. |

Both "Suggested" guides start with this banner (it is already in the templates):

> Suggested by the frontend-prototype-blueprint skill. These are recommendations, not constraints. Follow the project's conventions and ADRs where they differ, and record deviations as ADRs.

## 2. Implementation plan rules

- **Tasks:** `BE-nn` (backend/API/data), `FE-nn` (frontend) and `INF-nn` (build/CI/serving/tooling). Each row lists:
  - wave and goal
  - inputs: spec section links, operation IDs, GAP IDs, ADRs
  - **owned paths in the repo's real layout**
  - dependencies
  - acceptance criteria
  - suggested verification
  - size
  - agent tier
  - which tasks it can run in parallel with
- **Waves**, in dependency order (default):
  1. INF foundations: contract bundling and type generation, test harness choice
  2. **Blocker backend gaps**, interface first
  3. FE foundations: shell, tokens, typed client, realtime client and stores, a mock adapter reusing the prototype fixtures
  4. FE screens by group, first on mocks and then on the real API once their operations are `exists`
  5. Major gaps and screens
  6. Hardening: accessibility, performance, security, observability
  7. Minor gaps
- **Contract-first rule:**
  - A backend task is done when its operations behave as the contract says. The contract then flips to `x-status: exists` with `x-source`.
  - A frontend task switches from the mock adapter to the real client only for `exists` operations.
- Every wave ends with a gate: contract parity, the screen acceptance criteria, and `blueprint_lint.py` still passing after the status updates.

## 3. Backend guide rules

For every GAP-B, in plan order:
- the current behaviour, with evidence (and for security, proof that the check is reachable)
- the target operations
- the change, written as a contract diff
- data-model and migration impact (described, not written)
- auth and ownership
- the events affected
- error codes
- backward compatibility
- observability
- acceptance criteria and suggested verification

Also include:
- **Cross-cutting conventions** (error envelope, pagination, naming, auth), so new endpoints match existing ones.
- **Do-not-break invariants** from the repo's architecture docs and ADRs that touch the gaps.
- **Mandatory repo rules:** copy every "must" rule from the target repo's agent rules file (AGENTS.md, CLAUDE.md or equivalent) that applies to backend changes, with its verification command.

## 4. Frontend architecture guide (suggested)

Cover:
- **Stack:** respect an existing target stack, and suggest (never mandate) libraries.
- **Layers:**
  - routes → features → components → design system
  - a typed client generated from the contract
  - a server-state cache keyed from `x-client`
  - a realtime client feeding pure stores and selectors
- **Realtime:** the connection state machine, reconnect/backfill, sequence dedupe, rAF-batched rendering, REST reconciliation (from `spec/05`).
- **Mock reuse:** port the prototype fixtures and simulator into the mock and test layer (e.g. MSW), keeping the scenario names.
- **Migration from the prototype:** a `CMP-*` → production-module map, the tokens port, and which prototype-only pieces to drop (the ribbon, global demo state, `current-backend` mode).
- **Quality:** performance budgets, accessibility, security (sanitise untrusted content, CSP, secrets never in the client), error boundaries, diagnostics.
- **Folder layout and naming**, plus the repo's own frontend rules from its agent rules file.

## 5. Testing strategy (suggested)

Map each test type to what it proves:

| Test type | What it proves |
|---|---|
| Contract parity, both directions | Backend, frontend and contract agree |
| Fixture conformance | Mock data matches the contract schemas |
| Store/reducer tests | Realtime handling, using recorded event tapes |
| Component tests | Every spec/04 state |
| E2E | Every `WF-nn`, on mocks and then on the real backend (in the project's test or mock mode if it has one) |
| Consistency triad (realtime) | Source events ⇄ store ⇄ DOM agree after replay and reconnect |
| Visual regression | Stable screens look right |
| Accessibility | WCAG level per route, plus keyboard paths |
| Performance | The budgets in spec/07 |

- Give each acceptance criterion a suggested test ID (`T-SCR04-03`) and add it to traceability.
- Say which suites gate merges: deterministic suites gate; agent-driven exploratory testing only finds issues.

## 6. README dashboard (`<root>/README.md`)

Fill in:
- a summary
- **what is mock vs real**
- **achievability**: can the current backend serve the prototype? Give operation counts by `x-status`, which screens work today, which need which blocker gaps, and the fallbacks.
- the one run command
- the phase status table
- the top 5 open blocker gaps
- reading order: implementation plan → backend guide → spec → contract → traceability → suggested guides → the repo's own agent rules
- known limitations

## 7. Final review

Run one reviewer (`briefs/reviewer.md`, deep tier, read-only) that writes `<root>/review.md`. It checks:
- consistency across spec, prototype, contract, gaps and plan
- every proposed operation is scheduled, and every blocker gap has acceptance criteria
- banners are on the suggested guides
- no secrets or personal data
- no third-party assets in the prototype
- sampled `x-source` evidence is true

Fix its blocking findings, then run the final lint.

## 8. Gate

- `blueprint_lint.py <root> --phase 8` reports 0 errors: no placeholders, every guide and `review.md` exists.
- The reviewer reports no blocking issues.
- The run-log checklist is complete.
- Remaining warnings and deferrals are listed under README "Known limitations".
