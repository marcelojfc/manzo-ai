#!/usr/bin/env python3
"""Give archive-backed introductory lessons the shared Academy reading format.

Content is moved verbatim. Existing anchors, exercises and route navigation
survive; the native portal rail and mobile navigation keep their own behavior.
"""
import argparse
import hashlib
from html import escape,unescape
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import unicodedata
from academy_catalog import inventory,BASE,HUBS
ROOT=Path(__file__).resolve().parent
MARKER='data-foundation-course="v1"'
ASSETS=('foundation-format.css','foundation-format.js')
COPY={
 'it':dict(start='Inizia la lezione',practice='Vai alla pratica',outcome='Al termine saprai',steps=['Leggi','Prova','Verifica','Collega'],sections='Dentro la lezione',lead='Segui le sezioni in ordine oppure apri quella che ti serve. Gli esempi e le correzioni restano accanto al contenuto.',next='Continua alla prossima sezione',back='Torna all’indice della lezione',editorial='Metodo e aggiornamento',label='Indice della lezione'),
 'en':dict(start='Start the lesson',practice='Go to practice',outcome='You will be able to',steps=['Read','Try','Check','Connect'],sections='Inside the lesson',lead='Follow the sections in order or open the one you need. Examples and feedback stay beside the content.',next='Continue to the next section',back='Back to the lesson outline',editorial='Method and updates',label='Lesson outline'),
 'es':dict(start='Iniciar la lección',practice='Ir a la práctica',outcome='Al terminar sabrás',steps=['Lee','Prueba','Verifica','Conecta'],sections='Dentro de la lección',lead='Sigue las secciones en orden o abre la que necesites. Ejemplos y correcciones permanecen junto al contenido.',next='Sigue a la próxima sección',back='Volver al índice de la lección',editorial='Método y actualización',label='Índice de la lección'),
}
def e(s):return escape(str(s),quote=True)
def text(s):return unescape(re.sub('<[^>]+>','',s)).strip()
def targets(lang):return [r for r in inventory(lang) if (r['level']=='base' and r['kind_key']=='lesson') or r['id']=='technical-prompts']
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def tone(title):
 value=unicodedata.normalize('NFKD',title).encode('ascii','ignore').decode().lower()
 if re.search(r'fonti|sources|riferiment|reference|fuentes|tracciabil',value):return 'reference'
 if re.search(r'quiz|verific|rubric|assessment|evaluacion|limiti|limits|limites',value):return 'check'
 if re.search(r'attivit|activit|actividad|practic|eserciz|exercis|ejercicio|esempio|example|ejemplo',value):return 'practice'
 return 'reading'
def parts(article):
 headings=list(re.finditer(r'<h2\b([^>]*)>(.*?)</h2>',article,re.S))
 if not headings:raise ValueError('Expected lesson sections')
 result=[]
 for i,m in enumerate(headings):
  oldid=re.search(r'\bid="([^"]+)"',m.group(1));key=oldid.group(1) if oldid else f'fd-section-{i+1}'
  result.append((key,m.group(0),text(m.group(2)),article[m.end():headings[i+1].start() if i+1<len(headings) else len(article)]))
 return article[:headings[0].start()],result

