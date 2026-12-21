import {byId,state,busy,fail} from "./state.js";
import {request} from "./api.js";
import {display,clear} from "./results.js";
const form=byId("searchForm"), question=byId("question"), parents=byId("parentsOption"),cross=byId("cross");
let remembered=true, draft=0;
function controls(){
  const allowed=state.collection?.collection_state==="ready" && state.check?.embedding==="present";
  byId("retrieve").disabled=state.pending || !allowed;
  byId("ask").disabled=!parents.checked || !allowed || state.pending;
  byId("guidance").textContent= !allowed?"A ready sample and the embedding model are required.":!parents.checked?"Fragment inspection only. Expand to full sections to generate answers.":state.check?.generation==="missing"?"Generation is unavailable. An empty search can still return a deterministic refusal.":"";
  byId("back").hidden=allowed;
  cross.disabled=!parents.checked;
  byId("count").textContent=Array.from(question.value.trim()).length+" / 2,000";
}
function edited(){
  draft++;
  if(!parents.checked&&!cross.disabled){remembered=cross.checked;cross.checked=false;}
  if(parents.checked&&cross.disabled)cross.checked=remembered;
  byId("validation").textContent="";
  clear();
  controls();
}
function invalid(field,message){
  byId("validation").textContent=message;
  field.focus();
}
form.oninput=edited;
byId("suggest").onclick=()=>{question.value=byId("suggest").textContent;edited();question.focus();};
form.onsubmit=async e=>{
  e.preventDefault();
  if(state.pending || !e.submitter || e.submitter.disabled)return;
  const text=question.value.trim(),top=byId("limit"),threshold=byId("threshold");
  if(!text || Array.from(text).length>2000)return invalid(question,"Enter 1–2,000 characters.");
  if(!top.validity.valid || !/^([1-9]|10)$/.test(top.value))return invalid(top,"Choose a whole number from 1 to 10.");
  if(!threshold.validity.valid)return invalid(threshold,"Choose a threshold from 0 to 1.");
  const q=Object.freeze({question:text,searcher:byId("searcher").value,top_k:top.valueAsNumber,threshold:threshold.value===""?null:threshold.valueAsNumber,expand_parent:parents.checked,follow_crossrefs:cross.checked});
  const seq=++state.sequence, submitted=draft;
  clear();
  fail("");
  const route=e.submitter.id;
  busy(route==="ask"?"Retrieving evidence and preparing an answer…":"Retrieving evidence…");
  try{
    const b=await request(route,q);
    if(seq!==state.sequence || submitted!==draft)return;
    if(b.outcome==="error")fail(b.error.message+" "+b.error.action);
    else display(b,text,q.expand_parent);
  }catch{
    if(seq===state.sequence && submitted===draft)fail("Response unavailable. Work may still be running. Refresh status before retrying.");
  }finally{if(seq===state.sequence)busy("");}
};
document.addEventListener("studio-state",controls);
edited();
