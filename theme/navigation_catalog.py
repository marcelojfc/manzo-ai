"""One public navigation inventory, rendered statically and reused by the mobile drawer."""
from html import escape
from urllib.parse import urlsplit
from academy_catalog import foundational_route, inventory

BASE='/manzo-ai/'
LABELS={
 'it':('Tutti i contenuti','Home','Impara','Pratica','Risorse','Il progetto'),
 'en':('All learning resources','Home','Learn','Practise','Resources','The project'),
 'es':('Todos los contenidos','Inicio','Aprende','Practica','Recursos','El proyecto'),
}
ENTRIES=(
 ('academy',2,('Catalogo completo (25)','Full catalogue (25)','Catálogo completo (25)'),('academy/','academy/','academia/')),
 ('beginner',2,('Parti da zero (5 lezioni)','Start from zero (5 lessons)','Desde cero (5 lecciones)'),None),
 ('glossary',2,('Glossario essenziale','Essential glossary','Glosario esencial'),('vocabolario/','glossary/','glosario/')),
 ('skills',3,('Da prompt a Skill','From prompt to skill','De prompt a skill'),('formazione/prompt-vs-skill/','learning/prompt-vs-skill/','formacion/prompt-vs-skill/')),
 ('technical',3,('Lab Output & JSON','Output & JSON lab','Lab Output y JSON'),('prompt-mastery/laboratorio-tecnico/','prompt-mastery/technical-lab/','prompt-mastery/laboratorio-tecnico/')),
 ('exercises',3,('Palestra prompt','Prompt practice','Práctica de prompts'),('laboratorio/','lab/','laboratorio/')),
 ('critical',3,('Allenamento anti-errore','Error-checking practice','Práctica contra errores'),('pensiero-critico/','critical-thinking/','pensamiento-critico/')),
 ('materials',4,('Kit e schede scaricabili','Downloadable kits and sheets','Kits y fichas descargables'),('risorse/','resources/','recursos/')),
 ('media',4,('Slide e video','Slides and videos','Diapositivas y vídeos'),('video-e-slide/','videos-and-slides/','videos-y-diapositivas/')),
 ('research',4,('Ricerca ACR (Analisi critica)','ACR research (critical analysis)','Investigación ACR (análisis crítico)'),('ricerca/acr/','research/acr/','investigacion/acr/')),
 ('method',5,('Metodo editoriale','Editorial method','Método editorial'),('metodo/','method/','metodo/')),
 ('sources',5,('Fonti','Sources','Fuentes'),('fonti/','sources/','fuentes/')),
 ('about',5,('Chi siamo','About us','Quiénes somos'),('chi-siamo/','about/','quienes-somos/')),
)
ICONS={
 'home':'<path d="m3 11 9-8 9 8M5 10v11h14V10M10 21v-7h4v7"/>',
 'academy':'<path d="m2 8 10-5 10 5-10 5zM6 10v7c4 3 8 3 12 0v-7M22 8v9"/>',
 'beginner':'<path d="M5 20V4m0 1h13l-3 4 3 4H5"/>',
 'glossary':'<path d="M4 4h13a3 3 0 0 1 3 3v14H7a3 3 0 0 0-3 2zM4 4v17"/>',
 'skills':'<path d="M5 5h14M5 11h10M5 17h8m3-2 3 3 4-5"/>',
 'technical':'<path d="m8 6-6 6 6 6m8-12 6 6-6 6M14 3l-4 18"/>',
 'exercises':'<path d="M8 3h8M10 3v7L4 20h16l-6-10V3M7 15h10"/>',
 'critical':'<circle cx="11" cy="11" r="7"/><path d="m16 16 6 6M8 11l2 2 4-5"/>',
 'materials':'<path d="M5 3h10l4 4v14H5zM15 3v5h5M8 12h8M8 16h6"/>',
 'media':'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m10 8 6 4-6 4z"/>',
 'research':'<circle cx="8" cy="8" r="4"/><circle cx="17" cy="17" r="4"/><path d="m11 11 3 3M17 3v5M3 17h5"/>',
 'method':'<path d="M7 5h14M7 12h14M7 19h14M2 5h1M2 12h1M2 19h1"/>',
 'sources':'<path d="M10 14a5 5 0 0 0 7 0l4-4a5 5 0 0 0-7-7l-2 2M14 10a5 5 0 0 0-7 0l-4 4a5 5 0 0 0 7 7l2-2"/>',
 'about':'<circle cx="12" cy="7" r="4"/><path d="M4 22v-3a8 8 0 0 1 16 0v3"/>',
}

def entries(locale):
 i=('it','en','es').index(locale)
 return [dict(id='home',group=1,label=LABELS[locale][1],href=BASE+locale+'/')]+[
  dict(id=key,group=group,label=labels[i].replace('(25)',f'({len(inventory(locale))})') if key=='academy' else labels[i],href=foundational_route(locale) if routes is None else BASE+locale+'/'+routes[i])
  for key,group,labels,routes in ENTRIES]

def current_entry(locale,path):
 rows=entries(locale)
 exact=next((r for r in rows if urlsplit(r['href']).path==path),None)
 if exact:return exact['id'],'page'
 parents=[r for r in rows if r['id'] not in ('home','beginner') and path.startswith(urlsplit(r['href']).path)]
 if parents:return max(parents,key=lambda r:len(r['href']))['id'],'location'
 if any('/'+part+'/' in path for part in ('impara','learn','aprende','formazione','learning','formacion')):return 'academy','location'
 if '/slides/' in path or '/diapositivas/' in path:return 'media','location'
 return None,None

def render(locale,path):
 selected,state=current_entry(locale,path)
 def link(row):
  active=f' aria-current="{state}"' if row['id']==selected else ''
  return f'<a class="nav-link" data-ma-nav-id="{row["id"]}" href="{escape(row["href"],quote=True)}"{active}><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[row["id"]]}</svg><span>{escape(row["label"])}</span></a>'
 rows=entries(locale)
 content=link(rows[0])
 for group in range(2,6):
  links=''.join(link(r) for r in rows if r['group']==group)
  title=escape(LABELS[locale][group])
  if path==BASE+locale+'/':
   content+='<details class="nav-group ma-home-nav-group"'+(' open' if group==2 else '')+'><summary class="nav-title">'+title+'</summary>'+links+'</details>'
  else:content+='<div class="nav-group"><div class="nav-title">'+title+'</div>'+links+'</div>'
 return '<nav data-ma-site-nav="v1" aria-label="'+escape(LABELS[locale][0])+'">'+content+'</nav>'
