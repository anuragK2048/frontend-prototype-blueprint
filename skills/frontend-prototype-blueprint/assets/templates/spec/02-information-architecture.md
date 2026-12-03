# 02: Information architecture, routing and app shell

## 1. Object model the UI navigates

```
{{tree of user-visible objects and their containment}}
```

## 2. Routes (deep-linkable; selection state in the URL)

| Route | Screen | Notes |
|---|---|---|
| {{/path}} | {{SCR-nn}} | {{…}} |

## 3. App shell and layout

{{ASCII layout per breakpoint; which panels are always mounted; how layout changes with domain state}}

| Breakpoint | Behaviour |
|---|---|
| ≥ 1280 | {{…}} |
| 1024–1279 | {{…}} |
| < 768 | {{…}} |

## 4. Global UI states

| State | Treatment |
|---|---|
| loading | {{…}} |
| empty | {{…}} |
| live / updating | {{…}} |
| reconnecting / offline | {{…}} |
| historical / expired | {{…}} |
| error | {{…}} |
| not found / forbidden | {{…}} |

## 5. Keyboard map

| Keys | Action |
|---|---|
| {{⌘K}} | {{command palette}} |
