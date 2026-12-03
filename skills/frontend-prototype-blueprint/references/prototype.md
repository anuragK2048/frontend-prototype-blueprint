# P5 Prototype: a runnable, mock-data UI shaped like production

Contents: 1. Stack decision · 2. Architecture · 3. The data-source seam · 4. Mock data · 5. Realtime simulator · 6. Scenario ribbon · 7. Build rounds and ownership · 8. Verification · 9. Gate

The prototype is the **reference implementation of the UX**: every screen, state and interaction from the spec, running on fixtures that match the contract. The production frontend later replaces the mock adapter, not the UI concepts.

## 1. Stack decision (record as the "Prototype stack" ADR)

| Condition | Choose |
|---|---|
| The production stack is **confirmed by the user** (or named in a manifest), Node/npm is available, and installs are allowed | **Same stack as production** (e.g. Vite + React/Vue/Svelte + TS), with in-app mock handlers or MSW. Highest reuse, slower start. |
| Otherwise (default stack only assumed, installs blocked, or speed matters) | **Zero-build static prototype**: `index.html` + native ES modules + CSS, served with `python3 -m http.server`. Libraries come from a CDN pinned to exact versions. Needs nothing beyond Python and a browser. |

Either way:
- Pin every external script to an exact version.
- Provide a fallback for heavy visualisation when WebGL or the CDN is unavailable.
- Add nothing the production stack would not accept.

## 2. Architecture (same layering in both stacks)

```
prototype/
  index.html                 shell mount points only (sidebar, main, side panels, overlay roots)
  PROTOTYPE.md               how to run, scenarios, architecture, data seam, gaps shown (template)
  AGENTS-BRIEF.md            shared rules for builders: ownership, contracts between owners, checks (template)
  styles/tokens.css          design tokens (light/dark, density)            visual-system owner
  styles/base.css            primitives/components                          visual-system owner
  styles/<group>.css         screen-group styles                            that group's owner
  data/contract-meta.js      operationId -> {method, path, status, gaps, partialOmit}; event names
  data/fixtures/<scenario>.js  one coherent fixture set per lifecycle scenario
  data/builders.js           seeded procedural builders for big structures (graphs, spans, logs)
  data/data-source.js        THE seam: ds.call / ds.subscribe / ds.emit (template)
  data/simulator.js          emits realtime envelopes identical to the contract
  state/store.js             single store + selectors; screens never touch fixtures directly
  shell/router.js            hash routes, deep links (selection in the URL), keyboard map
  shell/ribbon.js            prototype-only control ribbon
  screens/<group>.js         screen renderers grouped by owner; roots carry data-screen
  components/*.js            shared components; roots carry data-cmp
  viz/*.js                   complex visualisation behind create(el, data, opts) -> {update, destroy}
  qa/                        QA reports and qa/screens/pass<N>/ screenshots (QA agents only)
```

- Update the DOM **in place** (keyed patches or a small diff), not whole-screen re-renders. Re-renders steal focus and scroll, and remount canvases.
- Mark every screen root `data-screen="SCR-nn"` and every component root `data-cmp="CMP-kebab"` (lowercase). The docs, the QA and the lint link to code through these.

## 3. The data-source seam (`assets/templates/prototype/data-source.js`)

- `ds.call(operationId, params)`: resolves with the response body exactly as the contract defines it, or rejects with the contract's error envelope.
- `ds.subscribe(name, params, fn)`: returns an unsubscribe function. `name` is an event or stream ID, and `params` filter delivery (e.g. by `run_id`).
- **Always pass literal IDs** (`ds.call('runs.get_status', …)`). The lint can only check literals, and it warns on computed IDs.
- **Modes:**
  - `target` (default): every operation works, including `proposed` ones, so the intended UX is demonstrable.
  - `current-backend`: `proposed` operations reject with `501 NOT_IMPLEMENTED` plus the gap IDs, `partial` operations drop their `partialOmit` fields, and proposed events are not delivered. This shows the interim fallbacks the spec promises.
  - `http`: forwards to a real backend. It is reserved for the later production-wiring check, never used in this skill, and not exposed in the ribbon.
- Latency (default 80–300 ms) and an error-injection knob make loading and error states visible.
- **Screens call only `ds`.** A direct `fetch`, or reading fixtures from a screen, is an S1 QA finding.

## 4. Mock data

