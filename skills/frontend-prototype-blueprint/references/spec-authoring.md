# P2 Specify and P4 Refine: the UI/UX specification

Contents: 1. Document set · 2. Section requirements · 3. Writing rules · 4. Default UX principles to consider · 5. P4 refinement · 6. Gate

The spec answers: what every screen shows, where its data comes from, how it behaves in every state, and how it is accepted. An agent must be able to build any screen from the spec, the contract and the prototype alone.

## 1. Document set (`<root>/spec/`, from `assets/templates/spec/`)

All eight files are required, with these exact names (the lint checks them). A small project keeps short files rather than merging them.

| File | Purpose |
|---|---|
| `README.md` | Version, reading order, non-negotiables (5–8 bullets), glossary |
| `01-product-ux-principles.md` | Users and jobs, UX principles, scope guard, research patterns `I-nn` (P4), anti-patterns |
| `02-information-architecture.md` | Object model, routes/deep links, shell and layout per breakpoint, state-dependent layout, global states, keyboard map |
| `03-workflows.md` | `## WF-nn <Name>` flows: trigger → steps → operations → state transitions → UI feedback → edge cases → gaps |
| `04-feature-specs.md` | `## N. SCR-nn <Name>` per screen (and major shared components): purpose, data, anatomy, states, interactions, acceptance criteria |
| `05-data-and-realtime.md` | Endpoint map, error normalisation, realtime state machine and reconnect, event → store → UI table, reconciliation, client bugs to fix, caching |
| `06-design-system.md` | Tokens (light/dark), typography, verified contrast, semantic scales with redundant encodings, components, motion, copy |
| `07-quality.md` | Performance budgets, accessibility, security, testing approach (suggested), delivery phases, acceptance checklist, link to `../gaps.md` |

## 2. Section requirements

**`03` workflows:**
- Each numbered step names the exact operation (provisional `<domain>.<verb_object>` IDs from the research rename map).
- Each step says what the UI shows while pending, on success and on each error code.
- List the edge cases: double submit, concurrent change (409), offline, permission, empty data, timeouts.
- List the blocking gaps with their interim fallback.

**`04` screens:**
- **Purpose** and **placement**.
- **Data**: operations, events, stores.
- **Anatomy**: every component that becomes a `CMP-*`.
- **States**: loading, empty, live, partial, error, permission, historical, plus every domain state.
- **Interactions**: optimistic vs server-confirmed; confirmations for destructive actions.
- **Acceptance criteria**: testable statements.

**`05`:** must include the **event → store mutation → UI surfaces** table and the never-persist list.

**`06`:**
- Every colour token has light and dark values.
- Verify contrast with `python3 <skill-dir>/scripts/contrast_check.py --pairs pairs.txt`: text ≥ 4.5:1, large text and UI glyphs ≥ 3:1. Muted text is the usual failure, so give icon-only tokens their own names.
- Every semantic scale has a redundant encoding: shape, line style or label.

## 3. Writing rules

- Specify against the code, not the docs. Conflicts go to `run-log.md`.
- Every backend capability the UI needs but lacks becomes a `GAP-*` in `gaps.md`, with an interim fallback that ships today. Never silently assume an endpoint exists.
- Use the project's domain vocabulary exactly, one term per concept.
- Put selection state in the URL, so views are deep-linkable and testable.
- Prefer tables, numbered steps and ASCII layout sketches over prose.
- No time-sensitive statements ("currently", "new"). State versions and dates explicitly.
- Mark anything uncertain `UNVERIFIED`, with what would confirm it.

## 4. Default UX principles to consider

Adopt, adapt or reject each one explicitly in `01`:
1. Honest states: distinguish loading, empty, live, reconnecting, ended, historical and error. Show "—" plus a reason for unknown values, never 0.
2. Every visual has a non-visual twin (a graph also has a table or tree; a chart also has data).
3. Calm live updates: animate arrivals only, no reflow under the cursor, a "follow live" toggle, renders batched per animation frame.
4. The user controls costly or long actions, and consequences are named before acting.
5. Lifecycle actions are server-authoritative. Optimistic updates only where reversal is cheap.
6. Detail and provenance are one gesture away: hover previews, click to pin, a deep link per entity.
7. Keyboard-complete: a command palette, visible focus, managed focus.
8. Untrusted content stays inert (sanitised, rendered as text or safe markdown).
9. Progressive disclosure: summary first, raw payloads one click away.
10. A persistent assistant or chat (if the product has one) lives at shell level and survives navigation.

## 5. P4 refinement (after UX research)

1. Read each `inspiration/*/*/INDEX.md` "top patterns" section and its contact sheets.
2. Fill the `01` pattern table (`I-nn` | pattern | source product and file | how we adopt it). Each `I-nn` must change something concrete in `02`–`06`: make that edit and cite the ID there.
3. Fill "Researched but out of scope" (pattern → reason: scope exclusion, no backend support, privacy, cost).
4. Resolve contradictions between spec sections (one section hides a panel another requires). Update both and log the decision.
5. If P3 was skipped: write "No research patterns (P3 skipped)" in `01`, and make sure `run-log.md` records "P3 skipped".
6. Re-run the lint with `--phase 4`.

## 6. Gate

- The `03` and `04` heading formats are present. Every SCR section has Data, States and Acceptance criteria. Every workflow lists its operations.
- Every GAP referenced is in `gaps.md` with a fallback.
- `blueprint_lint.py <root> --phase 2` passes (`--phase 4` after refinement).
