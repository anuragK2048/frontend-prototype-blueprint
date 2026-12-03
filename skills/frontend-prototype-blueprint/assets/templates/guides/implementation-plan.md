# Implementation plan: {{PROJECT_NAME}}

Plan for taking the blueprint to production. Each task is self-contained: an agent can pick up a task, read only its inputs, edit only its owned paths, and prove it done with its acceptance criteria.

**Contract-first rule:**
- A backend task is done when its operations behave as the contract says. The contract then flips to `x-status: exists` with `x-source`.
- A frontend task switches from the mock adapter to the real client only for operations that are `exists`.

## Waves (run the tasks inside a wave in parallel)

| Wave | Tasks | Gate to leave the wave |
|---|---|---|
| 1 Foundations | {{INF-01, INF-02}} | Contract bundles, types generate, CI runs the parity checks |
| 2 Blocker backend gaps | {{BE-01 … BE-05}} | The blocker gaps' operations are `exists`; backend ⇄ contract parity passes |
| 3 Frontend foundations | {{FE-01 … FE-04}} | Shell, tokens, typed client, realtime client and stores, mock adapter reusing the prototype fixtures |
| 4 Screens | {{FE-05 …}} | Each screen meets its spec/04 acceptance criteria on the mocks, then on the real API |
| 5 Major gaps and screens | {{…}} | … |
| 6 Hardening | {{…}} | Accessibility, performance, security and observability budgets from spec/07 |
| 7 Minor gaps | {{…}} | … |

## Tasks

Owned paths use the target repo's real layout. The examples below are placeholders.

| ID | Wave | Goal | Inputs (spec §, operations, gaps, ADRs) | Owned paths | Depends on | Acceptance criteria | Verify (suggested) | Size | Agent tier | Parallel with |
|---|---|---|---|---|---|---|---|---|---|---|
| {{BE-01}} | {{2}} | {{close GAP-Bnn: …}} | {{spec/03 WF-02; ops: domain.verb_object; GAP-Bnn; ADR-NNNN}} | {{<backend src>/…, <migrations>/…}} | {{INF-01}} | {{from gaps.md}} | {{parity test, unit tests}} | {{M}} | {{standard}} | {{BE-02, BE-03}} |
| {{FE-05}} | {{4}} | {{build SCR-04 …}} | {{spec/04 §8; CMP-…; ops …}} | {{<frontend src>/features/…}} | {{FE-01, BE-02}} | {{spec/04 §8 AC}} | {{component + E2E}} | {{L}} | {{standard}} | {{FE-06}} |

## Risks and open questions

{{list, each with an owner or a decision needed}}
