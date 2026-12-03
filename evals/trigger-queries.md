# Trigger evaluation set (for tuning the skill description; not used at runtime)

Run each prompt in a fresh session with the skill installed. Record whether the harness activated `frontend-prototype-blueprint`, then compare against the expected column. Re-run after any change to the `description`.

## Should trigger

| # | Prompt |
|---|---|
| 1 | Analyse this repo and design a complete new frontend for it, with a clickable prototype. |
| 2 | We have a FastAPI backend and no UI. Produce a UI/UX spec and mockups the team can build from. |
| 3 | Rebuild our dashboard frontend from scratch; first make a working prototype on mock data. |
| 4 | Write a frontend-driven API contract so the backend team knows which endpoints to add for the new UI. |
| 5 | Research how Notion/Linear-style apps handle this flow and turn it into a UI prototype for our product. |
| 6 | Plan the path from UI prototype to production: gaps in the backend, ADRs and an implementation plan. |
| 7 | Create mock screens for every workflow in FEATURES.md, then list what the API is missing. |
| 8 | Turn this product brief into a full UI blueprint and a runnable mock app (no backend yet). |
| 9 | Our frontend calls endpoints that don't exist yet. Document the contract the UI assumes and the backend gaps. |
| 10 | Do a UX teardown of three competitor products with screenshots and use it to spec our new app. |

## Should NOT trigger

| # | Prompt |
|---|---|
| 1 | Fix the alignment of the submit button on the login page. |
| 2 | Add a dark-mode toggle to the settings screen. |
| 3 | Write unit tests for the payments service. |
| 4 | Implement the GET /users endpoint described in the contract. |
| 5 | Explain how our SSE reconnect logic works. |
| 6 | Convert this Figma frame into a React component. |
| 7 | Review this pull request for security issues. |
| 8 | Generate an OpenAPI spec from our Flask routes (nothing else). |
| 9 | Make the table on the reports page sortable. |
| 10 | Draft a press release for our product launch. |
