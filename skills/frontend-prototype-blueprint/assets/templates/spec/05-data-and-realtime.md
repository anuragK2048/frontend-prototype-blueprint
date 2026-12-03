# 05: Data, contracts and realtime (as specified for the UI)

## 1. Client architecture (as the UI needs it)

{{layers: data seam / typed client, server-state cache, realtime client, stores, selectors}}

## 2. Endpoint map

| Feature | Operation | Method & path | Request | Response (key fields) | Status / gap |
|---|---|---|---|---|---|
| {{…}} | {{domain.verb_object}} | {{GET /…}} | {{…}} | {{…}} | {{exists / GAP-Bnn}} |

## 3. Error normalisation

{{error envelope fields; mapping by status then code; 401/409/422/503 handling}}

## 4. Realtime

- **Transport and envelope:** {{fields, ordering, resume cursor, heartbeat, end-of-stream, size limits}}
- **Connection state machine:** {{idle → connecting → live ⇄ stalled → reconnecting → live; ended; failed}}
- **Reconnect and backfill algorithm:** {{steps}}

| Event | Store mutation | UI surfaces updated |
|---|---|---|
| {{EVENT_NAME}} | {{…}} | {{SCR-nn, CMP-…}} |

**Reconciliation with REST snapshots:** {{which source wins for which field}}

## 5. Known bugs in the existing client to fix in the rebuild

- {{…}} (`{{file:line}}`)

## 6. Caching and persistence

| Data | Where | TTL / invalidation |
|---|---|---|
| {{…}} | {{query cache / local storage / session}} | {{…}} |

Never persisted: {{secrets, heavy content, personal data}}
