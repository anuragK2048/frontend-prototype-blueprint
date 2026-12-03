# Lessons learned (from a full production run of this method)

Skim once at P0. Return when something fails. Each row is a real failure and the rule that prevents it.

## Orchestration

| Failure seen | Rule |
|---|---|
| A whole fan-out died on a provider usage limit and produced nothing | Check quotas before a fan-out, spread across providers, re-dispatch the same brief elsewhere |
| A report landed in the wrong directory (a path containing a space was split) | Give absolute, quoted output paths; verify each file at its exact path |
| A cancelled agent left half-applied edits the replacement didn't know about | Every replacement brief carries the resume note |
| The user switched providers mid-phase | Keep briefs provider-neutral; cancel only the affected agents and log it |
| A subagent summary claimed behaviour the code didn't have | Spot-check 2–3 load-bearing claims per report before building on them |

## Specification

| Failure seen | Rule |
|---|---|
| Spec claims were wrong: uploads assumed to be processed, a time limit assumed to be enforced, usage assumed to be metered | Resolve `UNVERIFIED` items that change UI copy or behaviour before publishing |
| Auth looked enforced, but an early return before the check made it dead code | Prove security checks are reachable; record current and intended behaviour separately |
| Two sections contradicted each other (a panel hidden on one screen vs "always available") | In P4, search the spec for each shared component across sections |
| A specified muted-text colour failed WCAG AA | Run `scripts/contrast_check.py` on every text token in both themes |

## UX research

| Failure seen | Rule |
|---|---|
| Logged-out marketing pages showed mostly decorative art | Use docs, help-centre and feature pages, or (with permission) a logged-in session; check images before indexing |
| A product required sign-up to show results | Never sign up or use SSO on the user's behalf; screenshot the wall |
| A feature returned "no access" (region/plan) | Record it and move on |
| Full accessibility snapshots burned tokens | DOM-query discovery, screenshots to disk, contact-sheet review |
| Capture agents ended before writing INDEX.md | Create the INDEX skeleton first and fill it as you go |

## Prototype

| Failure seen | Rule |
|---|---|
| One backtick inside an HTML template string broke the entire app | Syntax-check every touched file after every edit, then load the page |
| Every non-live scenario showed the live scenario's numbers; one screen showed another scenario's report | Isolate fixtures per scenario by ID; QA checks isolation |
| A single 5k-line app file made owners queue behind each other | Split files per owner in round 0 |
| Screen source and QA screenshots shared a folder name, so a checker skipped the source | Keep QA output under `prototype/qa/` only |
| Charts and canvas views didn't show live data until a filter changed | Give visualisations an `update(delta)` API from round 0 and drive it from the simulator |
| QA judged a stale build (cached CSS, builders still running) | Cache-busting URL, build stamp, QA only after the builders finish |
| The demo ribbon clipped its own buttons at 1440 px | Size prototype chrome for 1280 px; QA it like any other UI |
| Live re-renders reset scroll and focus and remounted canvases | Patch the DOM in place; key the lists |

## Contracts and handoff

| Failure seen | Rule |
|---|---|
| Hand-written contract JSON had no drift oracle | Seed from an OpenAPI export; recommend parity tests |
| Client policy (cache keys, invalidations) had nowhere to live in OpenAPI | Put it in `x-client` on the operation |
| An existing contract in another branch/worktree was never compared | Search branches, worktrees and docs for prior contracts during track A |
| "Is the prototype achievable by the current backend?" took a separate investigation | Answer it in the README dashboard from `x-status` counts and blocker gaps |
| Readers couldn't tell mock from live | State it in README and PROTOTYPE.md; the `ds` seam is the only boundary |
