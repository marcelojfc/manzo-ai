/* F5 allowlisted form fields only. No remote requests, no quiz or checklist storage. */
(()=>{"use strict";document.addEventListener("DOMContentLoaded",()=>{
 const host=document.querySelector("[data-pa-legacy-draft]");if(!host)return;
 const c=JSON.parse(host.dataset.paLegacyCopy),fields=c.fields.map(id=>document.getElementById(id));
 if(fields.some(x=>!x))return;
 const key="manzo-pa03-legacy-v1:"+c.kind+":"+document.documentElement.lang;
 const status=host.querySelector("[data-pa-legacy-status]"),reset=host.querySelector("[data-pa-legacy-reset]"),exp=host.querySelector("[data-pa-legacy-export]");
 const initials=fields.map(x=>x.value);
 fields.filter(x=>x.tagName!=="SELECT").forEach(x=>x.maxLength=12000);
 let restoring=false;
 const invalidate=()=>{const result=document.getElementById("mr-grade-result");if(result)result.textContent="";};
 const apply=values=>{restoring=true;try{fields.forEach((x,i)=>{const v=values[i];if(typeof v!=="string")return;if(x.tagName==="SELECT"&&!Array.from(x.options).some(o=>o.value===v))return;x.value=v.slice(0,12000);x.dispatchEvent(new Event("input",{bubbles:true}));x.dispatchEvent(new Event("change",{bubbles:true}));});invalidate();}finally{restoring=false;}};
 function save(){if(restoring)return;invalidate();try{const raw=JSON.stringify({version:1,values:fields.map(x=>x.value)});if(raw.length>250000)throw Error("limit");localStorage.setItem(key,raw);status.textContent=c.saved;}catch(_){status.textContent=c.error;}}
 try{const raw=localStorage.getItem(key);if(raw){const d=JSON.parse(raw);if(raw.length>250000||d.version!==1||!Array.isArray(d.values)||d.values.length!==fields.length||d.values.some(v=>typeof v!=="string"||v.length>12000))throw Error("schema");apply(d.values);status.textContent=c.restored;}}catch(_){status.textContent=c.error;}
 for(const x of fields){x.addEventListener("input",save);x.addEventListener("change",save);}
 reset.disabled=false;exp.disabled=false;
 reset.onclick=()=>{if(!confirm(c.confirm))return;let removed=true;try{localStorage.removeItem(key);}catch(_){removed=false;}apply(initials);status.textContent=removed?c.cleared:c.error;};
 exp.onclick=()=>{const lines=["# "+c.title,"",c.criteria,""];
 for(const x of fields){const label=x.labels?.[0]?.textContent.trim()||x.getAttribute("aria-label")||x.id;const value=x.tagName==="SELECT"?(x.value?x.options[x.selectedIndex]?.textContent:""):x.value;lines.push("## "+label,"",value||"—","");}
 const url=URL.createObjectURL(new Blob([lines.join("\n")],{type:"text/markdown;charset=utf-8"}));const a=document.createElement("a");a.href=url;a.download="MANZO-AI-"+c.kind+"-"+document.documentElement.lang+".md";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
 };
});})();
