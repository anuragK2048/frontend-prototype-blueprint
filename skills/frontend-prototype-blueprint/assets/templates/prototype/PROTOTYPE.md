# {{PROJECT_NAME}} UI prototype

**Mock-only.** Every screen gets its data from `data/data-source.js` (`ds.call` / `ds.subscribe`) using contract operation IDs, backed by scenario fixtures and a realtime simulator. The seam's `http` mode is not exposed in the ribbon. It exists only for later production-wiring checks.

## Run

```bash
{{e.g. python3 -m http.server 8765   # from this folder, then open http://localhost:8765/index.html?v=1}}
```

Requirements: {{browser version, optional CDN access for X (offline fallback: Y)}}.

## Prototype ribbon

| Control | Values |
|---|---|
| Scenario | {{list of scenario IDs with one-line meaning}} |
| Screen | one entry per SCR in spec/04 |
| State override | loading · empty · error · reconnecting · offline · historical |
| Data mode | **target** (intended UX, including proposed operations) · **current-backend** (proposed → 501, partial fields dropped, showing the gap fallbacks) |
| Theme / density | light · dark · system / comfortable · compact |
| Simulator | play/pause · speed · step · complete run · drop connection · replay |
| Build stamp | `BUILD` constant shown in the ribbon (QA records it) |

## Architecture

{{short tree of the folders with one line each, ownership summary, link to AGENTS-BRIEF.md}}

## Data seam → production

1. Production keeps the UI concepts and replaces `data-source.js` with a typed client generated from the contract.
2. The fixtures in `data/fixtures/` become mock-adapter or test handlers. Keep the scenario names.
3. `data/simulator.js` emits the production envelope. Recorded runs can replace it in tests.

## Screens

| SCR | Name | Main components (CMP) | Operations / events |
|---|---|---|---|
| {{SCR-01}} | {{…}} | {{CMP-…}} | {{…}} |

## Known gaps shown in the prototype

{{GAP-IDs with how the target vs current-backend modes differ}}
