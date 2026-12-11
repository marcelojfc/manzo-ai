"""PA03 F7: native Italian course and five modules; companion editions unchanged."""
import argparse,json,re,shutil
from html import escape
from pathlib import Path
from pedagogical_structure import BLOCKS

ROOT=Path(__file__).resolve().parents[1]
ROUTE="it/formazione/ia-per-la-didattica"
BASE="/manzo-ai/"
COURSE=ROOT/"editorial/learning/ai-teaching-lab/it/course.json"

def e(s):return escape(str(s),quote=True)
def once(doc,old,new):
    if doc.count(old)!=1:raise RuntimeError("F7 anchor drift: "+old)
    return doc.replace(old,new,1)
def mark(doc,tag,role):
    return once(doc,tag,tag[:-1]+' data-ma-pedagogy-block="'+role+'">')
def section(role,title,body,wrap=""):
    return f'<section class="pa-teaching {wrap}" data-ma-pedagogy-block="{role}"><h2>{e(title)}</h2>{body}</section>'
def hub(doc,c):
    doc=mark(doc,'<section class="hero wrap">',"orientation")
    start='<section class="wrap atl-course-presentation" id="presentazione-corso" aria-labelledby="atl-intro-title">'
    scope=section("transparency","Perimetro del percorso",'<p>Corso aperto in italiano, non accreditato: cinque moduli, 20 ore progettate, durata non validata. Nessun dato personale di studenti nei laboratori. Le verifiche formative del corso non salvano progressi; gli strumenti di produzione hanno funzioni locali proprie.</p><p>In inglese e spagnolo sono disponibili letture complementari e slide testuali, non il corso integrale. <a lang="en" href="'+BASE+'en/learning/ai-teaching-lab-reading/">English readings</a> · <a lang="es" href="'+BASE+'es/formacion/ai-teaching-lab-lecturas/">Lecturas en español</a></p>',"wrap")
    case=section("case","Una situazione professionale da risolvere",'<p>'+e(c["modules"][0]["question"])+'</p><p>Progetta un’unità di apprendimento con materiali verificabili, inclusivi e con supervisione umana.</p>',"wrap")
    doc=once(doc,start,scope+case+start)
    studio='<section class="wrap studio-landing-entry" id="studio-multimediale" aria-labelledby="studio-entry-title">'
    items=[]
    for i,m in enumerate(c["modules"],1):
        items.append(f'<li><h3><a href="{BASE}{ROUTE}/modulo-{i:02}/">{i:02} · {e(m["title"])}</a></h3><p><strong>Obiettivo:</strong> {e(m["outcomes"][0])}</p><p><strong>Elaborato:</strong> {e(m["artifact"])}</p><p>4 ore progettate · 2 laboratori</p></li>')
    seq=section("sequence","Cinque moduli, cinque elaborati",'<ol class="pa-teaching-map">'+''.join(items)+'</ol>',"wrap")
    doc=once(doc,studio,seq+studio[:-1]+' data-ma-pedagogy-block="practice">')
    rub=c["assessment"]
    criteria=''.join(f'<li>{e(r["criterion"])}: {r["points"]} punti</li>' for r in rub["rubric"])
    stops=''.join('<li>'+e(x)+'</li>' for x in rub["critical_fail"])
    close=section("closure","Progetto finale e revisione umana",'<p>Riunisci i cinque elaborati nel progetto D+: unità di apprendimento, prove, revisioni e decisione motivata go/no-go. Conserva i file esportati dagli strumenti e documenta ciò che hai effettivamente verificato.</p><h3>Rubrica proposta · 100 punti</h3><ul>'+criteria+'</ul><p>Soglia proposta: '+str(rub["passing_score_proposed"])+'/100, subordinata alla revisione umana e all’assenza di condizioni di esclusione. Non è un voto assegnato automaticamente.</p><h3>Condizioni di esclusione</h3><ul>'+stops+'</ul><p>Non sono disponibili certificati né persistenza dei voti. <a href="'+BASE+ROUTE+'/modulo-05/">Vai al modulo finale</a> · <a href="'+BASE+ROUTE+'/laboratorio-multimediale/">Apri il laboratorio</a></p>',"wrap")
    glossary='<section id="atl-final-glossary"'
    doc=once(doc,glossary,close+glossary)
    return doc
def module(doc,m,i):
    doc=mark(doc,'<div class="atl-lesson-hero">',"orientation")
    alert='<p class="atl-alert">'
    doc=mark(doc,alert,"transparency")
    reading='<h2 id="lettura-di-approfondimento-una-storia-che-continua">'
    practice='<h2 id="laboratori-da-svolgere-personalmente">'
    case=section("case","Problema didattico",'<p>'+e(m["question"])+'</p>')
    goals='<ul>'+''.join('<li>'+e(x)+'</li>' for x in m["outcomes"])+'</ul>'
    doc=once(doc,reading,case+section("sequence","Obiettivi osservabili",goals)+reading)
    doc=mark(doc,practice,"practice")
    nav='<nav class="atl-bottom-nav" aria-label="Continua il percorso">'
    close=section("closure","Elaborato e passaggio successivo",'<p><strong>Consegna:</strong> '+e(m["artifact"])+'</p><p>Confronta l’elaborato con gli obiettivi e le verifiche di questo modulo. Registra le prove effettive e le revisioni necessarie; le risposte formative non costituiscono un voto o una certificazione.</p><p><a href="'+BASE+ROUTE+'/#experience">Accedi alle attività interattive del corso</a></p>')
    return once(doc,nav,close+nav)
def run(site,verify=False):
    c=json.loads(COURSE.read_text(encoding="utf-8"))
    if len(c["modules"])!=5 or sum(r["points"] for r in c["assessment"]["rubric"])!=100:raise RuntimeError("F7 source contract")
    pages=[(site/ROUTE/"index.html",None)]+[(site/ROUTE/f"modulo-{i:02}"/"index.html",m) for i,m in enumerate(c["modules"],1)]
    for i,(p,m) in enumerate(pages):
        doc=p.read_text(encoding="utf-8")
        if not verify:
            doc=hub(doc,c) if m is None else module(doc,m,i)
            doc=once(doc,"</head>",'<link rel="stylesheet" href="'+BASE+'assets/pa03-teaching.css"></head>')
            p.write_text(doc,encoding="utf-8")
        if tuple(re.findall(r'data-ma-pedagogy-block="([^"]+)"',doc))!=BLOCKS:raise RuntimeError("F7 six-block drift "+str(p))
        if m is not None and e(m["artifact"]) not in doc:raise RuntimeError("F7 missing artifact "+str(p))
    if not verify:shutil.copyfile(ROOT/"theme/pa03-teaching.css",site/"assets/pa03-teaching.css")
    print("PASS PA03 F7 structural: Italian hub, 5 modules, 5 source-derived artifacts, 100-point proposed rubric; companions unchanged")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--site",type=Path,required=True);p.add_argument("--verify-only",action="store_true");a=p.parse_args();run(a.site,a.verify_only)