# Original source positions are deliberately retained for content integrity.
# Each profile partitions the original sections exactly once.
GROUPS={
 "intro":((6,),(7,),(1,2,3,4,5),(8,),(9,10,11,12,13)),
 "intro-localized":((6,),(7,),(1,2,3,4,5),(8,),(9,10,11,12)),
 "prompt-primer":((),(3,),(1,2),(4,),(5,6)),
 "technical-prompts":((5,),(3,),(1,2,4,8),(6,9),(10,11,7)),
 "default":((7,),(3,),(1,2),(4,),(5,6,8,9)),
}
PED_COPY={
 "it":dict(labels=["Perimetro e limiti","Caso applicativo","Metodo e letture","Metti in pratica","Verifica e continuità"],scope="Lezione aperta, senza certificazione accreditata. Usa esempi fittizi o non riservati. Non è previsto un archivio degli elaborati per questa lezione.",artifact="Evidenza da produrre",check="Prima di proseguire, confronta il tuo lavoro con la correzione o i criteri disponibili.",original="Sezione originale"),
 "en":dict(labels=["Scope and limitations","Applied case","Method and readings","Put it into practice","Review and next steps"],scope="Open lesson, no accredited certification. Use fictional or non-confidential examples. This lesson does not provide an archive of your work.",artifact="Evidence to produce",check="Before continuing, compare your work with the available feedback or criteria.",original="Original section"),
 "es":dict(labels=["Alcance y límites","Caso aplicado","Método y lecturas","Ponlo en práctica","Revisión y continuidad"],scope="Lección abierta, sin certificación acreditada. Usa ejemplos ficticios o no confidenciales. Esta lección no ofrece un archivo de tus trabajos.",artifact="Evidencia que debes elaborar",check="Antes de continuar, compara tu trabajo con la corrección o los criterios disponibles.",original="Sección original"),
}
ARTIFACTS={
 "intro":("Classificazione motivata dei casi: IA, generazione o automazione.","Reasoned classification of cases: AI, generation or automation.","Clasificación razonada de casos: IA, generación o automatización."),
 "model":("Spiegazione del comportamento del modello e di un limite.","Explanation of model behaviour and one limitation.","Explicación del comportamiento del modelo y un límite."),
 "prompt":("Prompt con obiettivo, materiali, formato e criteri di verifica.","Prompt with a goal, materials, format and review criteria.","Prompt con objetivo, materiales, formato y criterios de revisión."),
 "checking":("Nota di verifica: affermazione, fonte e incertezza.","Verification note: claim, source and uncertainty.","Nota de verificación: afirmación, fuente e incertidumbre."),
 "workflow":("Schema del flusso con checkpoint, responsabilità e prove.","Workflow outline with checkpoints, responsibilities and evidence.","Esquema de flujo con controles, responsabilidades y pruebas."),
 "society":("Nota ragionata su un compito, beneficio, rischio e misura.","Reasoned note on a task, benefit, risk and measure.","Nota razonada sobre una tarea, beneficio, riesgo y medida."),
 "technical-prompts":("Prompt e contratto JSON Schema; registro dei quattro test con input, esito effettivo e correzione. Esegui i test nel tuo ambiente, non in questa pagina.","Prompt and JSON Schema contract; record the four tests with input, actual result and correction. Run the tests in your own environment, not on this page.","Prompt y contrato JSON Schema; registro de cuatro pruebas con entrada, resultado real y corrección. Ejecuta las pruebas en tu entorno, no en esta página."),
 "prompt-primer":("Prompt rivisto; controlla i cinque elementi prima di usarlo.","Revised prompt; check the five elements before using it.","Prompt revisado; comprueba los cinco elementos antes de usarlo."),
}
def convert(doc,lang,row):
 if MARKER in doc:return doc
 u=COPY[lang];a=re.search(r'<article class="article(?: technical-article)?">(.*?)</article>',doc,re.S)
 if not a:raise ValueError('Missing source article '+row['route'])
 raw=a.group(1);prefix,sections=parts(raw);main=re.search(r'<main\b[^>]*>',doc);layout=doc.rfind('<div class="article-layout">',main.end(),a.start())
 wrapped=layout>=0
 if not wrapped:layout=a.start()
 leading=doc[main.end():layout]
 def take(pattern,required=True):
  nonlocal leading
  match=re.search(pattern,leading,re.S)
  if not match:
   if required:raise ValueError('Incomplete lesson header: '+row['route'])
   return ''
  leading=leading[:match.start()]+leading[match.end():];return match.group(0)
 crumbs=take(r'<nav class="crumbs".*?</nav>');eyebrow=take(r'<span class="eyebrow">.*?</span>');h1=take(r'<h1\b[^>]*>.*?</h1>');intro=take(r'<p class="page-intro">.*?</p>');meta=take(r'<div class="meta">.*?</div>',False);note=take(r'<(div|section) class="callout">.*?</\1>',False)
 if leading.strip():raise ValueError('Unclassified header content '+row['route'])
 practice=next((key for key,_,title,_ in sections if re.search(r'attivit|activit|actividad|practic|práctic',title,re.I)),None)
 actions=f'<a class="dc-button" href="#fd-path">{e(u["start"])}</a>'+(f'<a href="#{e(practice)}">{e(u["practice"])}</a>' if practice else '')
 hero=f'<section class="dc-hero fd-hero" data-ma-pedagogy-block="orientation"><div class="dc-hero-grid"><div>{eyebrow}{h1}{intro}<div class="dc-actions">{actions}</div></div><figure class="dc-flow"><figcaption>{e(u["outcome"])}: {e(row["outcome"][0].lower()+row["outcome"][1:])}</figcaption><ol>'+''.join('<li>'+e(x)+'</li>' for x in u['steps'])+'</ol></figure></div></section>'
 editorial=f'<details class="fd-editorial"><summary>{e(u["editorial"])}</summary>{meta}{note}</details>' if meta or note else ''
 plan=GROUPS.get('intro-localized' if row['id']=='intro' and lang!='it' else row['id'],GROUPS['default']);c=PED_COPY[lang]
 if sorted(n for group in plan for n in group)!=list(range(1,len(sections)+1)):raise ValueError('Unmapped original section: '+row['route'])
 ordered=[n for group in plan for n in group]
 toc='<nav class="dc-toc fd-toc" aria-label="'+e(u['label'])+'">'+''.join(f'<a href="#{e(sections[n-1][0])}" data-fd-tone="{tone(sections[n-1][2])}">{e(sections[n-1][2])}</a>' for n in ordered)+'</nav>'
 readings='<!--fd-prefix-start-->'+prefix+'<!--fd-prefix-end-->'
 for role_index,(role,numbers) in enumerate(zip(('transparency','case','sequence','practice','closure'),plan)):
  readings+=f'<section class="fd-pedagogy-group" data-ma-pedagogy-block="{role}"><h2 class="fd-phase-title">{role_index+1:02} · {e(c["labels"][role_index])}</h2>'
  if role=='transparency':
   scope=c["scope"] if row["id"]!="technical-prompts" else {
    "it":"Laboratorio tecnico aperto, caso simulato, senza certificazione accreditata. Usa dati fittizi o non riservati. I test sono istruzioni da eseguire nel tuo ambiente; la pagina non certifica esecuzioni e non salva il lavoro.",
    "en":"Open technical laboratory, simulated case, no accredited certification. Use fictional or non-confidential data. The tests are instructions to run in your own environment; this page neither certifies execution nor stores your work.",
    "es":"Laboratorio técnico abierto, caso simulado, sin certificación acreditada. Usa datos ficticios o no confidenciales. Las pruebas son instrucciones para tu entorno; la página no certifica ejecuciones ni guarda tu trabajo."}[lang]
   readings+=f'<p class="dc-note">{e(scope)}</p>{editorial}'
  if role=='practice':readings+=f'<p class="dc-note"><strong>{e(c["artifact"])}:</strong> {e(ARTIFACTS[row["id"]][("it","en","es").index(lang)])}</p>'
  if role=='closure':readings+=f'<p>{e(c["check"])}</p>'
  for n in numbers:
   key,heading,title,body=sections[n-1]
   pos=ordered.index(n)
   following=f'<a class="fd-next" href="#{e(sections[ordered[pos+1]-1][0])}">{e(u["next"])}</a>' if pos+1<len(ordered) else f'<a class="fd-next" href="#fd-path">{e(u["back"])}</a>'
   unit_id='' if re.search(r'\bid=',heading) else f' id="{e(key)}"'
   readings+=f'<details class="dc-unit fd-unit" data-fd-source-order="{n}" data-fd-tone="{tone(title)}"'+unit_id+(' open' if pos==0 else '')+f'><summary>{heading}</summary><div class="dc-reading fd-reading"><!--fd-source-start-->{body}<!--fd-source-end-->{following}</div></details>'
  readings+='</section>'
 article_class="article fd-curriculum"+(" technical-article" if row["id"]=="technical-prompts" else "")
 replacement=f'{crumbs}{hero}<section id="fd-path" class="fd-outline"><h2>{e(u["sections"])}</h2><p>{e(u["lead"])}</p>{toc}</section><div class="article-layout fd-layout"><article class="{article_class}" data-fd-source-sha256="{digest(raw)}">{readings}</article>'
 # Remove only the obsolete duplicate TOC; retain the article-layout closing div.
 oldtoc=re.match(r'<aside class="table-of-contents">.*?</aside>',doc[a.end():],re.S)
 if wrapped and not oldtoc:raise ValueError('Expected original lesson outline')
 doc=doc[:main.end()]+replacement+('' if wrapped else '</div>')+doc[a.end()+(oldtoc.end() if oldtoc else 0):]
 doc=re.sub(r'<body\b', '<body '+MARKER,doc,count=1)
 assets=f'<link rel="stylesheet" href="{BASE}assets/document-literacy/course.css" data-fd-shared="1"><link rel="stylesheet" href="{BASE}assets/foundation-format.css"><script defer src="{BASE}assets/foundation-format.js"></script>'
 return doc.replace('</head>',assets+'</head>',1)

