export const state = { sequence: 0, pending: false, health: null, check: null, collection: null };
export const byId = id => document.getElementById(id);
export function node(tag, text, cls) {
  const item = document.createElement(tag);
  if (text !== undefined) item.textContent = text;
  if (cls) item.className = cls;
  return item;
}
export function busy(label) {
  state.pending = Boolean(label);
  byId("pending").textContent = label;
  byId("refreshBtn").disabled = state.pending;
  for (const id of ["dashboard","query"]) byId(id).setAttribute("aria-busy", String(state.pending));
  document.dispatchEvent(new Event("studio-state"));
}
export function fail(message) { byId("failure").textContent = message; }
