const routes = {setup:["initialized"],health:["health"],preflight:["preflight"],collection:["collection"]};
const numeric = n => Number.isFinite(n) && n>=0;
const string = s => typeof s==="string" && s.length>0;
const problem = p => p && [p.code,p.message,p.action].every(string);
const states=["empty","partial","ready"];
const collection=b=>b?.collection==="demo_policy" && Array.isArray(b.sources) &&
  b.sources.length===b.total_sources && b.sources.length<=5 &&
  [b.total_children,b.total_parents].every(numeric) &&
  b.sources.every(f=>string(f.source)&&string(f.doc_version)&&f.profile==="POLICY"&&string(f.ingested_at)&&[f.size,f.children,f.parents].every(numeric));
const valid = {
  setup: b => collection(b.status) && b.status.total_sources===5 && Array.isArray(b.ingest?.ingested) && Array.isArray(b.ingest.skipped) && [b.ingest.chunks_written,b.ingest.parents_written].every(numeric),
  health: b => b.app==="Docpipe Maestro Studio" && string(b.engine_version) && b.pii_policy_enabled===false && (b.revision===null || string(b.revision)) && (b.dirty===null || typeof b.dirty==="boolean"),
  preflight: b => [...states,"unsafe","unavailable","model_mismatch"].includes(b.collection_state) && ["reachable","unavailable","invalid","blocked"].includes(b.service) &&
    [b.embedding,b.generation].every(s=>["present","missing","unknown"].includes(s)) && Array.isArray(b.issues) && b.issues.every(problem),
  collection: b => states.includes(b.collection_state) && collection(b.status)
};
export async function request(route, payload) {
  if (!Object.hasOwn(routes,route)) throw Error();
  const response = await fetch("/api/v1/"+route, {credentials:"omit",mode:"same-origin",redirect:"error",cache:"no-store",
    ...(payload ? {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)} : {})});
  if (!response.headers.get("content-type")?.startsWith("application/json")) throw Error();
  const b = await response.json();
  if (b.local_only!==true || !numeric(b.elapsed_seconds)) throw Error();
  if (route==="ask" && ((b.outcome==="generation_unavailable" && response.status===503) || (b.outcome==="generation_failed" && [403,500].includes(response.status))) && problem(b.error) && b.generation===null && evidence(b) && b.evidence.length) return b;
  if (!response.ok && b.outcome==="error" && problem(b.error)) return b;
  if (!response.ok || !routes[route].includes(b.outcome) || !valid[route](b)) throw Error();
  return b;
}
routes.retrieve=["retrieval_only"];
const evidence = b => numeric(b.retrieval_seconds) && Array.isArray(b.evidence) && b.evidence.length<=10 &&
  b.evidence.every(c=>string(c.id)&&string(c.text)&&numeric(c.score)&&c.score<=1&&
    ["parent","child"].includes(c.metadata?.type)&&string(c.metadata.source)&&string(c.metadata.doc_version)&&!("vector" in c));
valid.retrieve=evidence;
routes.ask=["generated_answer","empty_context_refusal","model_reported_not_found"];
const nullableCount=n=>n===null || (Number.isInteger(n) && n>=0);
valid.ask=b=>evidence(b) && b.evidence.every(c=>c.metadata.type==="parent") &&
  (b.outcome==="empty_context_refusal")===(b.evidence.length===0) &&
  string(b.generation?.text)&&string(b.generation.model)&&typeof b.generation.truncated==="boolean"&&
  numeric(b.generation.elapsed_seconds)&&["completion","prompt","total","reasoning"].every(k=>nullableCount(b.generation[k+"_tokens"]));
