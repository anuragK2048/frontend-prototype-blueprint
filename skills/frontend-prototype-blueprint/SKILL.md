---
name: frontend-prototype-blueprint
description: Turns an existing codebase or a requirements brief into an evidence-backed frontend blueprint plus a runnable mock-data UI prototype. Analyses the backend API, data model, realtime events and current UI; optionally researches comparable products in a browser with screenshots; writes a UI/UX spec; builds the prototype through parallel builder and QA rounds; and writes a frontend-driven API contract (OpenAPI/AsyncAPI marked exists/partial/proposed), a gap register, ADRs, a traceability matrix and backend/frontend implementation guides so later agents can build production end to end. Uses parallel subagents when the harness has them and sequential work otherwise. Use when asked to design, redesign or rebuild a product's frontend or UI/UX, create mockups or a clickable prototype from a backend, write a frontend spec or a UI-driven API contract, or plan the path from prototype to production. Not for single-screen tweaks or small UI fixes.
license: MIT
compatibility: Needs file read/write and a shell with Python 3.9+. Optional but recommended - subagent support, browser automation that saves screenshots, Node.js 22.12+ for syntax checks, PyYAML (required for YAML contract checks) and Pillow (contact sheets).
metadata:
  version: "1.1.0"
  author: "anuragK2048"
  repository: "https://github.com/anuragK2048/frontend-prototype-blueprint"
  outputs: "docs/blueprint (spec, inspiration, prototype, contracts, gaps, ADRs, traceability, guides)"
---

# Frontend Prototype Blueprint

This skill produces a **blueprint**: documents plus a runnable mock-data prototype from which agents later build the production backend changes and the production frontend without re-discovering anything. It writes **no backend code and no project tests**. Guides about code and tests are suggestions for the implementing agents.

**Paths:**
- `<skill-dir>` is the folder containing this SKILL.md. `<root>` is the blueprint root (default `<repo>/docs/blueprint`).
- Paths starting with `references/`, `briefs/`, `assets/` or `scripts/` are relative to `<skill-dir>`. Every other relative path is relative to `<root>`.

**Terms:**
- **Phase** P0–P8 is a workflow step.
- **Gap priority** is `blocker` / `major` / `minor`.
- **QA severity** is `S1` (broken or misleading) / `S2` (spec gap) / `S3` (polish).
- **Build round** R0–R2 is a prototype build iteration. **QA pass** N is one QA review.

**When not to use:**
- Single-screen tweaks, small UI fixes, copy changes or styling bugs: edit the code directly.
- Production frontend implementation: this skill stops at the blueprint and mock prototype.
- Backend-only work with no UI impact, or pure design-system/token work without product screens.

## 1. Pick the mode first

| Situation | Mode | Consequence |
|---|---|---|
| A backend exists and the UI is missing, weak or being rebuilt | **A: backend-led** | Discovery maps the real API. The contract starts as `exists` and adds `partial`/`proposed` operations for UI needs. If a current UI exists, track D also inventories the calls it makes. |
| Only requirements, mockups or a product brief exist | **B: greenfield** | Discovery covers requirements only. Every contract operation is `proposed`. The gap register *is* the backend backlog. |
| A frontend exists and the backend is itself partial or missing | **C: frontend-led** | Run all tracks. Track D's call inventory defines what the contract must cover. |

Tie-breaker: if the backend is broadly complete, use A even when a frontend exists. Use C only when the backend is also partial.

Record the mode first. The phase gates fail until the Mode row in `run-log.md` is filled.

## 2. Non-negotiable rules

1. **Evidence over documentation.**
   - Cite `file:line` for every claim about current behaviour.
   - Code and tests win over docs. Log each disagreement as a conflict.
   - Mark unchecked claims `UNVERIFIED`, and resolve the ones that change UI or contract before publishing.
   - Confirm that security checks are actually *reachable* (watch for early returns and bypasses), not just present.
2. **Write only inside `<root>`**, plus `Proposed` ADRs in the repo's ADR folder and optional `.gitignore` entries for third-party screenshots. No backend code, no project tests, no edits to the existing app. Never write session cookies or secrets anywhere in the repo.
3. **The prototype is mock-only.**
   - Screens use one data seam: `ds.call('<operationId>')` and `ds.subscribe('<event or stream id>')`, with literal contract IDs.
   - Fixtures and simulated events use the exact contract shapes.
   - The seam's optional `http` mode is reserved for later production-wiring checks and is never used during this skill.
