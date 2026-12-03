// contract-meta.js: operation and event metadata mirrored from the contract.
// Keep the keys EXACTLY equal to the contract operationIds / event names. blueprint_lint checks
// every ds.call/ds.subscribe ID against the contract once it exists (P7).
// status: exists | partial | proposed | deprecated   (proposed ops still work in "target" mode)
// gaps: real IDs from gaps.md (the lint fails on GAP IDs that are not defined there).

export const OPERATIONS = {
  // 'projects.list':        { method: 'GET', path: '/api/v1/projects', status: 'proposed', gaps: ['<GAP id>'] },
  // 'projects.get':         { method: 'GET', path: '/api/v1/projects/{project_id}', status: 'partial',
  //                           gaps: ['<GAP id>'], partialOmit: ['latest_activity'] },
  // 'projects.get_members': { method: 'GET', path: '/api/v1/projects/{project_id}/members', status: 'exists', gaps: [] },
};

export const EVENTS = {
  // 'PROJECT_UPDATED': { stream: 'projects.stream_events', status: 'exists' },
};
