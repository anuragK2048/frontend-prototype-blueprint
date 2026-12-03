# 03: End-to-end workflows

Each workflow names the exact operations it calls (contract IDs `<domain>.<verb_object>`; provisional until P7), what the UI shows while pending, on success and on each error, and the gaps that block it. Heading format (the lint checks it): `## WF-nn <Name>`.

## WF-nn {{Name; replace nn with 01, 02, …}}

- **Trigger:** {{…}}
- **Steps:**
  1. {{user action}} → `{{domain.verb_object}}` → pending: {{…}} · success: {{…}} · errors: {{400/409/422 handling}}
- **State transitions:** {{entity and UI}}
- **Edge cases:** {{double submit, concurrent change, offline, permission, empty data, timeouts}}
- **Gaps:** {{GAP-IDs with interim fallback, or "none"}}
