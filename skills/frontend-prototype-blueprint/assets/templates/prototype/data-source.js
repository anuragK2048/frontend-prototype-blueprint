// data-source.js: THE seam between UI and data. Screens call only ds.call / ds.subscribe.
//
//   ds.call(operationId, params)              -> Promise<response body exactly as in the contract>
//   ds.subscribe(name, params, fn)            -> unsubscribe()   name = event or stream id; fn(envelope)
//   ds.setMode('target' | 'current-backend' | 'http')
//   ds.registerScenario(id, fixtures), ds.setScenario(id), ds.configure({ latencyMs, failRate, baseUrl })
//
// Modes
//   target          every operation works (incl. proposed) -> shows the intended UX
//   current-backend proposed ops reject 501 NOT_IMPLEMENTED with the gap ids; partial ops drop their
//                   gap fields (OPERATIONS[op].partialOmit); proposed events are not delivered
//                   -> shows the interim fallbacks promised by the spec
//   http            forwards to a real backend using OPERATIONS[op].method/path. Reserved for the later
//                   production-wiring check; not exposed in the prototype ribbon.
//
// params: path params by name, other scalar/array values -> query string, `params.body` -> JSON body.
// subscribe params filter delivery: each key must equal envelope[key] ?? envelope.scope?.[key]
// ?? envelope.payload?.[key] when that value is present (absent values do not filter).
// Mock handlers: handlers[opId] = ({ params, db, scenario }) => body (sync or async).
// `db` is the active scenario's fixture set; mutate it for writes so the UI sees consistent state.

import { OPERATIONS, EVENTS } from './contract-meta.js';

const MODES = new Set(['target', 'current-backend', 'http']);
const has = (obj, key) => Object.prototype.hasOwnProperty.call(obj, key);
const listeners = new Map(); // name -> Set<{ params, fn }>
const state = {
  mode: 'target',
  scenario: null,
  scenarios: {},          // id -> fixture set (register via ds.registerScenario)
  latencyMs: [80, 300],
  failRate: 0,
  baseUrl: '',
};

export const handlers = {
  // 'runs.get_status': ({ params, db }) => db.runs[params.run_id].status,
};

const clone = typeof structuredClone === 'function'
  ? (v) => structuredClone(v)
  : (v) => (v === undefined ? v : JSON.parse(JSON.stringify(v)));

function delay() {
  const [min, max] = state.latencyMs;
  return new Promise((r) => setTimeout(r, min + Math.random() * Math.max(0, max - min)));
}

function apiError(status, error_code, message, details = null) {
  // Mirror the contract's error envelope here (field names must match production).
  const err = new Error(message);
  err.status = status;
  err.body = { error_code, message, details, timestamp: new Date().toISOString() };
  return err;
}

function omitPath(obj, path) {
  // path like "findings[].linked_claims", "a.b", or "findings[]" (drops the whole field)
  if (obj == null || typeof obj !== 'object') return;
  const [head, ...rest] = path.split('.');
  const isArr = head.endsWith('[]');
  const key = isArr ? head.slice(0, -2) : head;
  if (!rest.length) { delete obj[key]; return; }
  if (isArr) { (Array.isArray(obj[key]) ? obj[key] : []).forEach((item) => omitPath(item, rest.join('.'))); return; }
  omitPath(obj[key], rest.join('.'));
}

function buildUrl(template, params) {
  const used = new Set();
  const path = template.replace(/\{([^}]+)\}/g, (_, k) => {
    if (params[k] === undefined || params[k] === null) throw apiError(400, 'PROTOTYPE_MISSING_PATH_PARAM', `Missing path param ${k}`);
    used.add(k);
    return encodeURIComponent(params[k]);
  });
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (used.has(k) || k === 'body' || v === undefined || v === null) continue;
    if (Array.isArray(v)) v.forEach((item) => qs.append(k, String(item)));
    else if (typeof v !== 'object') qs.append(k, String(v));
  }
  const query = qs.toString();
  return state.baseUrl.replace(/\/+$/, '') + path + (query ? `?${query}` : '');
}

