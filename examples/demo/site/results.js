import {node,byId} from "./state.js";
export function clear(){
  byId("answer").hidden=true;
  byId("answer").replaceChildren();
  byId("results").replaceChildren(node("h2","Evidence"),node("p","Retrieved sections will appear here in ranking order."));
}
export function display(b,question,parents){
  const area=byId("results");
  if(b.outcome!=="retrieval_only")answer(b);
  area.replaceChildren(node("h2",parents?"Evidence":"Fragment inspection"),node("p",question),
    node("small",b.evidence.length+" results · Retrieval "+b.retrieval_seconds.toFixed(3)+" s · Total "+b.elapsed_seconds.toFixed(3)+" s · Local only"));
  if(!b.evidence.length)area.append(node("p","No matching evidence. Try different wording or a lower threshold.","notice"));
  const list=node("ol");
  area.append(list);
  b.evidence.forEach((c,i)=>{
    const m=c.metadata;
    const li=node("li");
    li.append(node("div","Context "+(i+1)+" · "+m.type+" · Score "+c.score,"eyebrow"),
      node("h3",m.source),node("p",[m.section,m.clause!==null?"Clause "+m.clause:"",m.page!==null?"Page "+m.page:""].filter(Boolean).join(" · ")));
    const block=node("div",undefined,"excerpt");
    c.text.split(/\b(except|unless|not entitled|subject to|provided that)\b/gi).forEach((part,j)=>block.append(j%2?node("mark",part):part));
    const details=node("details");
    details.append(node("summary","Technical details"),node("p",["ID "+c.id,c.parent_id?"Parent "+c.parent_id:"","Version "+m.doc_version,"Chunk "+m.chunk_index,m.embed_model].filter(Boolean).join(" · ")));
    li.append(block,details);
    list.append(li);
  });
}
function answer(b){
  const area=byId("answer");
  area.hidden=false;
  const titles={
    generated_answer:"Generated answer",
    empty_context_refusal:"No evidence · No completion",
    model_reported_not_found:"Model reported no answer",
    generation_unavailable:"Generation unavailable",
    generation_failed:"Generation failed"
  };
  area.append(node("h2",titles[b.outcome]));
  if(b.error){
    const warning=node("p",b.error.message+" "+b.error.action,"notice warning");
    warning.setAttribute("role","alert");
    area.append(warning);
    return;
  }
  const g=b.generation;
  if(g.truncated)area.append(node("p","Truncated output. The answer may be incomplete.","notice warning"));
  area.append(node("div",g.text,"answerText"),node("p",g.model+" · "+g.elapsed_seconds.toFixed(3)+" s · Finish reason "+(g.finish_reason??"Unavailable")));
  const metrics=node("dl");
  for (const key of ["prompt","completion","reasoning","total"]){
    metrics.append(node("dt",key+" tokens"),node("dd",g[key+"_tokens"]??"Unavailable"));
  }
  area.append(metrics,node("small",b.evidence.length?"Context numbers indicate order only. Check model claims against the evidence below.":"Retrieval may have used embeddings. No sections were returned."));
}
