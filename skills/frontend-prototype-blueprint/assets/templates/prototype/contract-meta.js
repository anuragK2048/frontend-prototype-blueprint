// contract-meta.js: operation and event metadata mirrored from the contract.
// Keep the keys EXACTLY equal to the contract operationIds / event names. blueprint_lint checks
// every ds.call/ds.subscribe ID against the contract once it exists (P7).
// status: exists | partial | proposed | deprecated   (proposed ops still work in "target" mode)
// gaps: real IDs from gaps.md (the lint fails on GAP IDs that are not defined there).

export const OPERATIONS = {
  // 'runs.get_status': { method: 'GET', path: '/api/v1/runs/{run_id}/status', status: 'exists', gaps: [] },
  // 'runs.list':       { method: 'GET', path: '/api/v1/runs', status: 'proposed', gaps: ['<GAP id>'] },
  // 'runs.get_report': { method: 'GET', path: '/api/v1/runs/{run_id}/report', status: 'partial',
  //                      gaps: ['<GAP id>'], partialOmit: ['findings[].finding_index', 'findings[].linked_claims'] },
};

export const EVENTS = {
  // 'TRACE_SPAN_EVENT': { stream: 'runs.stream_telemetry', status: 'exists' },
};
