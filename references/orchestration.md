# Orchestration: running the blueprint with parallel subagents

Contents: 1. Roles · 2. Fan-out map · 3. Brief skeleton · 4. File ownership · 5. Model tiers and budget · 6. Verifying results · 7. Recovery · 8. Token rules · 9. Sequential fallback

## 1. Roles

- **Orchestrator** (you):
  - owns `run-log.md`, `README.md`, the phase gates and every decision
  - reads subagent summaries and indexes, not their raw inputs
  - writes cross-cutting documents itself (spec synthesis, merged gaps), or hands one whole document to a single agent
- **Workers:** subagents with one narrow job, an owned file set and a fixed final-message format.
- **QA / reviewer:** read-only agents that write reports only. They never fix anything.

## 2. Fan-out map

| Phase | Agents (start them in the same turn) | Suggested tier | Owns / writes |
|---|---|---|---|
| P1 | 3–5 discovery tracks: API, domain, realtime, existing frontend, requirements | standard (deep for large codebases) | `research/<track>.md` each |
| P3 | 1–2 per reference product (dry run, explore) + 0–3 pattern-specific | fast or standard | `inspiration/<product>/<capture>/` each |
| P5 round 0 | orchestrator or 1 agent | standard or deep | shell, tokens, router, `data/` seam, ribbon, AGENTS-BRIEF.md |
| P5 round 1 | 3–5 owners: screen groups, visual system, complex visualisation, mock data + simulator | standard; deep for complex visualisation | disjoint file sets (§4) |
| P6 | 1 QA per pass after builders finish, then fix rounds per owner | fast for QA, standard for fixes | `prototype/qa/` |
| P7 | 1 per API domain + 1 events; then the orchestrator merges gaps, writes ADRs and traceability (or delegates each as a whole to one agent) | standard (deep for events/auth) | `contracts/paths/<domain>.yaml`, `contracts/schemas/<domain>.yaml`, `gaps/<domain>.md` |
| P8 | the orchestrator or 1–2 guide writers (each owning whole guides), then 1 reviewer | deep for the implementation plan | `guides/*`, `review.md` |

Concurrency:
- Keep each batch to 4–6 agents unless the harness and quota clearly allow more. Browser agents also consume the user's product quotas and the browser's memory.
- P1 and P3 are independent: start P3 as soon as the P0 product brief exists.

## 3. Brief skeleton

Every brief in `briefs/` uses these sections in this order. Sections in brackets appear only where relevant.

```
ROLE          one line: what you are and the single outcome
READ FIRST    absolute paths (skill reference sections, run-log product brief, prior outputs), never pasted content
[CONTEXT]     brief-specific inputs: SOURCES (discovery), ACCOUNT PERMISSION (capture), EXTRA INPUTS
OWNS          exact files/dirs you may create or edit; "edit nothing else"
TASK          numbered steps with concrete acceptance checks
RULES         evidence, safety and account rules that apply
VERIFY        checks to run before finishing (syntax, lint, page loads, files exist)
OUTPUT        absolute paths of the files you must leave behind
REPORT        final message <= 20 lines: paths produced, verification results, open issues,
              "Requests for other owners" (owner, file, exact change)
```

Record a one-line pointer to each brief sent in the run-log Agents table, so the same text can be re-sent on retry.

## 4. File ownership

- Split files **before** fanning out, so that ownership is physical:
  - CSS: `tokens.css` (visual system), `base.css`, `<group>.css`, `viz.css`
  - JS/TS: one module per screen group, plus `data/`, `viz/` and `shell/`
  - One huge shared app file is the most common source of conflicts and slow agents.
- The round-0 author creates empty owned files and links them from `index.html`. That way no owner needs to touch the shell.
- **Contracts between owners** (function signatures, CSS classes, cross-panel events) live in `prototype/AGENTS-BRIEF.md`. Owners keep public functions backward compatible.
- Cross-owner needs come back under "Requests for other owners". The orchestrator batches them into the next round.
- Shared registers (`gaps.md`) are never edited by parallel agents. Use per-agent staging files (`gaps/<domain>.md`) and merge afterwards.
- Never start a replacement agent on a cancelled agent's files without the resume note (`briefs/README.md`).

## 5. Model tiers and budget

| Tier | Use for | Pick from what the harness offers |
|---|---|---|
| deep | spec synthesis, contract design, implementation plan, hardest visualisation | the strongest model, high reasoning |
| standard | discovery tracks, screen building, contract domains, fixes | a mid-size coding model |
| fast | QA screenshot passes, capture and browsing, index filling, simple fixes | a small or fast model |

- Check provider quotas **before** a fan-out (the `references/harness-adapters.md` §5 procedure). Spread agents across providers or accounts when one is near its limit.
- Prefer the user's stated model choices. Log the tier and model of every agent in the run-log.

## 6. Verifying results

For every finished agent:
1. The output files exist and are non-empty. A path containing spaces is a common failure: check the exact path, then search nearby.
2. Run the phase's mechanical checks: `blueprint_lint.py --phase N`, a syntax check on touched JS/TS, the page loads, the console is clean.
3. Spot-check 2–3 claims that later work depends on with a targeted grep or read. Correct the research note if a claim is wrong.
4. Record the result (done / failed / partial, with the evidence) in the run-log.

## 7. Recovery

| Failure | Action |
|---|---|
| Quota exhausted mid-run | Re-dispatch the same brief to another provider or model, with the resume note |
| Wrong output path | Move the file, then re-check the paths in every later brief |
| Two agents changed one file | Stop one. Diff the file, keep a coherent version, reassign ownership. |
| An agent says "done" but the checks fail | Send a fix round with the exact failing output, not a vague "fix it" |
| QA judged an old build | Re-run QA with a cache-busting URL and the build stamp (`references/qa-loop.md` §1) |
| User redirects mid-phase | Cancel the affected agents, log the change, re-plan only that phase |

## 8. Token rules

- Pass paths, not contents. Agents read only the sections named in READ FIRST.
- Agents write long output to files and return a short summary.
- For images, use INDEX.md plus contact sheets. Open single screenshots only when a decision depends on one.
- For browser discovery, use DOM queries (an `evaluate` call listing links, buttons and images), not full accessibility snapshots.
- Grep large files for the needed section. Read files over 1,000 lines by line range.
- Use `scripts/openapi_to_inventory.py` instead of reading a large OpenAPI file.
- Keep `run-log.md` terse: tables and one-line entries.

## 9. Sequential fallback

With no subagent tool, or when the user forbids subagents:
- Execute each brief yourself in the order of §2, with the same OWNS and OUTPUT rules.
- Write working notes to each output file before moving on.
- Drop optional work in this order: pattern-specific capture, then the second capture per product, then QA passes beyond 2.
- Never drop verification, contracts or the implementation plan.

Headless CLI agents can also run as background workers (`references/harness-adapters.md` §3).
