# Testing strategy: {{PROJECT_NAME}}

> **Suggested by the frontend-prototype-blueprint skill.** These are recommendations, not constraints. Follow the project's conventions and ADRs where they differ, and record deviations as ADRs. This blueprint contains no tests. Implementing agents write them.

## Test types and what they prove

| Type | Proves | Scope / data | Gates merges? |
|---|---|---|---|
| Backend ⇄ contract parity | Routes, schemas and status codes equal the contract | Boot the app and compare routes and the generated spec with `contracts/` | yes |
| Frontend ⇄ contract parity | Every client call and handled event exists in the contract, and every subscribed event has a handler | Static or runtime scan of the client | yes |
| Fixture conformance | Mock fixtures and handlers match the response schemas | Schema validation of the fixtures | yes |
| Store / reducer unit | Realtime handling: dedupe, ordering, partial frames, reconnect cursor | Recorded event tapes (simulator or mock-mode backend) | yes |
| Component | Every state in spec/04 (loading, empty, error, domain states) | Mock adapter | yes |
| E2E | Every WF-nn workflow | Against mocks, then against the real backend in a test/mock mode | yes (critical flows) |
| Consistency triad (realtime) | Source events ⇄ client store ⇄ rendered DOM agree after replay and after reconnect | E2E harness with debug hooks in test builds | yes |
| Visual regression | Stable screens look right in light and dark | Deterministic data and frozen animations | optional |
| Accessibility | WCAG level per route/state; keyboard-only critical paths | axe-style scan plus scripted keyboard paths | yes |
| Performance | The budgets in spec/07 | Synthetic large tapes/datasets | nightly |
| Live conformance | The running server matches the contract under generated inputs | Property-based contract testing / validating proxy | nightly |

## Acceptance criteria → tests

| Test ID | Covers (spec AC / WF / operation) | Type |
|---|---|---|
| {{T-SCR04-01}} | {{spec/04 §8 AC 1}} | {{component}} |

Agent-driven exploratory browser testing can find issues. Only deterministic suites gate merges.