class Inspect(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.h1=0
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id' in d:self.ids.append(d['id'])
  if tag=='h1':self.h1+=1

def verify(site):
 total=0
 for lang in COPY:
  for row in targets(lang):
   doc=(site/row['route']/'index.html').read_text();assert doc.count(MARKER)==1
   source=re.search(r'<article class="article fd-curriculum(?: technical-article)?" data-fd-source-sha256="([a-f0-9]+)">(.*?)</article>',doc,re.S);assert source
   sections=re.findall(r'<details class="dc-unit fd-unit" data-fd-source-order="(\d+)"[^>]*><summary>(?:<span>\d+</span>)?(<h2\b.*?</h2>)</summary><div class="dc-reading fd-reading"><!--fd-source-start-->(.*?)<!--fd-source-end-->',source.group(2),re.S)
   assert sorted(int(n) for n,_,_ in sections)==list(range(1,len(sections)+1))
   prefix=re.search(r'<!--fd-prefix-start-->(.*?)<!--fd-prefix-end-->',source.group(2),re.S)
   assert sections and digest((prefix.group(1) if prefix else '')+''.join(a+b for _,a,b in sorted(sections,key=lambda x:int(x[0]))))==source.group(1),'Source content changed: '+row['route']
   p=Inspect();p.feed(doc);assert p.h1==1 and len(p.ids)==len(set(p.ids))
   assert 'class="rail" id="rail"' in doc  # Menu reconciliation runs after this formatter.
   assert 'data-document-course=' not in re.search(r'<body[^>]*>',doc).group(0),'Do not disable the portal mobile navigation'
   assert len(re.findall('class="dc-unit fd-unit"',doc))==len(sections)
   assert re.findall(r'data-ma-pedagogy-block="([^"]+)"',doc)==['orientation','transparency','case','sequence','practice','closure']
   total+=1
 for name in ASSETS:assert (site/'assets'/name).read_bytes()==(ROOT/name).read_bytes()
 print(f'PASS foundation format: {total} lessons/labs, verbatim content digests, original anchors, common Academy components and native navigation')
def publish(site):
 for name in ASSETS:shutil.copyfile(ROOT/name,site/'assets'/name)
 for lang in COPY:
  for row in targets(lang):
   p=site/row['route']/'index.html';p.write_text(convert(p.read_text(),lang,row))
 verify(site)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--site',required=True,type=Path);p.add_argument('--verify-only',action='store_true');a=p.parse_args();verify(a.site) if a.verify_only else publish(a.site)
