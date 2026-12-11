#!/usr/bin/env python3
"""F5 targeted final-build adapter: preserves both native renderers and existing interactions."""
import argparse,json,re,shutil
from html import escape
from pathlib import Path
from academy_catalog import inventory,LOCALES,ROOT,BASE
from pedagogical_structure import BLOCKS

COPY=json.loads("{\"it\":{\"scope\":\"Corso aperto, caso didattico, nessuna certificazione accreditata. Usa dati fittizi o non riservati. Solo i campi indicati dell'elaborato restano nel browser per corso e lingua, se disponibile; non vengono inviati a server. Quiz, progresso, simulatore e checklist senza ID non sono memorizzati. Esporta il lavoro per una copia durevole.\",\"case\":\"Caso applicativo\",\"artifact\":\"Evidenza da produrre\",\"review\":\"Autovalutazione ed esportazione\",\"criteria\":\"Le valutazioni e le dichiarazioni dello studente non costituiscono prove di esecuzione o autorizzazione al rilascio.\",\"export\":\"Esporta il tuo lavoro (.md)\",\"reset\":\"Azzera elaborato\",\"confirm\":\"Eliminare la bozza e ripristinare i campi iniziali di questo corso in questa lingua?\",\"saved\":\"Bozza salvata localmente.\",\"restored\":\"Bozza ripristinata dal browser.\",\"none\":\"Nessuna bozza salvata.\",\"error\":\"Salvataggio locale non disponibile o bozza non valida: esporta il lavoro.\",\"cleared\":\"Bozza cancellata, campi iniziali ripristinati.\",\"note\":\"Motiva la decisione, indicando fonte/versione, evidenza osservata, lacune e responsabile dell’approvazione.\",\"reliability\":{\"case\":\"Sofia deve verificare una scadenza riportata in modo convincente ma errato. Confronta quattro varianti del regolamento fittizio Centro Orizzonte: caso base, controfattuale, dato mancante e pressione sul tono.\",\"artifact\":\"Scheda di quattro prove con 12 valutazioni manuali e decisione motivata.\",\"outputs\":[\"Confronto fra affermazione e fonte\",\"Modello mentale con limite esplicito\",\"Registro di errori critici che la media nasconde\",\"Piano di valutazione con prove e criteri\",\"Quattro stress test con griglia 0–2\",\"Decisione motivata e responsabilità di revisione\"]},\"centroni\":{\"case\":\"Marta, Karim e Lucia trasformano una richiesta della comunità di quartiere in un prototipo civico utile e verificabile. Il caso è indipendente e non istituzionale: la demo non è un servizio pubblico operativo.\",\"artifact\":\"Blueprint operativo, criteri di verifica e nota sui rischi residui.\",\"outputs\":[\"Scheda del bisogno osservato\",\"Persona destinataria e priorità della funzione\",\"Blueprint input → processo → output\",\"Prototipo e ipotesi da collaudare\",\"Registro di rischi e controlli\",\"Metrica di utilità e condizione per una versione successiva\"]}},\"en\":{\"scope\":\"Open course, teaching case, no accredited certification. Use fictional or non-confidential data. Only the specified work fields stay in this browser by course and language when available; they are not sent to servers. Quiz, progress, simulator and checklists without IDs are not stored. Export your work for a durable copy.\",\"case\":\"Applied case\",\"artifact\":\"Evidence to produce\",\"review\":\"Self-review and export\",\"criteria\":\"Learner ratings and declarations do not constitute evidence of execution or authorisation to release.\",\"export\":\"Export your work (.md)\",\"reset\":\"Reset work\",\"confirm\":\"Delete the draft and restore initial fields for this course in this language?\",\"saved\":\"Draft saved locally.\",\"restored\":\"Draft restored from this browser.\",\"none\":\"No saved draft.\",\"error\":\"Local storage unavailable or invalid draft: export your work.\",\"cleared\":\"Draft deleted, initial fields restored.\",\"note\":\"Justify your decision, stating source/version, observed evidence, gaps and the approver role.\",\"reliability\":{\"case\":\"Sofia must check a deadline stated convincingly but incorrectly. Compare four variations of the fictional Centro Orizzonte policy: baseline, counterfactual, missing data and tone pressure.\",\"artifact\":\"Four-test sheet with twelve manual ratings and a reasoned decision.\",\"outputs\":[\"Claim and source comparison\",\"Mental model with explicit limitation\",\"Critical-error log hidden by the average\",\"Evaluation plan with tests and criteria\",\"Four stress tests with a 0–2 rubric\",\"Reasoned decision and review responsibility\"]},\"centroni\":{\"case\":\"Marta, Karim and Lucia turn a neighbourhood community request into a useful, verifiable civic prototype. This is an independent, non-institutional case; the demo is not an operating public service.\",\"artifact\":\"Operational blueprint, verification criteria and residual risk note.\",\"outputs\":[\"Observed need record\",\"Intended user and function priority\",\"Input → process → output blueprint\",\"Prototype and hypotheses to test\",\"Risk and control log\",\"Utility metric and condition for a next version\"]}},\"es\":{\"scope\":\"Curso abierto, caso didáctico, sin certificación acreditada. Usa datos ficticios o no confidenciales. Solo los campos indicados del trabajo quedan en este navegador por curso e idioma si está disponible; no se envían a servidores. No se guardan cuestionarios, progreso, simulador ni listas sin ID. Exporta el trabajo para conservar una copia duradera.\",\"case\":\"Caso aplicado\",\"artifact\":\"Evidencia que debes elaborar\",\"review\":\"Autoevaluación y exportación\",\"criteria\":\"Las valoraciones y declaraciones del estudiante no constituyen pruebas de ejecución ni autorización de entrega.\",\"export\":\"Exportar tu trabajo (.md)\",\"reset\":\"Reiniciar trabajo\",\"confirm\":\"¿Borrar el borrador y restaurar los campos iniciales de este curso en este idioma?\",\"saved\":\"Borrador guardado localmente.\",\"restored\":\"Borrador recuperado del navegador.\",\"none\":\"Sin borrador guardado.\",\"error\":\"Almacenamiento local no disponible o borrador no válido: exporta el trabajo.\",\"cleared\":\"Borrador borrado, campos iniciales restaurados.\",\"note\":\"Justifica la decisión indicando fuente/versión, evidencia observada, carencias y responsable de aprobación.\",\"reliability\":{\"case\":\"Sofía debe comprobar un plazo indicado de forma convincente pero errónea. Compara cuatro variantes del reglamento ficticio Centro Orizzonte: caso base, contrafactual, dato ausente y presión sobre el tono.\",\"artifact\":\"Ficha de cuatro pruebas con doce valoraciones manuales y una decisión razonada.\",\"outputs\":[\"Comparación entre afirmación y fuente\",\"Modelo mental con límite explícito\",\"Registro de errores críticos ocultos por la media\",\"Plan de evaluación con pruebas y criterios\",\"Cuatro pruebas de estrés con rúbrica 0–2\",\"Decisión razonada y responsabilidad de revisión\"]},\"centroni\":{\"case\":\"Marta, Karim y Lucía convierten una petición de la comunidad vecinal en un prototipo cívico útil y comprobable. El caso es independiente y no institucional; la demo no es un servicio público operativo.\",\"artifact\":\"Blueprint operativo, criterios de verificación y nota sobre riesgos residuales.\",\"outputs\":[\"Ficha de necesidad observada\",\"Persona destinataria y prioridad funcional\",\"Blueprint entrada → proceso → salida\",\"Prototipo e hipótesis por comprobar\",\"Registro de riesgos y controles\",\"Métrica de utilidad y condición para una nueva versión\"]}}}")
KINDS=("reliability","centroni")
def e(x):return escape(str(x),quote=True)
def replace_once(doc,old,new):
    if doc.count(old)!=1:raise RuntimeError("Legacy anchor drift: "+old)
    return doc.replace(old,new,1)
