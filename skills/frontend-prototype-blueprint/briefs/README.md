# Brief templates: how to fill them

This README explains the brief templates. Every other `.md` file in this folder is the full task text for one subagent.
1. Copy the brief, replace **every** `{{SLOT}}`, and send the result as the subagent's task.
2. Delete any line whose slot does not apply (e.g. `{{EXTRA_INPUTS}}` with no extra inputs, `{{PREVIOUS_REPORT}}` on QA pass 1).
3. Keep a one-line pointer to each brief sent in `run-log.md` (Agents table), so a failed agent can be re-dispatched with the same text.

All paths are **absolute**. Quote any path containing spaces.

## Common slots

| Slot | Fill with | Default |
|---|---|---|
| `{{SKILL_DIR}}` | Absolute path of the skill folder (the one containing SKILL.md) | required |
| `{{ROOT}}` | Absolute path of the blueprint root | `<repo>/docs/blueprint` |
| `{{PROJECT_NAME}}` | Product name from the manifest (`package.json` name, `pyproject.toml` project name) or the README title | never the folder name (worktrees rename folders) |
| `{{EXTRA_INPUTS}}` | Lines like `- <absolute path>: <what it is>` (inventories, QA findings, requests from other owners, INDEX.md files) | delete the line |
| `{{RESUME_NOTE}}` | On re-dispatch: "A previous agent may have left partial edits in your files. Inspect and repair them first." | delete the line |

## Per-brief slots

| Brief | Slot | Fill with | Default |
|---|---|---|---|
| discovery-track | `{{TRACK_LETTER}}`, `{{TRACK_NAME}}`, `{{OUTPUT_FILE}}` | From `references/discovery.md` §1 | e.g. `A`, `API surface`, `api.md` |
| discovery-track | `{{SOURCE_HINTS}}` | Bullet list of directories, files (with line ranges for large files) and doc sections | the track's "typical sources" |
| ux-capture | `{{PRODUCT}}`, `{{START_URL}}` | Product name and app or start URL | |
| ux-capture | `{{ASSIGNMENT}}` | `dry run: perform ONE realistic task end to end: <task in the product's domain>`, or `explore: visit every nav item, tab, menu, dialog, settings page and empty state (another agent does the dry run)`, or `topic: <pattern>` | |
| ux-capture | `{{SCREENS_OF_INTEREST}}` | SCR names from spec/04, or the P0 brief's screen list | |
| ux-capture | `{{ACCOUNT_PERMISSION}}` | The user's exact permission for this product, including whether creating items is allowed | `Public pages only - do not sign in; do not create anything` |
| ux-capture | `{{OUT_DIR}}` | `{{ROOT}}/inspiration/<product>/<dry-run, explore or topic>` | |
| ux-capture | `{{BROWSER_TOOL_HINT}}` | How to load or use this harness's browser tools (`references/harness-adapters.md` §2, §4) | |
| ux-capture | `{{TARGET_COUNT}}`, `{{MAX_RUNS}}`, `{{TEMP_NAME}}` | Screenshot target, quota-consuming run cap, temp item name | `25-50`, `2`, `UX research (temp)` |
| prototype-owner | `{{OWNER_ROLE}}`, `{{OWNED_FILES}}` | From the ownership table in `prototype/AGENTS-BRIEF.md`; files as absolute paths | |
| prototype-owner | `{{SPEC_SECTIONS}}` | Absolute paths with anchors of the spec sections this owner implements | |
| qa-pass | `{{PASS_NUMBER}}`, `{{PROTOTYPE_URL}}` | Pass number; served URL of `index.html` without a query string | `1`, `http://localhost:8765/index.html` |
| qa-pass | `{{PREVIOUS_REPORT}}` | `- <ROOT>/prototype/qa/QA-PASS<N-1>.md - re-check every open item` | delete on pass 1 |
| contract-domain | `{{CONTRACT_KIND}}` | `the <domain> API domain` or `the realtime events contract` | |
| contract-domain | `{{DOMAIN}}`, `{{OWNED_FILES}}` | Domain name; its `contracts/paths/<domain>.yaml` and `contracts/schemas/<domain>.yaml` (events: `contracts/schemas/events.yaml` and the stream path file) as absolute paths | |
| contract-domain | `{{RESEARCH_FILES}}`, `{{SPEC_SECTIONS}}` | Research file name(s) and spec sections for this scope | `api.md` |
| contract-domain | `{{GAP_ID_RANGE}}` | Ten IDs above the highest ID in gaps.md, unique per agent | e.g. max `GAP-B12` gives `GAP-B13`-`GAP-B22` to the first agent |