async function httpCall(opId, meta, params) {
  const method = String(meta.method || 'GET').toUpperCase();
  const hasBody = !['GET', 'HEAD', 'DELETE'].includes(method);
  const res = await fetch(buildUrl(meta.path, params), {
    method,
    credentials: 'include',
    headers: hasBody ? { 'Content-Type': 'application/json' } : {},
    body: hasBody ? JSON.stringify(params.body ?? {}) : undefined,
  });
  let body = null;
  if (res.status !== 204) {
    const text = await res.text();
    if (text) {
      try { body = JSON.parse(text); } catch {
        throw Object.assign(new Error(`${opId}: response is not JSON`), { status: res.status, body: text });
      }
    }
  }
  if (!res.ok) throw Object.assign(new Error(`${opId} failed`), { status: res.status, body });
  return body;
}

function matches(filter, env) {
  return Object.entries(filter || {}).every(([k, want]) => {
    const got = env?.[k] ?? env?.scope?.[k] ?? env?.payload?.[k];
    return got === undefined || got === want;
  });
}

export const ds = {
  registerScenario(id, fixtures) { state.scenarios[id] = fixtures; if (!state.scenario) state.scenario = id; },
  setScenario(id) {
    if (!has(state.scenarios, id)) throw new Error(`unknown scenario ${id}`);
    state.scenario = id;
  },
  setMode(mode) {
    if (!MODES.has(mode)) throw new Error(`unknown mode ${mode} (use ${[...MODES].join(', ')})`);
    state.mode = mode;
  },
  get mode() { return state.mode; },
  configure(opts) { Object.assign(state, opts); },

  async call(opId, params = {}) {
    if (!has(OPERATIONS, opId)) throw apiError(500, 'PROTOTYPE_UNKNOWN_OPERATION', `No contract-meta entry for ${opId}`);
    const meta = OPERATIONS[opId];
    if (state.mode === 'http') return httpCall(opId, meta, params);
    await delay();
    if (state.failRate && Math.random() < state.failRate) throw apiError(503, 'SIMULATED_FAILURE', 'Simulated failure');
    if (state.mode === 'current-backend' && meta.status === 'proposed') {
      throw apiError(501, 'NOT_IMPLEMENTED', `${opId} is proposed (not in the current backend)`, { gaps: meta.gaps || [] });
    }
    if (!has(handlers, opId)) throw apiError(500, 'PROTOTYPE_NO_HANDLER', `No mock handler for ${opId}`);
    const db = state.scenarios[state.scenario];
    let body;
    try {
      body = clone(await handlers[opId]({ params, db, scenario: state.scenario }));
    } catch (e) {
      if (e && e.status && e.body) throw e; // handler raised a contract error on purpose
      throw apiError(500, 'PROTOTYPE_HANDLER_ERROR', `${opId}: ${e && e.message ? e.message : e}`);
    }
    if (state.mode === 'current-backend' && meta.status === 'partial') {
      (meta.partialOmit || []).forEach((p) => omitPath(body, p));
    }
    return body;
  },

  subscribe(name, params, fn) {
    if (!has(EVENTS, name) && !has(OPERATIONS, name)) throw new Error(`No contract-meta entry for event/stream ${name}`);
    if (!listeners.has(name)) listeners.set(name, new Set());
    const entry = { params: params || {}, fn };
    listeners.get(name).add(entry);
    return () => listeners.get(name)?.delete(entry);
  },

  // Called by simulator.js (and by QA via window.__proto). Same envelope as production.
  emit(name, envelope) {
    const meta = (has(EVENTS, name) && EVENTS[name]) || (has(OPERATIONS, name) && OPERATIONS[name]) || {};
    if (state.mode === 'current-backend' && meta.status === 'proposed') return;
    for (const { params, fn } of [...(listeners.get(name) || [])]) { // snapshot: late subscribers wait for the next event
      if (!matches(params, envelope)) continue;
      try { fn(clone(envelope)); } catch (e) { console.error(`[ds] listener for ${name} failed`, e); }
    }
  },
};

if (typeof window !== 'undefined') window.__proto = Object.assign(window.__proto || {}, { ds });