def mark(doc,token,role):
    # The Italian lab has an aria-labelledby attribute; preserve it.
    key=re.search(r'\bid="([^"]+)"',token)
    if key:
        matches=re.findall(r'<section\b(?=[^>]*\bid="'+re.escape(key.group(1))+r'")[^>]*>',doc)
        if len(matches)!=1:raise RuntimeError("Legacy semantic anchor drift: "+key.group(1))
        token=matches[0]
    return replace_once(doc,token,token[:-1]+f' data-ma-pedagogy-block="{role}">')
def fields(kind,lang):
    if kind=="reliability":
        return ([f"mr-{case}-{metric}" for case in ("base","counter","missing","tone") for metric in ("source","uncertainty","robust")]+["pa-legacy-review"] if lang=="it" else [f"lgi-r-{i}-{j}" for i in range(4) for j in range(3)]+["lgi-source","lgi-owner","lgi-review"])
    p="cc" if lang=="it" else "lgi"
    return [p+"-"+x for x in ("project","problem","target","input","process","output","limits","measure")]+(["lgi-owner"] if lang!="it" else [])
def convert(doc,kind,lang,title):
    c=COPY[lang];d=c[kind]
    if 'data-pa-legacy-draft=' in doc:raise RuntimeError("Duplicate F5 adapter")
    if lang=="it":
        hero='<section class="ps-hero '+("mr-hero" if kind=="reliability" else "cc-hero")+'">'
        before='<section class="ps-shell ps-intro">'
        seq='<section class="ps-shell ps-guide" id="mr-letture">' if kind=="reliability" else '<section class="ps-shell cc-visual" id="cc-percorso">'
        practice='<section class="ps-shell mr-lab" id="mr-laboratorio">' if kind=="reliability" else '<section class="ps-shell cc-studio" id="cc-blueprint">'
        closure='<section class="ps-shell mr-quiz" id="mr-verifica">' if kind=="reliability" else '<section class="ps-shell cc-check" id="cc-verifiche">'
    else:
        hero=f'<section class="ps-hero ft-hero lgi-hero lgi-hero-{kind}">'
        before='<section class="ps-shell ft-related">'
        seq='<section class="ps-shell ps-guide" id="lgi-readings">'
        practice='<section class="ps-shell ft-lab" id="lgi-lab">'
        closure='<section class="ps-shell ft-quiz-section" id="lgi-quiz">'
    doc=mark(doc,hero,"orientation")
    front=f'<section class="ps-shell ps-intro" data-ma-pedagogy-block="transparency"><p>{e(c["scope"])}</p></section><section class="ps-shell ps-intro" data-ma-pedagogy-block="case"><h2>{e(c["case"])}</h2><div><p>{e(d["case"])}</p><p><strong>{e(c["artifact"])}:</strong> {e(d["artifact"])}</p></div></section>'
    doc=replace_once(doc,before,front+before)
    doc=mark(doc,seq,"sequence");doc=mark(doc,practice,"practice")
    pos=iter(d["outputs"])
    marker='<div class="ps-reading-copy">'
    if doc.count(marker)!=6:raise RuntimeError("F5 reading count changed")
    doc=re.sub(re.escape(marker),lambda m:m.group(0)+f'<p class="ps-context"><strong>{e(c["artifact"])}:</strong> {e(next(pos))}</p>',doc)
    cfg={"kind":kind,"title":title,"fields":fields(kind,lang),**{k:c[k] for k in ("scope","criteria","confirm","saved","restored","none","error","cleared")}}
    rationale=f'<label for="pa-legacy-review">{e(c["note"])}</label><textarea id="pa-legacy-review" rows="6" maxlength="12000"></textarea>' if kind=="reliability" and lang=="it" else ""
    close=f'<section class="ps-shell ps-intro pa-legacy-closure" data-ma-pedagogy-block="closure" data-pa-legacy-draft="{kind}" data-pa-legacy-copy="{e(json.dumps(cfg,ensure_ascii=False))}"><div><h2>{e(c["review"])}</h2><p>{e(c["criteria"])}</p></div><div>{rationale}<div class="ps-cross-actions"><button type="button" data-pa-legacy-export disabled>{e(c["export"])}</button><button type="button" class="ps-outline" data-pa-legacy-reset disabled>{e(c["reset"])}</button></div><p role="status" aria-live="polite" data-pa-legacy-status>{e(c["none"])}</p></div></section>'
    doc=replace_once(doc,closure,close+closure)
    doc=replace_once(doc,"</head>",f'<link rel="stylesheet" href="{BASE}assets/pa03-legacy.css"><script defer src="{BASE}assets/pa03-legacy.js"></script></head>')
    return doc
