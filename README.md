# frontend-prototype-blueprint

An [Agent Skill](https://agentskills.io) that turns an existing codebase or a requirements brief into an **evidence-backed frontend blueprint** and a **runnable mock-data UI prototype**, so that later agents can build the production frontend and the backend changes without re-discovering anything.

It works with any agent that supports the open Agent Skills format: Claude Code, OpenAI Codex, Gemini CLI, GitHub Copilot, Cursor, OpenCode, Antigravity, Goose, Amp and others.

## What you get

Everything is written under `docs/blueprint/` in your repo (configurable):

| Output | Contents |
|---|---|
| `research/` | Discovery notes on the API, data model, realtime events and current UI, with `file:line` evidence |
| `spec/` | UI/UX spec: principles, information architecture, workflows, feature specs per screen, data/realtime, design system, quality |
| `inspiration/` | Optional screenshots and pattern notes from comparable products |
| `prototype/` | A clickable, mock-data prototype behind one data seam (`ds.call` / `ds.subscribe`), with scenario switching and QA reports |
| `contracts/` | Frontend-driven OpenAPI / AsyncAPI, every operation marked `exists`, `partial` or `proposed` |
| `gaps.md`, ADRs, `traceability.md` | Backend/frontend gap register, proposed architecture decisions, requirement → screen → operation → gap mapping |
| `guides/` | Implementation plan, backend guide, frontend architecture and testing strategy |

## Install

| Method | Command | Agents |
|---|---|---|
| **`skills` CLI** (recommended) | `npx skills add anuragK2048/frontend-prototype-blueprint` | Detects installed agents automatically |
| **GitHub CLI** | `gh skill install anuragK2048/frontend-prototype-blueprint frontend-prototype-blueprint --pin v1.1.0` | Agents supported by `gh skill` |
| **Manual** | Copy `skills/frontend-prototype-blueprint/` into your agent's skills folder | Any Agent Skills-compatible agent |

Common manual locations: `.agents/skills/` (Codex, Gemini CLI, Copilot, Cursor, OpenCode, Antigravity, Goose, Amp) and `.claude/skills/` (Claude Code), or the `~/` equivalents for a user-wide install. The folder name must stay `frontend-prototype-blueprint`. See [`references/harness-adapters.md`](skills/frontend-prototype-blueprint/references/harness-adapters.md) for the full table.

### Requirements

- **Required:** file read/write and a shell with Python 3.9+.
- **Optional:** subagent support (runs phases in parallel; otherwise sequential), browser automation that can save screenshots (for UX research and QA), Node.js 22.12+ (syntax checks), `PyYAML` (YAML contract checks) and `Pillow` (screenshot contact sheets).

## Usage

The skill activates from its description, so just ask. For example:

> Our FastAPI backend is solid but the React UI is a mess. Design a new frontend for it and give me a clickable prototype plus the API changes the new UI needs.

> We only have a product brief in `docs/brief.md`. Produce a UI/UX spec, a mock-data prototype and a proposed API contract the backend team can build against.

> Look at how Linear and Height handle issue triage, then blueprint a redesigned triage screen for our app, with screenshots of the patterns you adopt. You may use my logged-in Chrome profile for Linear only.

It picks one of three modes: **A** backend-led (a backend exists), **B** greenfield (only requirements), **C** frontend-led (UI exists, backend partial). Then it runs these phases, each with a lint gate:

| Phase | Step | Gate |
|---|---|---|
| P0 | Setup: run log, tool probe, one batched question | `lint --phase 0` |
| P1 | Discover: parallel tracks over API, domain, realtime and current UI | `lint --phase 1` |
| P2 | Specify: UI/UX spec and seeded gap register | `lint --phase 2` |
| P3 | UX research in a browser (optional) | `INDEX.md` per capture |
| P4 | Refine: fold adopted patterns into the spec | `lint --phase 4` |
| P5 | Prototype: seams first, then parallel screen owners | `lint --phase 5` + browser check |
| P6 | QA loop until no S1 issues remain | `lint --phase 6` |
| P7 | Contracts, gaps, ADRs, traceability | `lint --phase 7` |
| P8 | Handoff guides, README dashboard, final review | `lint --phase 8` |

## What this skill does on your machine

Read a skill before you run it. In short:

- **Writes only inside the blueprint folder**, plus `Proposed` ADRs in your ADR folder. It writes no backend code, no project tests and makes no edits to your existing app.
- **Bundled scripts** (`scripts/*.py`) use only the Python standard library (PyYAML and Pillow are optional), make no network calls, and only read or write the paths you pass them.
- **Browser research (P3)** visits only the products you name. It uses logged-in sessions only with your explicit permission, never signs up or uses SSO for you, never stores cookies or secrets in the repo, and logs every account action in `run-log.md`.
- **Third-party screenshots** are not committed unless you say so.

## Repository layout

```
skills/frontend-prototype-blueprint/   the installable skill
  SKILL.md                             entry point (frontmatter + workflow)
  references/                          phase-specific instructions, loaded on demand
  briefs/                              subagent task templates
  assets/templates/                    files copied into the blueprint folder
  scripts/                             lint, OpenAPI inventory, screenshot index, contrast check
evals/trigger-queries.md               should/should-not trigger prompts for tuning the description
tests/smoke.sh                         script and template smoke tests (run in CI)
```

## Contributing

1. Keep `SKILL.md` under 500 lines and the frontmatter to spec fields (`name`, `description`, `license`, `compatibility`, `metadata`).
2. Run `./tests/smoke.sh` and `uvx --from skills-ref agentskills validate skills/frontend-prototype-blueprint`.
3. When changing the description, check it against `evals/trigger-queries.md`.
4. Bump `metadata.version` and add a `CHANGELOG.md` entry.

## License

[MIT](LICENSE)
