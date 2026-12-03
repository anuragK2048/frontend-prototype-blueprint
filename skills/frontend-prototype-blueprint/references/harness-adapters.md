# Harness adapters: install, subagents, browser, quotas

Contents: 1. Install / discovery paths · 2. Capability mapping · 3. Subagents without a native tool · 4. Browser and screenshots · 5. Quotas

The skill uses only portable Agent Skills frontmatter (`name`, `description`, `license`, `compatibility`, `metadata`), so SKILL.md-compatible harnesses are expected to load it. Verify on first use that it appears in the harness's skill list. Activation is by description. Do not rely on slash commands.

## 1. Install / discovery paths

The easiest install is `npx skills add anuragK2048/frontend-prototype-blueprint`, which detects your agents and links the skill into the right folders. For a manual install, keep one canonical copy (for example `.agents/skills/frontend-prototype-blueprint/`) and link other locations to it.

| Harness | Project path | User path | Notes |
|---|---|---|---|
| Claude Code | `.claude/skills/<name>/` | `~/.claude/skills/<name>/` | Does not read `.agents/skills`. Symlinks are followed. |
| OpenAI Codex CLI | `.agents/skills/` (cwd, parents, repo root) | `~/.agents/skills/` | |
| Gemini CLI | `.gemini/skills/` or `.agents/skills/` | `~/.gemini/skills/` or `~/.agents/skills/` | Asks the user for consent on activation |
| Google Antigravity | `.agents/skills/` | version-dependent | |
| Cursor | `.cursor/skills/`, also `.agents/skills/`, `.claude/skills/` | `~/.cursor/skills/` | |
| GitHub Copilot (VS Code / CLI) | `.github/skills/`, `.claude/skills/`, `.agents/skills/` | `~/.copilot/skills/`, `~/.agents/skills/` | |
| OpenCode | `.opencode/skills/`, also `.claude/skills/`, `.agents/skills/` | `~/.config/opencode/skills/` | The skill ID comes from the folder path |
| Goose, Amp | `.agents/skills/` | `~/.agents/skills/` | |
| Kiro / Cline / Windsurf | `.kiro/skills/` / `.cline/skills/` / `.windsurf/skills/` | `~/.kiro/skills/` / `~/.cline/skills/` / `~/.codeium/windsurf/skills/` | The folder name must equal `name` |

Paths change between releases, so check your harness's docs if the skill does not load.

```bash
# project install (from repo root); canonical copy in .agents/skills/
mkdir -p .claude/skills && ln -s ../../.agents/skills/frontend-prototype-blueprint .claude/skills/frontend-prototype-blueprint
# user-wide install for every project
mkdir -p ~/.agents/skills ~/.claude/skills
cp -R .agents/skills/frontend-prototype-blueprint ~/.agents/skills/
ln -s ~/.agents/skills/frontend-prototype-blueprint ~/.claude/skills/frontend-prototype-blueprint
```

Where symlinks are not allowed (some Windows setups), copy the folder instead and re-copy it after every update.

## 2. Capability mapping

| Skill verb | Look for | Known examples |
|---|---|---|
| **spawn subagent** (same turn, parallel) | A task, agent or delegate tool that takes a prompt and optionally a model | Claude Code `Agent`/`Task` tool; orchestrators with a `delegate_task`-style tool; Antigravity Agent Manager; Cursor parallel agents |
| **wait for subagent** | Completion notifications or a result handle | Prefer notifications. Never busy-poll. |
| **pick model / tier** | A model parameter on the spawn tool | Map deep / standard / fast to what is offered |
| **browse + screenshot** | Browser automation that saves a PNG to disk | Built-in preview/browser tools, browser extensions, Playwright MCP, a Playwright script |
| **run shell** | A command tool | Needed for scripts, syntax checks and static servers |
| **ask user** | A question or approval tool | One batched ask in P0 |

If a verb has no mapping, use §3 or §4, or `references/orchestration.md` §9 (sequential).

## 3. Subagents without a native tool

Headless CLIs can act as workers. Each one is a background process writing only its own output files. Keep their logs inside the blueprint root:

```bash
# ROOT = blueprint root; BRIEFS = a scratch folder outside the repo holding the filled briefs
mkdir -p "$ROOT/run-logs"
claude -p "$(cat "$BRIEFS/api.md")"      > "$ROOT/run-logs/api.out" 2>&1 &
codex exec "$(cat "$BRIEFS/domain.md")"  > "$ROOT/run-logs/domain.out" 2>&1 &
gemini -p "$(cat "$BRIEFS/realtime.md")" > "$ROOT/run-logs/realtime.out" 2>&1 &
wait
```

- Use whichever headless agent CLIs you have; the three above are examples. Keep filled briefs in a temp or scratch folder outside the repo.
- Check each CLI's `--help` for the flags that allow non-interactive file edits.
- Use a separate git worktree when ownership cannot be guaranteed.
- Never put secrets in a prompt.

## 4. Browser and screenshots

Preference order:
1. The harness's own browser tools, using a profile the user has already logged into (only with permission).
2. Playwright MCP.
3. A Playwright script or the CLI.

Rules for all of them:
- Open **your own tab** and pass its ID on every call. Never act in tabs the user is using.
- Resize to about 1440×900 before capturing.
- Save screenshots to disk and copy them to the OUT folder as `NN-area-state.png`.
- Discover links, buttons and image URLs with a DOM query (`evaluate`). Use accessibility snapshots only when you need element refs to click.
- Marketing-site product images are often plain `<img>` files. List their `src` URLs and download them (`curl -sL -o file.png URL`), skipping decorative art.
- **Capturing console errors from page load** needs a hook installed before the page's scripts run. Use one of:
  - the tool's init-script feature (Playwright `addInitScript`)
  - the tool's console-log capture
  - navigate, install `window.onerror` / `unhandledrejection` hooks with `evaluate`, then reload and re-check

Playwright CLI fallback (public pages; the user signs in themselves for private ones):

```bash
npx playwright screenshot --viewport-size=1440,900 --full-page https://example.com shot.png
# session file goes to a temp dir OUTSIDE the repo; delete it afterwards
AUTH="$(mktemp -d)/blueprint-auth.json"
npx playwright open --save-storage="$AUTH" https://app.example.com
npx playwright screenshot --load-storage="$AUTH" --viewport-size=1440,900 https://app.example.com/x shot.png
rm "$AUTH"
```

Check `npx playwright screenshot --help` for the flags your version supports.

## 5. Quotas

- Before fanning out, check remaining quota with any quota tool or skill the user has (e.g. a provider usage command). If none exists, record `UNVERIFIED` in the run-log and start with a small batch.
- Budget for: one agent per discovery track, one or two per reference product, three to five builders, and three to four QA passes.
- On a quota error, re-dispatch the same brief elsewhere (`references/orchestration.md` §7) rather than waiting.