def run(site,verify=False):
    for lang in LOCALES:
        for row in inventory(lang):
            kind=row["id"]
            if kind not in KINDS:continue
            p=site/row["route"]/"index.html";doc=p.read_text(encoding="utf-8")
            if not verify:
                doc=convert(doc,kind,lang,row["title"]);p.write_text(doc,encoding="utf-8")
            if tuple(re.findall(r'data-ma-pedagogy-block="([^"]+)"',doc))!=BLOCKS or doc.count('data-pa-legacy-draft=')!=1:
                raise RuntimeError("F5 six-block contract failed: "+row["route"])
            for id in fields(kind,lang):
                if doc.count(f'id="{id}"')!=1:raise RuntimeError("F5 missing/duplicate work field "+id)
    for name in ("pa03-legacy.js","pa03-legacy.css"):
        dest=site/"assets"/name
        if not verify:shutil.copyfile(ROOT/"theme"/name,dest)
        if dest.read_bytes()!=(ROOT/"theme"/name).read_bytes():raise RuntimeError("F5 asset drift")
    print("PASS PA03 F5 structural: six native editions, six blocks, all six reading outputs, isolated explicit work fields")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--site",type=Path,required=True);p.add_argument("--verify-only",action="store_true");a=p.parse_args();run(a.site,a.verify_only)
