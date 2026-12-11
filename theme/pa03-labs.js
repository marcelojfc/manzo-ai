/* Locale- and resource-scoped local draft. No file contents or feedback stored. */
(()=>{"use strict";
 document.addEventListener("DOMContentLoaded",()=>{
 const host=document.querySelector("[data-pa-draft]");if(!host)return;
 const kind=host.dataset.paDraft,config={numbers:["nc-form","nc-"],credits:["cr-form","cr-"],project:["pc-form","pc-"]}[kind];
 if(!config)return;
 const form=document.getElementById(config[0]),status=host.querySelector("[data-pa-status]"),reset=host.querySelector("[data-pa-reset]"),copy=JSON.parse(host.dataset.paCopy);
 if(!form||!status||!reset)return;
 const key="manzo-pa03-draft-v1:"+kind+":"+document.documentElement.lang;
 const fields=[...form.querySelectorAll("input[id],select[id],textarea[id]")].filter(x=>x.id.startsWith(config[1])&&x.type!=="file"&&x.type!=="hidden"&&x.type!=="button");
 const value=el=>el.type==="checkbox"?el.checked:el.value;
 const save=()=>{try{const data={version:1,values:Object.fromEntries(fields.map(el=>[el.id,value(el)]))};const raw=JSON.stringify(data);if(raw.length>150000)throw Error("limit");localStorage.setItem(key,raw);status.textContent=copy.saved;}catch(_){status.textContent=copy.error;}};
 try{const raw=localStorage.getItem(key);if(raw){const data=JSON.parse(raw);if(data.version!==1||!data.values||Array.isArray(data.values)||raw.length>150000)throw Error("schema");
 for(const el of fields){const v=data.values[el.id];if(el.type==="checkbox"){if(typeof v==="boolean")el.checked=v;continue;}if(typeof v!=="string")continue;
 if(el.tagName==="SELECT"&&!Array.from(el.options).some(o=>o.value===v))continue;
 el.value=v.slice(0,el.maxLength>0?el.maxLength:5000);}
 status.textContent=copy.restored;}}
 catch(_){status.textContent=copy.error;}
 form.addEventListener("input",save);form.addEventListener("change",e=>{if(e.target.type!=="file")save();});
 form.addEventListener("manzo:draft-change",save);
 reset.disabled=false;
 reset.addEventListener("click",()=>{if(!confirm(copy.confirm))return;let removed=true;try{localStorage.removeItem(key);}catch(_){removed=false;}
 form.reset();form.dispatchEvent(new CustomEvent("manzo:draft-reset"));
 for(const el of fields)el.removeAttribute("aria-invalid");
 const ids={numbers:["nc-score","nc-status",...Array.from({length:6},(_,i)=>"nc-answer"+i)],credits:["cr-result","cr-status"],project:["pc-status"]}[kind];
 for(const id of ids){const node=document.getElementById(id);if(node)node.replaceChildren();}
 status.textContent=removed?copy.cleared:copy.error;
 });
 });
})();
