# Prototype builders: shared brief

Every builder agent reads this first. The orchestrator owns this file and fills it in build round 0, from the stack ADR, the round-0 file layout and the spec's screen groups.

## Goal

Complete and polish every screen in `spec/04-feature-specs.md` as a mock-data prototype that matches the spec's states, interactions and acceptance criteria.

## Run and check

- Serve: {{command from round 0, e.g. python3 -m http.server 8765 run inside prototype/}}. Open with a cache-busting query `?v=<timestamp>`.
- Syntax:
  - ES module files: `node --input-type=module --check < <file>`
  - classic scripts: `node --check <file>`
  - TypeScript: `tsc --noEmit`
  - Without Node, rely on a clean browser console after a hard reload.
- Lint: `python3 {{SKILL_DIR}}/scripts/blueprint_lint.py {{ROOT}} --phase 5`.

## Ownership (edit only your files)

| Owner | Files | Screens / responsibility |
|---|---|---|
| {{screen-group owner, e.g. "project detail"}} | {{screens/project.js, styles/project.css}} | {{SCR-04, SCR-05}} |
| visual system | `styles/tokens.css`, `styles/base.css` | tokens, components, themes, density, responsive, print |
| visualisation | {{viz/*.js, styles/viz.css}} | {{graph/chart components}} |
| data + simulator | `data/fixtures/*`, `data/builders.js`, `data/simulator.js` | scenarios, coherent fixtures, realtime envelopes |
| orchestrator | `index.html`, `shell/*`, `state/*`, `data/data-source.js`, `data/contract-meta.js`, this file | seams, routing, ribbon |

Need a change in a file you don't own? Put it under "Requests for other owners" in your final report.

## Contracts between owners (keep backward compatible)

| Provider | API | Consumers |
|---|---|---|
| data-source | `ds.call(opId, params)`, `ds.subscribe(name, params, fn)`, `ds.setMode`, `ds.setScenario` | all screens |
| store | {{e.g. `store.get(path)`, `store.on(event, fn)`, selectors}} | screens |
| visualisation | `create(el, data, opts)` returning `{ update({nodesAdded, nodesUpdated, linksAdded}), destroy() }` | {{screens}} |
| visual system | CSS classes {{e.g. `.btn`, `.pill--<status>`, `.drawer`, `.empty-state`, `.skeleton`}} | all |
| cross-panel events | {{e.g. `window` CustomEvent `app:context-chip` with detail fields kind, id, label, excerpt}} | {{…}} |

## Rules

- Data only through `ds`, with **literal** operation IDs. Never call `fetch` from screens, and never read fixtures directly.
- Screen roots get `data-screen="SCR-nn"`. Component roots get `data-cmp="CMP-kebab"` (lowercase).
- Use design tokens only, and never hard-code colours outside `tokens.css`. Meet WCAG AA, checking with `scripts/contrast_check.py` in the skill.
- Live updates patch the DOM in place. Never re-render whole screens on a tick.
- Realistic, domain-agnostic mock content. No real private data and no third-party branding.
- Each scenario's data stays isolated to that scenario.
