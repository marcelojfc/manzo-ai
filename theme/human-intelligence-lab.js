"use strict";
(() => {
  const lab=document.querySelector("[data-hil-lab]");
  if(!lab)return;
  const status=lab.querySelector("#hil-status");
  const stages=Array.from(lab.querySelectorAll("[data-hil-stage]"));
  const finish=lab.querySelector("[data-hil-finish]");
  const fields=stages.map(s=>s.querySelector("textarea"));
  function update(){finish.hidden=!(stages.every(s=>!s.hidden)&&fields.every(f=>f.value.trim()));}
  lab.querySelectorAll("[data-hil-next]").forEach(b=>b.addEventListener("click",()=>{
    const i=Number(b.dataset.hilNext)-1;
    if(!fields[i].value.trim()){status.textContent=lab.dataset.empty;fields[i].focus();return;}
    fields[i].readOnly=true;b.disabled=true;
    stages[i+1].hidden=false;fields[i+1].focus();status.textContent="";update();
  }));
  fields.forEach(f=>f.addEventListener("input",update));
  lab.querySelector("[data-hil-export]").addEventListener("click",()=>{
    if(!fields.every(f=>f.value.trim())){status.textContent=lab.dataset.empty;return;}
    const contents=["MANZO AI — Human Intelligence Lab",lab.querySelector("h2").nextElementSibling.textContent,
      ...stages.map((s,i)=>s.querySelector("h3").textContent+"\n"+fields[i].value)].join("\n\n");
    const a=document.createElement("a");
    const url=URL.createObjectURL(new Blob([contents],{type:"text/plain;charset=utf-8"}));
    a.href=url;a.download="MANZO-AI-HIL-"+document.documentElement.lang+".txt";a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);status.textContent=lab.dataset.exported;
  });
})();