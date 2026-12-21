import {state,byId,node,busy,fail} from "./state.js";
import {request} from "./api.js";
function badge(id,label) {
  const item=byId(id);
  item.textContent=label[0].toUpperCase()+label.slice(1).replaceAll("_"," ");
  item.className="badge "+(["ready","present","reachable","Live · Local"].includes(label)?"good":
    ["missing","blocked","invalid","unavailable","unsafe","model_mismatch"].includes(label)?"warn":"");
}
function identity(h) {
  badge("live",h?"Live · Local":"Disconnected");
  byId("version").textContent=h?"Engine "+h.engine_version:"Engine unavailable";
  byId("revision").textContent=h?.revision ? h.revision.slice(0,8)+" · "+(h.dirty===null?"Changes unknown":h.dirty?"Local changes":"Clean checkout"):"Revision unavailable";
}
function render() {
  const {check,collection}=state;
  const s=collection?.status;
  badge("collectionState",collection?.collection_state??(state.pending?"Checking":"Status unavailable"));
  for (const key of ["embedding","generation","service"]) badge(key,check?.[key]??"unknown");
  for (const key of ["sources","children","parents"]) byId(key).textContent=s?.["total_"+key]??"—";
  byId("issues").replaceChildren(...(check?.issues??[]).filter(p=>p.code!=="setup_required").map(p=>node("p",p.message+" "+p.action)));
  byId("details").textContent=s ? (s.total_sources ? "Model lock "+s.embed_model+" · "+s.embed_dim+" dimensions" : "No sources indexed yet. Initialize the sample to inspect source versions and sections.") : "Status unavailable";
  const ready=collection?.collection_state==="ready";
  byId("go").hidden=!ready;
  byId("reason").textContent=!s?"Check the collection before indexing.":check?.embedding!=="present"?"Indexing requires a verified local embedding connection.":ready?"Unchanged files will be skipped.":"Only the five bundled samples will be indexed.";
  const records=byId("records");
  records.replaceChildren();
  for(const file of s?.sources??[]) {
    const row=node("details");
    row.append(node("summary",file.source),node("p",[file.profile,file.doc_version,file.size+" bytes",file.children+" children",file.parents+" parents",file.ingested_at].join(" · ")));
    records.append(row);
  }
  available();

}
export async function refresh(preserve=false) {
  if (state.pending) return;
  const seq=++state.sequence;
  if (!preserve) { fail(""); byId("summary").replaceChildren(); }
  state.collection=state.check=null;
  busy("Checking readiness…");
  render();
  async function get(name) {
    try {
      const b=await request(name);
      if (b.error) throw b.error;
      return b;
    } catch (e) {
      if(seq===state.sequence && !byId("failure").textContent) fail(e.action ? e.message+" "+e.action : "Studio is unreachable or returned an invalid response. Refresh status to retry.");
      return null;
    }
  }
  const health=get("health").then(h=>{if(seq===state.sequence) identity(state.health=h);});
  const check=await get("preflight");
  const collection=await get("collection");
  await health;
  if(seq!==state.sequence)return;
  state.check=check;
  state.collection=collection;
  busy("");
  render();
}
function available() {
  byId("setup").disabled=state.pending || !state.collection || state.check?.embedding!=="present";
}
document.addEventListener("studio-state",available);
const dialog=byId("confirm");
byId("setup").onclick=()=>dialog.showModal();
byId("cancel").onclick=()=>dialog.close();
byId("proceed").onclick=async()=>{
  if(state.pending || !dialog.open)return;
  dialog.close();
  const seq=++state.sequence;
  fail("");
  busy("Indexing sample documents");
  byId("summary").replaceChildren();
  try {
    const b=await request("setup",{});
    if(seq!==state.sequence)return;
    if(b.error)fail(b.error.message+" "+b.error.action);
    else {
      const i=b.ingest;
      byId("summary").append(node("p","Indexed "+(i.ingested.join(", ")||"none")+". Skipped "+(i.skipped.join(", ")||"none")+". Wrote "+i.chunks_written+" child chunks and "+i.parents_written+" parent sections in "+b.elapsed_seconds.toFixed(2)+" s.","notice"));
    }
  } catch {
    if(seq!==state.sequence)return;
    state.collection=null;
    fail("Indexing outcome unknown. The operation may still be running. Refresh status before retrying.");
    busy("");
    render();
    return;
  }
  busy("");
  await refresh(true);
};