4. **Parallel agents own disjoint files.**
   - Each brief names the editable files. Shared rules live in one shared brief.
   - Changes needed elsewhere come back as "requests for other owners".
5. **Verify every subagent result** before using it: files exist and are non-empty, syntax checks and the lint pass, and 2–3 load-bearing claims hold up in a spot-check. See `references/orchestration.md` §6.
6. **Token discipline.**
   - Pass paths, not contents. Subagents write files and return at most 20 lines.
   - Read indexes, summaries and contact sheets before raw files or images.
   - Read source files over 1,000 lines by section, never whole.
   - Load each `references/` file only in its phase.
7. **Accounts belong to the user.** Use logged-in browsing only with explicit permission, under the rules in `references/ux-research.md` §2, and log every account action.
8. **Stable IDs and relative links** ([§6](#6-ids-and-links)). The lint checks references, formats and cross-file consistency.
9. **Record decisions.** Small ones go in `run-log.md`. Significant ones (prototype stack, contract format, realtime transport, auth/session model) become `Proposed` ADRs. Cite an ADR number only after its file exists.
10. **Resumable work.** Keep the run-log checklist current. A restarted agent first repairs partial edits left by a cancelled one.

## 3. Outputs

```
<root>/                        default docs/blueprint/
  README.md                    dashboard: mock vs real, achievability, how to run, phase status, top blockers
  run-log.md                   mode, environment, checklist, agents, decisions, conflicts, deviations
  research/                    P1 discovery notes with file:line evidence (+ operationId rename map)
  spec/                        P2 UI/UX spec: README + 01..07 (fixed file names)
  inspiration/<product>/<capture>/   P3 screenshots + INDEX.md; capture = dry-run | explore | <topic>
  prototype/                   P5 mock-data prototype + PROTOTYPE.md, AGENTS-BRIEF.md
  prototype/qa/                P6 QA-PASS<N>.md reports, screens/pass<N>/ screenshots
  contracts/                   P7 OpenAPI (REST/SSE), AsyncAPI (WebSocket/broker) or native format
  gaps.md                      gap register GAP-Bnn / GAP-Fnn (+ gaps/<domain>.md staging during P7)
  traceability.md              REQ -> SCR -> CMP -> operations/events -> GAP -> ADR -> suggested tests
  guides/                      P8 implementation-plan, backend-implementation, frontend-architecture
                               (suggested), testing-strategy (suggested)
  review.md                    P8 final review report
  run-logs/                    only if CLI workers are used (harness-adapters §3)
<repo ADR dir>/NNNN-*.md       Proposed ADRs (or <root>/adr/ if the repo has none)
```

## 4. Workflow

Copy this checklist into `run-log.md` and keep it ticked. P1 and P3 can run concurrently; P7 domains run in parallel.

```
- [ ] P0 Setup          run-log + templates, probe tools, batch-ask blockers        gate: lint --phase 0
- [ ] P1 Discover       parallel tracks -> research/*.md                           gate: lint --phase 1
- [ ] P2 Specify        spec/README + 01..07, seeded gaps.md                       gate: lint --phase 2
- [ ] P3 UX research    parallel captures -> inspiration/ (or log "P3 skipped")     gate: INDEX.md per capture
- [ ] P4 Refine         fold patterns into spec, resolve conflicts                 gate: lint --phase 4
- [ ] P5 Prototype      round 0 seams, round 1 parallel owners, round 2 requests    gate: lint --phase 5 + browser check
- [ ] P6 QA loop        QA pass -> fix round -> QA pass ... until exit              gate: lint --phase 6
- [ ] P7 Contracts      contracts/, gaps.md, ADRs, traceability.md                 gate: lint --phase 7 = 0 errors
- [ ] P8 Handoff        guides/*, README dashboard, final review                   gate: lint --phase 8 = 0 errors
```

**P0 Setup** (orchestrator, inline)
1. Create `<root>`. Copy `README.md`, `run-log.md`, `gaps.md` and `traceability.md` from `assets/templates/`. Fill the run-log **Mode** and **Config** rows.
2. Probe the environment and record it under "Environment":
   - the subagent tool, models and quota headroom (record `UNVERIFIED` if no quota tool exists)
   - browser automation, and whether it can save PNGs
   - Python, PyYAML, Node version
   - the project's own toolchain (package manager, test runner)
   - any mock or sandbox mode the project already ships

   If a capability is missing, use the fallback in `references/harness-adapters.md`.
3. Read the entry points: README, the repo's agent instruction file (AGENTS.md, CLAUDE.md or equivalent), product spec and architecture docs (grep, don't read whole), and manifests. Write the 15-line **product brief** in `run-log.md`. Browsing agents get only this brief.
4. Ask the user **one batched question**, blockers only, each with a default:

   | Blocker | Default |
   |---|---|
   | Reference products, and permission to use logged-in accounts | none named: skip P3 and log "P3 skipped"; if products are named: public pages only |
   | Target production frontend stack | a framework named in a manifest; vanilla JS counts as none; otherwise React + TypeScript, logged as a default, not a decision |
   | May third-party screenshots be committed | no |
   | Agent budget and tiers | `references/orchestration.md` §5 |

   With no answer (an autonomous pipeline), proceed with the defaults and log them.
5. Run the lint for phase 0.

**P1 Discover:** read `references/discovery.md`. Fan out the applicable tracks with `briefs/discovery-track.md`.
- If the backend can export OpenAPI, export it to a scratch dir with the project's own environment, run `python3 <skill-dir>/scripts/openapi_to_inventory.py <export.json> --out <root>/research/api-inventory.md`, and give the API track that file.
- Then verify the claims that matter.

**P2 Specify:** read `references/spec-authoring.md`. Copy `assets/templates/spec/*` into `<root>/spec/` and fill every file. Seed `gaps.md` from the research gap candidates, each with an interim UI fallback.

**P3 UX research:** read `references/ux-research.md`.
- Fan out one or two capture agents per product with `briefs/ux-capture.md`, plus pattern-specific targets if the spec needs them.
- Each capture folder ends with `python3 <skill-dir>/scripts/screenshot_index.py <folder> --product "<Product>" --contact-sheet`.

**P4 Refine:** read the INDEX "top patterns" and the contact sheets, not every screenshot.
- Add the adopted patterns (`I-nn`, with source) and the rejected ones (with reasons) to `spec/01`. Edit the affected screens.
- Resolve cross-document conflicts and log the decisions.
- If P3 was skipped, write "No research patterns (P3 skipped)" in `spec/01`.

**P5 Prototype:** read `references/prototype.md`. Decide the stack and write its ADR. Build round 0 (shell, tokens, router, `ds` seam, fixtures, simulator, ribbon) yourself or with one agent, then fan out the owners with `briefs/prototype-owner.md`.

**P6 QA loop:** read `references/qa-loop.md`. Run a QA agent with `briefs/qa-pass.md` only after every builder reports done. Route findings to their file owners and repeat. Exit when S1 = 0 and every S2 is fixed or deferred with a reason.

**P7 Contracts:** read `references/contracts-and-gaps.md`. Fan out one agent per API domain and one for events with `briefs/contract-domain.md`. Then merge the staged gaps, write the ADRs and `traceability.md`.

**P8 Handoff:** read `references/handoff.md`. Write the four guides from `assets/templates/guides/`, update the README dashboard, and run a final reviewer with `briefs/reviewer.md`.

## 5. Delegating to subagents

`references/orchestration.md` covers the brief skeleton, ownership, model tiers, concurrency and recovery. The short version:
- Launch independent agents in the **same turn**.
- Build each brief from its template in `briefs/`, filling every slot per `briefs/README.md` with absolute paths.
- Never let two agents edit one file.
- Start QA only after the builders report done.
- In the orchestration table, "orchestrator" means you, or one agent you delegate the step to as a whole.
- With no subagent tool, run the same briefs yourself one after another. The outputs are identical, only slower.

## 6. IDs and links

| ID | Example | Defined in | Referenced from |
|---|---|---|---|
| Requirement | `FR-001` (keep the project's IDs) or `REQ-001` | product spec / `spec/03`, `spec/04` | traceability |
| Workflow | `WF-03` | `spec/03-workflows.md` headings | spec, traceability |
| Screen | `SCR-04` | `## N. SCR-04 Name` in `spec/04-feature-specs.md` | prototype `data-screen="SCR-04"`, traceability, `x-ui` |
| Component | `CMP-project-header` (lower-kebab) | traceability rows | prototype `data-cmp="CMP-project-header"`, `x-ui` |
| Operation | `projects.get` (`<domain>.<verb_object>`) | contract `operationId` / AsyncAPI operation key | `ds.call(...)`, contract-meta, traceability, guides |
| Event | `PROJECT_UPDATED` | contract `x-event` / AsyncAPI message key | `ds.subscribe(...)`, traceability |
| Gap | `GAP-B04` backend, `GAP-F02` frontend/infra | first column of a `gaps.md` table | anywhere, `x-gaps` |
| ADR | `ADR-0007` | `<adr dir>/0007-title.md` | anywhere |
| Pattern | `I-12` | `spec/01` pattern table | spec |
| Task | `BE-03`, `FE-11`, `INF-02` | `guides/implementation-plan.md` | guides |
| Suggested test | `T-SCR04-03` | `guides/testing-strategy.md` | traceability |
| QA issue | `SCR04-2` | `prototype/qa/QA-PASS<N>.md` | fix briefs |

Links inside the blueprint are relative markdown links. Prototype source links back to the blueprint through the greppable `data-screen` / `data-cmp` attributes.

## 7. Validation loop

After every phase, run:

```bash
python3 <skill-dir>/scripts/blueprint_lint.py <root> --phase <N>
```

Fix every error and rerun. Only then tick the phase. The checks grow with the phase:
- required files exist and are non-empty
- SCR/WF headings exist, and the P4 pattern table (or "P3 skipped") is present
- QA reports exist
- `x-status`/`x-gaps`/`x-source` are complete
- prototype `ds.call`/`ds.subscribe` IDs and `contract-meta.js` keys exist in the contract
- traceability IDs exist; GAP/ADR references resolve
- links resolve; operationId format is right
- from phase 8, no unfilled `{{placeholders}}` or `TODO(blueprint)` remain

Exit codes: 0 ok, 1 lint errors, 2 bad arguments, 3 internal error. Use `--strict` when warnings must be zero too, and `--adr-dir`, `--prototype` or `--contracts` for non-default layouts.

## 8. Definition of done

- `blueprint_lint.py <root> --phase 8` reports 0 errors. Every remaining warning is explained in `run-log.md`.
- The prototype starts with the one command in `PROTOTYPE.md`. Every SCR renders with zero console errors in light and dark at desktop width. The ribbon reaches every scenario and state, and `current-backend` mode shows the gap fallbacks.
- Every UI data need maps to a contract operation or event with an `x-status`. Every `partial`/`proposed` one links to a GAP with acceptance criteria and an interim fallback.
- `guides/implementation-plan.md` breaks the work into dependency-ordered BE/FE/INF tasks. Each task lists its owned files, spec sections, contract operations and acceptance criteria, so an implementer can start without further discovery.
- `README.md` states plainly what is mock, what is real, whether the current backend can serve the prototype (operation counts by status, open blockers), and what is still open.

## 9. Supporting files

| File | Read when |
|---|---|
| `references/orchestration.md` | Before the first fan-out |
| `references/harness-adapters.md` | P0 (tool mapping, install), or when a tool is missing |
| `references/discovery.md` | P1 |
| `references/spec-authoring.md` | P2 and P4 |
| `references/ux-research.md` | P3 |
| `references/prototype.md` | P5 |
| `references/qa-loop.md` | P6 |
| `references/contracts-and-gaps.md` | P7 |
| `references/handoff.md` | P8 |
| `references/lessons-learned.md` | Skim at P0; re-read when something fails |
| `briefs/README.md` | Before filling any brief (slot meanings, defaults) |
| `briefs/*.md` | Subagent task templates: `discovery-track`, `ux-capture`, `prototype-owner`, `qa-pass`, `contract-domain`, `reviewer` |
| `assets/templates/**` | Files copied into `<root>`. **Strict structure** (the lint parses it): `gaps.md`, `traceability.md`, the contract `x-*` fields, `spec/03` and `spec/04` heading formats. Everything else is flexible. |
| `scripts/blueprint_lint.py` | After every phase |
| `scripts/openapi_to_inventory.py` | P1/P7, when the backend can export OpenAPI |
| `scripts/screenshot_index.py` | P3 (INDEX.md skeletons, contact sheets) |
| `scripts/contrast_check.py` | P2/P5, WCAG contrast of colour tokens |