- **One scenario set per lifecycle state** the product has (e.g. new-user, draft, running, paused, needs-decision, failed, completed, expired). Each scenario is **isolated by entity IDs**: one scenario's data never shows on another scenario's screens. Data bleeding between scenarios is the most common S1.
- **Contract-shaped:** field names, enums and nesting copy the contract schemas exactly, including awkward parts (inconsistent ID names, string numbers). That makes the production swap mechanical. Validate fixtures against the JSON Schemas when tooling allows (e.g. Ajv 2020); otherwise contract agents spot-check them in P7.
- **Seeded procedural builders** for large structures. Keep them coherent: totals add up, timestamps line up with spans, IDs cross-reference.
- **Realistic, domain-agnostic content:** no real private data, and nothing impersonating a real organisation.
- **Edge content:**
  - long titles and unbroken tokens
  - zero items and thousands of items
  - unicode and RTL text
  - missing optional fields
  - unpriced or unknown values (they must show "—", not 0)

## 5. Realtime simulator

- It emits the **same envelope** as production: sequence numbers, scope, payload, and split frames if the contract has them. It calls `ds.emit(name, envelope)`, so the store reducers are exercised.
- Ticks advance coherent state: stages progress, counts grow, costs accumulate, nodes are added.
- It is controlled from the ribbon: play/pause, speed, step, complete run, drop connection (reconnecting state), replay from seq 0.
- Hidden tabs throttle timers. Expose `window.__proto.tick()` so QA can drive the simulator deterministically.

## 6. Scenario ribbon (prototype-only chrome)

A slim top bar marked "Prototype", with:
- scenario picker
- screen jump list (one entry per SCR)
- state override (loading / empty / error / reconnecting / offline / historical)
- data mode (target / current-backend)
- theme (light / dark / system)
- density
- simulator controls
- a `BUILD` stamp

Keep it behind one flag or file, outside the production component tree. It must fit at 1280 px without clipping its own buttons.

## 7. Build rounds and ownership

**Round 0, seams** (the orchestrator or one standard/deep agent):
- Copy the templates:

  | Skill file | Target |
  |---|---|
  | `assets/templates/prototype/data-source.js` | `prototype/data/` |
  | `assets/templates/prototype/contract-meta.js` | `prototype/data/` |
  | `assets/templates/prototype/PROTOTYPE.md` | `prototype/` |
  | `assets/templates/prototype/AGENTS-BRIEF.md` | `prototype/` |

- Create the directory layout and empty owned files, linked from `index.html`.
- Build tokens, router and store.
- Fill `contract-meta.js` with the provisional IDs from the spec, write the scenario skeletons and a simulator stub, and build the ribbon.
- Fill `AGENTS-BRIEF.md`: serve command, ownership table, and the contracts between owners.
- Gate: the page loads with an empty shell for every SCR.

**Round 1, parallel owners** (`briefs/prototype-owner.md`):

| Owner | Builds |
|---|---|
| Screen-group owners (2–3) | e.g. "chat + plan + settings", "live run + logs + costs", "report + detail views" |
| Visual system | Tokens, components, themes, density, responsive, print |
| Complex visualisation | Graphs and charts behind `create(el, data, opts)` returning `{update(delta), destroy()}` |
| Mock data and simulator | Fixtures, builders, simulator (merge into a screen owner on small projects) |

Each owner works through its spec sections and acceptance criteria, and verifies in the browser.

**Round 2, integration:** batch the "requests for other owners" into one fix brief per owner. Typical requests:
- cross-component events
- live-update hooks into visualisations
- context hand-off between panels
- responsive slide-overs

Then hand over to the QA loop.

## 8. Verification (every owner, every round)

- **Syntax:**
  - ES modules: `node --input-type=module --check < <file>`
  - classic scripts: `node --check <file>`
  - TypeScript: `tsc --noEmit`
  - Without Node: a clean browser console after a hard reload.

  Template-literal backticks inside HTML strings are a classic whole-app breaker.
- Load with a **cache-busting** query (`?v=<timestamp>`). Static servers and preview browsers serve stale CSS/JS.
- Console: zero errors and zero unhandled rejections across every screen.
- No literal `undefined`, `NaN` or `[object Object]` in visible text.
- No horizontal page overflow at 1440, 1280 and 1024 px. Spot-check 390 px for reading views.
- Both themes and both densities. Keyboard: tab order, visible focus, Esc closes overlays, shortcuts work.
- Run `blueprint_lint.py --phase 5` and fix what it reports (missing `data-screen`, undefined GAP references, non-literal `ds` IDs). From P7 on it also fails on `ds` IDs and `contract-meta.js` keys that are missing from the contract, so keep provisional IDs equal to the research rename map.

## 9. Gate

- Every SCR renders in each scenario where it applies, and the ribbon reaches every state.
- `current-backend` mode shows the fallbacks. `PROTOTYPE.md` and `AGENTS-BRIEF.md` are filled in.
- The lint for phase 5 has no errors.
