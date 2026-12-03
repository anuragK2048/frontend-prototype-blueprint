# Traceability matrix

Requirement → screen → component → contract operations/events → gaps → ADRs → suggested tests.

The lint reads the **Operations** and **Events** columns. Put only IDs there, separated by commas, and put notes in **Notes**. Each row is one component of one screen that touches data.

| Req | Screen | Component | Operations | Events | Gaps | ADRs | Tests (suggested) | Status | Notes |
|---|---|---|---|---|---|---|---|---|---|
| {{FR-001}} | {{SCR-01}} | {{CMP-example}} | {{domain.verb_object}} | {{EVENT_NAME or —}} | {{GAP-Bnn or —}} | {{ADR-NNNN or —}} | {{T-SCR01-01}} | {{prototyped / contract-ready / blocked}} | |

## Out of scope

| Requirement / pattern | Reason |
|---|---|
