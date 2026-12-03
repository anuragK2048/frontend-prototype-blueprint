# Run log

## Config

| Key | Value |
|---|---|
| Mode | {{A backend-led / B greenfield / C frontend-led}} |
| Blueprint root | {{docs/blueprint}} |
| ADR folder | {{adr/ or docs/adr/ or <root>/adr/}} |
| Target production stack | {{e.g. React + TypeScript (inferred from ...)}} |
| Prototype stack | {{static ES modules / Vite + React ...}} (stack ADR is written in P5; cite its number only once the file exists) |
| Reference products / account permission | {{list; public-only or logged-in with permission; or "none named: P3 skipped"}} |
| Commit third-party screenshots | {{no (gitignored) / yes}} |

## Environment

| Capability | Available | Tool / notes |
|---|---|---|
| Subagents | {{yes/no}} | {{tool name, models/tiers, quota headroom or UNVERIFIED}} |
| Browser + screenshots | {{yes/no}} | {{tool; logged-in profile?}} |
| Python 3 / PyYAML / Pillow | {{versions}} | |
| Node.js | {{version}} | {{ESM syntax check: node --input-type=module --check < file}} |
| Project toolchain | {{package manager, test runner}} | {{exact commands}} |
| Existing mock / sandbox mode | {{e.g. an env flag that fakes LLM/external calls}} | {{how to start it}} |

## Product brief (15 lines; the only context given to UX capture agents)

{{what the product does, for whom, core objects, core flows, the screens we are designing, scope exclusions}}

## Checklist

- [ ] P0 Setup
- [ ] P1 Discover
- [ ] P2 Specify
- [ ] P3 UX research
- [ ] P4 Refine
- [ ] P5 Prototype
- [ ] P6 QA loop
- [ ] P7 Contracts
- [ ] P8 Handoff

## Agents

| # | Phase | Role / brief | Provider · model · tier | Owns | Result | Verified how |
|---|---|---|---|---|---|---|

## Decisions

| When | Decision | Why | ADR |
|---|---|---|---|

## Conflicts (doc vs code)

| Doc claim (doc:line) | Code reality (file:line) | Resolution |
|---|---|---|

## Deviations and deferrals

| Item | Reason | Follow-up |
|---|---|---|
