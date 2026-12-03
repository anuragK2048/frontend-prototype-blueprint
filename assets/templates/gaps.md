# Gap register

Each gap is a capability the UI needs that the current system lacks or gets wrong. IDs are defined in the **first column** of the table below (the lint reads them there). Use `GAP-B` for backend/API/data gaps and `GAP-F` for frontend/infra/tooling gaps, numbered `01`, `02`, … Never reuse an ID.

**Priority:**
- **blocker** blocks a core flow in the spec
- **major** is important for completeness
- **minor** is nice to have

| ID | Priority | Summary | Evidence | Contract change | Interim fallback | Screens | ADR | Acceptance criteria | Status |
|---|---|---|---|---|---|---|---|---|---|
| {{GAP-Bnn}} | {{blocker / major / minor}} | {{one sentence}} | {{file:line}} | {{operationIds}} | {{what the UI does today}} | {{SCR-nn}} | {{ADR-NNNN or —}} | {{testable statements}} | open |

## Spec ↔ code conflicts

| Spec / doc claim | Code reality (file:line) | UI follows | Note |
|---|---|---|---|
