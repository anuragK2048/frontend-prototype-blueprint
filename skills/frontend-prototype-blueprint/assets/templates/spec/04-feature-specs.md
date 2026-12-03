# 04: Feature and screen specifications

One section per screen, plus major shared components. Heading format (the lint checks it): `## N. SCR-nn <Screen name>`. Components named in **Anatomy** become `CMP-*` IDs in `../traceability.md` and `data-cmp` attributes in the prototype.

## 1. SCR-nn {{Screen name; replace nn with 01, 02, …}}

**Purpose:** {{1-2 lines}}. **Placement:** {{where in the shell}}.

**Data:** operations {{`domain.verb_object`, …}} · events {{`EVENT_NAME`, …}} · stores {{…}}

**Anatomy:**
1. {{CMP-kebab-name}}: {{what it shows}}

**States:**

| State | Treatment |
|---|---|
| loading | {{…}} |
| empty | {{…}} |
| error | {{…}} |
| {{domain state}} | {{…}} |

**Interactions:** {{click/hover/keyboard; optimistic vs server-confirmed; confirmations}}

**Acceptance criteria:**
- {{testable statement (timing, count, keyboard path, exact copy)}}
