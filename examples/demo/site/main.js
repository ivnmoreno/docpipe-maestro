import "./query.js";
import {byId} from "./state.js";
import {refresh} from "./dashboard.js";
function navigate(){
  const query=location.hash==="#query";
  const title=query?"Query":"Dashboard";
  byId("dashboard").hidden=query;
  byId("query").hidden=!query;
  byId("heading").textContent=title;
  byId("subtitle").textContent=query?"Search the sample collection and inspect the evidence.":"Check your local models and manage the sample collection.";
  document.title=title+" · Docpipe Maestro Studio";
  for (const link of document.querySelectorAll("nav a")){
    if(link.hash===(query?"#query":"#dashboard")) link.setAttribute("aria-current","page");
    else link.removeAttribute("aria-current");
  }
  byId("heading").focus({preventScroll:true});
  window.scrollTo(0,0);
}
document.querySelector(".skip").onclick=e=>{e.preventDefault();byId("heading").focus();};
byId("refreshBtn").onclick=()=>refresh();
window.addEventListener("hashchange",navigate);
navigate();
refresh();
window.addEventListener("pageshow",event=>{
  if(event.persisted)location.reload();
});
window.addEventListener("pagehide",()=>{
  byId("searchForm").reset();
  byId("question").dispatchEvent(new Event("input",{bubbles:true}));
});
