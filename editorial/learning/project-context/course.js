(function(root){
 'use strict';
 const IDS=['goal','audience','deliverable','constraints','decisions','evidence','done','pending','next','checks','version','openQuestions'];
 function validate(value){
  if(!value||value.format!=='manzo-project-context'||value.version!==1||!value.fields||Array.isArray(value.fields))throw Error('Invalid project');
  if(Object.keys(value.fields).length!==IDS.length||IDS.some(k=>!Object.prototype.hasOwnProperty.call(value.fields,k)||typeof value.fields[k]!=='string'||value.fields[k].length>1500))throw Error('Invalid fields');
  return Object.fromEntries(IDS.map(k=>[k,value.fields[k]]));
 }
 function serialise(fields,locale){return JSON.stringify({format:'manzo-project-context',version:1,locale,fields:validate({format:'manzo-project-context',version:1,fields})},null,2)+'\n';}
 function markdown(t,fields){return '# '+t.title+'\n\n'+t.fieldIds.map((key,i)=>'## '+t.fields[i][0]+'\n\n'+fields[key]).join('\n\n')+'\n\n## '+t.ui.promptTitle+'\n\n'+t.ui.prompt+'\n';}
 if(typeof module!=='undefined'&&module.exports)module.exports={IDS,validate,serialise,markdown};
 if(!root.document)return;
 const d=root.document,node=d.getElementById('pc-data');if(!node)return;
 const t=JSON.parse(node.textContent),u=t.ui,status=d.getElementById('pc-status');let previous=null;
 const read=()=>Object.fromEntries(IDS.map(k=>[k,d.getElementById('pc-'+k).value]));
 const apply=fields=>IDS.forEach(k=>{d.getElementById('pc-'+k).value=fields[k];});
 const download=(text,type,name)=>{const url=URL.createObjectURL(new Blob([text],{type})),a=d.createElement('a');a.href=url;a.download=name;d.body.append(a);a.click();a.remove();root.setTimeout(()=>URL.revokeObjectURL(url),1000);status.textContent=u.exported;};
 d.getElementById('pc-form').addEventListener('submit',e=>e.preventDefault());
 d.getElementById('pc-form').addEventListener('input',e=>{if(e.target.matches('textarea'))status.textContent='';});
 d.getElementById('pc-check').addEventListener('click',()=>{const count=Object.values(read()).filter(v=>v.trim()).length;status.textContent=count===IDS.length?u.complete:u.incomplete+': '+count+' / '+IDS.length;});
 d.getElementById('pc-md').addEventListener('click',()=>download(markdown(t,read()),'text/markdown;charset=utf-8','MANZO-AI-project.md'));
 d.getElementById('pc-json').addEventListener('click',()=>download(serialise(read(),d.documentElement.lang),'application/json;charset=utf-8','MANZO-AI-project.json'));
 d.getElementById('pc-file').addEventListener('change',async event=>{
  const file=event.target.files[0];if(!file)return;
  try{if(file.size>100000)throw Error('Oversized');const fields=validate(JSON.parse(await file.text()));previous=read();apply(fields);d.getElementById('pc-form').dispatchEvent(new CustomEvent('manzo:draft-change'));d.getElementById('pc-undo').hidden=false;status.textContent=u.imported;}
  catch(_){status.textContent=u.importError;}finally{event.target.value='';}
 });
 d.getElementById('pc-undo').addEventListener('click',()=>{if(previous){apply(previous);d.getElementById('pc-form').dispatchEvent(new CustomEvent('manzo:draft-change'));previous=null;d.getElementById('pc-undo').hidden=true;status.textContent=u.undone;}});
 d.querySelectorAll('[data-pc-unit]').forEach(a=>a.addEventListener('click',()=>{const unit=d.getElementById(a.dataset.pcUnit);unit.open=true;unit.querySelector('summary').focus();}));
 d.getElementById('pc-copy').addEventListener('click',async()=>{const n=d.getElementById('pc-copy-status');try{await root.navigator.clipboard.writeText(u.prompt);n.textContent=u.copied;}catch(_){n.textContent=u.copyFailed;}});
 d.getElementById('pc-form').addEventListener('manzo:draft-reset',()=>{previous=null;d.getElementById('pc-undo').hidden=true;d.getElementById('pc-file').value='';});
 d.getElementById('pc-fields').disabled=false;d.getElementById('pc-copy').disabled=false;
})(typeof window!=='undefined'?window:globalThis);
