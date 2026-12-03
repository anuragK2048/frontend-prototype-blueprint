# QA pass {{N}}: {{PROJECT_NAME}} prototype

| Item | Value |
|---|---|
| Build stamp | {{output of the build-stamp command in qa-loop.md §1}} |
| URL | {{http://localhost:PORT/index.html?v=STAMP}} |
| Viewports / themes / densities | {{1440x900, 1280x800 · light, dark · comfortable, compact}} |
| Screenshots | `screens/pass{{N}}/` (in this qa/ folder) |
| Console errors / unhandled rejections | {{count}} |
| Visible undefined / NaN | {{count}} |
| Horizontal overflow | {{none / where}} |

## Headline

- S1: {{n}} · S2: {{n}} · S3: {{n}}
- Versus pass {{N-1}}: Fixed {{n}} · Partial {{n}} · Open {{n}} · New {{n}}

## {{SCR-nn Screen name}}

| ID | Sev | Element (selector / data-cmp) | Expected (spec ref) | Actual | Screenshot | Owner | Status |
|---|---|---|---|---|---|---|---|
| {{SCRnn-1}} | {{S2}} | {{CMP-…}} | {{spec/04 §n AC 3}} | {{…}} | {{file.png}} | {{owner}} | {{New / Open / Partial / Fixed}} |

## Not covered

{{what was not tested and why}}
