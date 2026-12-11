/* Written case responses only; existing quiz, crossword and gate are unchanged. */
(()=>{"use strict";document.addEventListener("DOMContentLoaded",()=>{
 const host=document.querySelector("[data-pa-evidence]");if(!host)return;
 const c=JSON.parse(host.dataset.paEvidenceCopy),entries=c.fields.map(x=>({...x,el:document.getElementById(x.id)}));
 if(entries.some(x=>!x.el))return;
 const status=host.querySelector("[data-pa-evidence-status]"),reset=host.querySelector("[data-pa-evidence-reset]"),exp=host.querySelector("[data-pa-evidence-export]");
 const key="manzo-pa03-evidence-v1:"+c.kind+":"+document.documentElement.lang;
 let restoring=false;
 const save=()=>{if(restoring)return;try{localStorage.setItem(key,JSON.stringify({version:1,values:entries.map(x=>x.el.value)}));status.textContent=c.saved;}catch(_){status.textContent=c.error;}};
 try{const raw=localStorage.getItem(key);if(raw){const data=JSON.parse(raw);if(raw.length>150000||data.version!==1||!Array.isArray(data.values)||data.values.length!==entries.length||data.values.some(v=>typeof v!=="string"||v.length>5000))throw Error("schema");
 restoring=true;entries.forEach((x,i)=>{if(typeof data.values[i]==="string"){x.el.value=data.values[i].slice(0,5000);x.el.dispatchEvent(new Event("input",{bubbles:true}));}});status.textContent=c.restored;}}
 catch(_){status.textContent=c.error;}finally{restoring=false;}
 for(const x of entries)x.el.addEventListener("input",save);
 reset.disabled=false;exp.disabled=false;
 reset.onclick=()=>{if(!confirm(c.confirm))return;let removed=true;try{localStorage.removeItem(key);}catch(_){removed=false;}restoring=true;for(const x of entries){x.el.value="";x.el.dispatchEvent(new Event("input",{bubbles:true}));}restoring=false;document.dispatchEvent(new CustomEvent("manzo:written-evidence-reset",{detail:{kind:c.kind}}));status.textContent=removed?c.cleared:c.error;};
 exp.onclick=()=>{const lines=["# "+c.title,"",c.scope,"",...entries.flatMap((x,i)=>["## "+c.label+" "+(i+1)+" · "+x.label,"",x.el.value||"—",""]),"## "+c.review,...c.criteria.map(s=>"- "+s),"",c.decision];
 if(c.kind==="coding"){lines.push("","## "+c.unverified,...[...document.querySelectorAll("[data-hc-gate]")].map(x=>"- ["+(x.checked?"x":" ")+"] "+(x.closest("label")?.textContent.trim().replace(/\s+/g," ")||"")));}
 const url=URL.createObjectURL(new Blob([lines.join("\n")],{type:"text/markdown;charset=utf-8"}));const a=document.createElement("a");a.href=url;a.download="MANZO-AI-"+c.kind+"-"+document.documentElement.lang+".md";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);};
});})();
