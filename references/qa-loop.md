# P6 QA loop: screenshot, rank, route, re-check

Contents: 1. Sequencing and build stamp · 2. What QA checks · 3. Severity · 4. Report format · 5. Routing fixes · 6. Exit criteria

## 1. Sequencing and build stamp

- Start a QA pass **only after every builder in the round has reported done**. A pass that loads a half-installed build produces stale findings.
- Record the build stamp, which works on any OS:

  ```bash
  python3 -c "import os,sys;print(int(max(os.path.getmtime(os.path.join(d,f)) for d,_,fs in os.walk(sys.argv[1]) if 'qa' not in os.path.relpath(d,sys.argv[1]).split(os.sep) for f in fs)))" <root>/prototype
  ```

  Also compare it with the ribbon's `BUILD` constant if the prototype shows one.
- Load `index.html?v=<stamp>` so the browser can't serve a stale build.
- Pass N+1 re-checks every open item from pass N and labels each one **Fixed / Partial / Open / New**.

## 2. What QA checks

For every ribbon scenario × screen × relevant state, in light and dark, at 1440 and 1280 px (plus 1024 and 390 px for reading views in the final pass):
- **Screenshot** to `prototype/qa/screens/pass<N>/NN-<screen>-<scenario>-<theme>.png`.
- **Console:** no errors or unhandled rejections. The hook must be installed before page scripts run (`references/harness-adapters.md` §4).
- **Visible text:** no `undefined`, `NaN`, `[object Object]` or raw template text.
- **Overflow:** none horizontally (`scrollWidth > clientWidth` on the document and on the main panes).
- **Scenario isolation:** values on one scenario's screens never come from another scenario.
- **Acceptance criteria:** each one in `spec/04` for that screen, marked pass or fail with evidence.
- **Keyboard:** Tab reaches the interactive elements, focus is visible, Esc closes the top overlay, shortcuts work.
- **Contrast:** spot-check muted text and badges, and report computed ratios below 4.5:1.
- **Data seam:** grep for a direct `fetch` or fixture import in screens. Every `ds.call` ID has a spec or contract entry.
- **`current-backend` mode:** the gap fallbacks match the spec.

## 3. Severity

| Severity | Meaning | Examples |
|---|---|---|
| **S1** | Broken or misleading | A screen fails to render, a JS error, wrong data (scenario bleed), a primary flow impossible, data from outside the `ds` seam |
| **S2** | Spec gap | A missing state, component, tab, control or acceptance criterion; a missing keyboard path; text contrast below AA |
| **S3** | Polish | Spacing/alignment, minor overflow in an edge viewport, wording, animation glitches |

## 4. Report format (`prototype/qa/QA-PASS<N>.md`, from `assets/templates/qa-pass.md`)

- **Header:** build stamp, URL, viewports, themes and densities, the screenshot folder, console error count, overflow result.
- **Headline:** counts per severity, plus Fixed / Partial / Open / New versus the previous pass.
- **Per screen**, a table:

  ```
  | ID | Sev | Element (selector/data-cmp) | Expected (spec ref) | Actual | Screenshot | Owner | Status |
  ```

  - IDs look like `SCR04-2`.
  - Owner comes from the ownership table in `prototype/AGENTS-BRIEF.md`.
- **Not covered:** anything not tested, with the reason.

## 5. Routing fixes

- Group issues by owner and send one fix brief per owner (`briefs/prototype-owner.md`), with the exact issue IDs, the expected behaviour and the screenshot paths.
- Cross-owner issues (event hand-offs, shared classes) go to both owners, with the contract between them written out.
- Run the next QA pass when the owners report done.

## 6. Exit criteria

- S1 = 0.
- Every S2 is fixed, or deferred with a reason in `run-log.md` (plus a `GAP-F*` if it is a real limitation). S3 is optional.
- Stop after 4 passes and defer the rest explicitly.
- `blueprint_lint.py <root> --phase 6` passes.
