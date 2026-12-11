(function(root){
 "use strict";
 function assess(claims,answers){
  if(answers.length!==claims.length||answers.some(a=>!a.status||!a.source||!a.reason.trim()))return null;
  return claims.map((c,i)=>({status:answers[i].status===c.status,source:answers[i].source===c.source}));
 }
 function dossier(t,answers,rewrite,ratings){
  const u=t.ui;
  return '# '+t.title+'\n\n'+u.workingSheet+'\n\n'+answers.map((a,i)=>'## '+(i+1)+'. '+t.claims[i].text+'\n\n'+u.classification+': '+(u.statuses[a.status]||u.noAnswer)+'\n\n'+u.source+': '+(a.source==='all'?u.all:a.source||u.noAnswer)+'\n\n'+u.reason+': '+(a.reason.trim()||u.noAnswer)).join('\n\n')+'\n\n## '+u.rewrite+'\n\n'+(rewrite.trim()||u.noAnswer)+'\n\n## '+u.rubric+'\n\n'+t.rubric.map((r,i)=>'- '+r[0]+': '+(ratings[i]||u.unrated)).join('\n')+'\n\n'+u.resultLimit+'\n';
 }
 if(typeof module!=='undefined'&&module.exports)module.exports={assess,dossier};
 if(!root.document)return;
 const document=root.document,node=document.getElementById('dc-data');if(!node)return;
 const t=JSON.parse(node.textContent),u=t.ui;
 const read=()=>t.claims.map((_,i)=>({status:document.getElementById('status-'+(i+1)).value,source:document.getElementById('source-'+(i+1)).value,reason:document.getElementById('reason-'+(i+1)).value}));
 document.getElementById('dc-form').addEventListener('submit',e=>e.preventDefault());
 document.getElementById('dc-check').addEventListener('click',()=>{
  const answers=read(),result=assess(t.claims,answers),output=document.getElementById('dc-result');
  if(!result){output.textContent=u.incomplete;return;}
  let correct=0;
  result.forEach((r,i)=>{correct+=Number(r.status)+Number(r.source);const box=document.getElementById('feedback-'+(i+1)),c=t.claims[i];box.hidden=false;box.textContent=u.yours+': '+u.statuses[answers[i].status]+' · '+(answers[i].source==='all'?u.all:answers[i].source)+' ('+(r.status&&r.source?u.correct:u.incorrect)+'). '+u.expected+': '+u.statuses[c.status]+' · '+c.reference+'. '+c.feedback;});
  output.textContent=u.result+': '+correct+' / '+(t.claims.length*2)+'. '+u.resultLimit;
 });
 document.getElementById('dc-form').addEventListener('input',event=>{
  if(!event.target.matches('[id^="status-"],[id^="source-"],[id^="reason-"]'))return;
  document.getElementById('dc-result').textContent='';document.querySelectorAll('.dc-answer').forEach(n=>{n.hidden=true;});
 });
 document.getElementById('dc-export').addEventListener('click',()=>{
  const ratings=t.rubric.map((_,i)=>{const s=document.getElementById('rubric-'+(i+1));return s.value===''?'':u.levels[Number(s.value)];});
  const text=dossier(t,read(),document.getElementById('dc-rewrite').value,ratings),url=URL.createObjectURL(new Blob([text],{type:'text/markdown;charset=utf-8'}));
  const link=document.createElement('a');link.href=url;link.download='MANZO-AI-dossier.md';document.body.append(link);link.click();link.remove();root.setTimeout(()=>URL.revokeObjectURL(url),1000);document.getElementById('dc-export-status').textContent=u.exported;
 });
 document.querySelectorAll('[data-open-unit]').forEach(a=>a.addEventListener('click',()=>{const unit=document.getElementById(a.dataset.openUnit);unit.open=true;unit.querySelector('summary').focus();}));
 document.getElementById('dc-copy').addEventListener('click',async()=>{const n=document.getElementById('dc-copy-status');try{await root.navigator.clipboard.writeText(u.prompt);n.textContent=u.copied;}catch(_){n.textContent=u.copyFailed;}});
 const key='manzo-document-literacy-v1:'+document.documentElement.lang;
 const form=document.getElementById('dc-form'),draftStatus=document.getElementById('dc-draft-status');
 const fields=[...form.querySelectorAll('textarea,select')];
 function save(){
  try{
   root.localStorage.setItem(key,JSON.stringify({version:1,values:fields.map(el=>el.value)}));draftStatus.textContent=u.saved;
  }catch(_){draftStatus.textContent=u.unavailable;}
 }
 try{
  const raw=root.localStorage.getItem(key);
  if(raw){
   const data=JSON.parse(raw);
   if(data.version!==1||!Array.isArray(data.values)||data.values.length!==fields.length)throw Error('draft schema');
   fields.forEach((el,i)=>{
    const val=data.values[i];
    if(typeof val!=='string')return;
    if(el.tagName==='SELECT'&&!Array.from(el.options).some(o=>o.value===val))return;
    el.value=val.slice(0,12000);
   });
   draftStatus.textContent=u.restored;
  }
 }catch(_){draftStatus.textContent=u.unavailable;}
 fields.filter(el=>el.tagName==='TEXTAREA').forEach(el=>el.maxLength=12000);
 form.addEventListener('input',save);form.addEventListener('change',save);
 document.getElementById('dc-reset').addEventListener('click',()=>{
  if(!root.confirm(u.confirm))return;
  try{root.localStorage.removeItem(key);}catch(_){draftStatus.textContent=u.unavailable;return;}
  form.reset();document.getElementById('dc-result').textContent='';
  document.getElementById('dc-export-status').textContent='';
  document.querySelectorAll('.dc-answer').forEach(n=>{n.hidden=true;n.textContent='';});
  document.querySelectorAll('.dc-print-value').forEach(n=>n.remove());
  draftStatus.textContent=u.cleared;
 });
 document.getElementById('dc-print').addEventListener('click',()=>{
  document.querySelectorAll('.dc-print-value').forEach(el=>el.remove());
  for(const field of fields){const p=document.createElement('p');p.className='dc-print-value';p.textContent=(field.tagName==='SELECT'?field.options[field.selectedIndex]?.textContent:field.value)||'—';field.after(p);}
  root.print();
 });
 const dialog=document.getElementById('dc-quick-dossier');
 if(dialog&&typeof dialog.showModal==='function'){
  let trigger;
  document.querySelectorAll('[data-dc-consult]').forEach(button=>{button.hidden=false;button.onclick=()=>{trigger=button;dialog.showModal();};});
  dialog.addEventListener('close',()=>trigger?.focus());
 }
 if('IntersectionObserver' in root){
  const anchors=[...document.querySelectorAll('.dc-section-nav a[href^="#"]')];
  const mark=id=>anchors.forEach(a=>a.getAttribute('href')==='#'+id?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'));
  const observer=new root.IntersectionObserver(entries=>{for(const entry of entries)if(entry.isIntersecting)mark(entry.target.id);},{rootMargin:'-10% 0px -70% 0px'});
  anchors.forEach(a=>{const target=document.querySelector(a.getAttribute('href'));if(target)observer.observe(target);});
  mark('path');
 }
 document.getElementById('dc-fields').disabled=false;document.getElementById('dc-copy').disabled=false;
})(typeof window!=='undefined'?window:globalThis);
