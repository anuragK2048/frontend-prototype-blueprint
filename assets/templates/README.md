<!-- Template: links are relative to the blueprint root and resolve once this file is copied there. -->
# {{PROJECT_NAME}}: frontend blueprint

{{ONE_PARAGRAPH_SUMMARY: what the product is, what this blueprint covers, mode A/B/C}}

> Produced with the frontend-prototype-blueprint skill. **The prototype is mock-only.** All data flows through the `ds` seam in `prototype/data/data-source.js`, using contract operation IDs. The seam's `http` mode exists only for later production-wiring checks.

## What is mock vs real

| Part | State |
|---|---|
| Prototype UI | Mock data and simulated realtime, running locally |
| Contract operations | {{N_EXISTS}} exists · {{N_PARTIAL}} partial · {{N_PROPOSED}} proposed · {{N_DEPRECATED}} deprecated |
| Backend gaps | {{N_BLOCKER}} blocker · {{N_MAJOR}} major · {{N_MINOR}} minor (see [gaps.md](gaps.md)) |
| Production frontend | Not built yet. Plan in [guides/implementation-plan.md](guides/implementation-plan.md) |

**Can the current backend serve this prototype?** {{one honest paragraph: which screens work on `exists` operations today, which need which blocker gaps, and what the interim fallbacks are}}

## Run the prototype

```bash
{{ONE_COMMAND e.g. cd prototype && python3 -m http.server 8765  # then open http://localhost:8765/index.html}}
```

See [prototype/PROTOTYPE.md](prototype/PROTOTYPE.md) for the scenarios, the ribbon and the data seam.

## Reading order for implementing agents

1. [guides/implementation-plan.md](guides/implementation-plan.md): tasks, waves, acceptance criteria
2. [guides/backend-implementation.md](guides/backend-implementation.md): how to close each backend gap
3. [spec/README.md](spec/README.md): the UI/UX specification
4. [contracts/README.md](contracts/README.md): the frontend-driven API contract
5. [traceability.md](traceability.md): requirement → screen → component → operation → gap → ADR → test
6. [guides/frontend-architecture.md](guides/frontend-architecture.md) and [guides/testing-strategy.md](guides/testing-strategy.md) (suggested)
7. The target repo's own agent rules file (AGENTS.md / CLAUDE.md): its mandatory steps still apply

## Phase status

| Phase | Status | Output |
|---|---|---|
| P0 Setup | {{status}} | [run-log.md](run-log.md) |
| P1 Discover | {{status}} | [research/](research/) |
| P2 Specify | {{status}} | [spec/](spec/) |
| P3 UX research | {{status}} | `inspiration/` (images not committed) |
| P4 Refine | {{status}} | spec/01 pattern table |
| P5 Prototype | {{status}} | [prototype/](prototype/) |
| P6 QA loop | {{status}} | [prototype/qa/](prototype/qa/) |
| P7 Contracts | {{status}} | [contracts/](contracts/), [gaps.md](gaps.md), [traceability.md](traceability.md) |
| P8 Handoff | {{status}} | [guides/](guides/), [review.md](review.md) |

## Top open blocker gaps

{{up to 5 bullets: GAP-ID - summary - interim fallback}}

## Known limitations

{{deferred QA items, remaining lint warnings with reasons, unresolved questions}}
