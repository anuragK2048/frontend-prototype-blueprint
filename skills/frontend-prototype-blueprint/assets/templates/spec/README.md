# {{PROJECT_NAME}}: UI/UX specification

{{One paragraph: what the UI must let users do. Mode A/B/C. Version and date.}}

> Runtime code and tests are authoritative. Where this spec and the code disagree, the conflict is logged in `../run-log.md`. Capabilities the UI needs but the backend lacks are `GAP-*` entries in [../gaps.md](../gaps.md); each has an interim fallback.

## Reading order

| # | File | Answers |
|---|---|---|
| 1 | [01-product-ux-principles.md](01-product-ux-principles.md) | Users, jobs, principles, scope guard, adopted patterns (I-nn) |
| 2 | [02-information-architecture.md](02-information-architecture.md) | Routes, shell, layout, global states, keyboard |
| 3 | [03-workflows.md](03-workflows.md) | WF-nn end-to-end flows with operations and edge cases |
| 4 | [04-feature-specs.md](04-feature-specs.md) | SCR-nn screens: data, anatomy, states, interactions, acceptance criteria |
| 5 | [05-data-and-realtime.md](05-data-and-realtime.md) | Endpoint map, realtime client, event → store → UI routing, caching |
| 6 | [06-design-system.md](06-design-system.md) | Tokens, scales, components, motion, copy |
| 7 | [07-quality.md](07-quality.md) | Performance, accessibility, security, testing approach, delivery, acceptance checklist |

## Non-negotiables

{{5-8 bullets, e.g. "the assistant panel is always available", "every number is traceable", "live views come from push events, not polling"}}

## Glossary

| Term | Meaning in the UI |
|---|---|
| {{term}} | {{meaning}} |
