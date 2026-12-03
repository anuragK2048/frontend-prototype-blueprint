# Frontend architecture: {{PROJECT_NAME}}

> **Suggested by the frontend-prototype-blueprint skill.** These are recommendations, not constraints. Follow the project's conventions and ADRs where they differ, and record deviations as ADRs.

## 1. Stack

| Concern | Suggestion | Why / alternative |
|---|---|---|
| Language / build | {{TypeScript + Vite}} | {{…}} |
| UI framework | {{respect the existing target stack}} | {{…}} |
| Routing (selection in the URL) | {{…}} | deep links required by spec/02 |
| Server state | {{a cache with keys and invalidations from the contract's x-client}} | |
| Realtime | {{a framework-agnostic client feeding pure stores; selector hooks}} | |
| Forms / validation | {{schemas mirrored from the contract}} | |
| Tables, charts, graphs | {{…}} | |
| Testing | see `testing-strategy.md` in this folder | |

## 2. Layers and folders

```
{{src/
  app/        shell, router, providers, error boundaries, theme
  api/        typed client generated from contracts/, error normalisation
  realtime/   connection state machine, envelope parsing, stores, selectors
  features/<group>/   screens and components per spec group
  components/ design-system primitives (from prototype tokens/base)
  mocks/      fixtures + simulator ported from the prototype (scenario names kept)}}
```

## 3. Data flow

- **Requests:** component → feature hook → server-state cache (key from `x-client.cacheKey`) → typed client → API. Mutations invalidate the keys listed in `x-client.invalidates`.
- **Realtime:** connection → envelope validation → dedupe by sequence → store reducers → narrow selectors, rendered in rAF batches. On a lifecycle event, invalidate the related queries.
- **Reconciliation with REST snapshots:** {{rules from spec/05}}

## 4. Migration from the prototype

| Prototype (CMP / file) | Production module | Notes |
|---|---|---|
| {{CMP-project-header / screens/project.js}} | {{features/project/ProjectHeader.tsx}} | {{…}} |

Drop the prototype-only pieces: the ribbon, the global demo state and `current-backend` mode. Keep the fixtures and the simulator as test and mock assets.

## 5. Quality

- **Performance budgets:** {{from spec/07}}
- **Accessibility:** {{WCAG level, keyboard map, live regions}}
- **Security:** sanitise all untrusted content, set a CSP, keep secrets out of the client, neutralise CSV/formula injection.
- **Diagnostics:** an error boundary per region, a copyable diagnostics block, an optional debug panel.
