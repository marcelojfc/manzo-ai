"""F3 adapter using existing case sources and competency maps, never invents assessment."""
from pathlib import Path
from html import escape
import json
import shutil
ROOT=Path(__file__).resolve().parents[1]
COPY={
"it":{"scope":"Corso aperto, casi simulati, nessuna certificazione accreditata. Usa solo dati fittizi o non riservati. Le annotazioni non vengono inviate a server. Solo le risposte scritte sono salvate automaticamente nel browser, per corso e lingua, se disponibile; quiz, cruciverba e spunte del quality gate non vengono salvati. Esporta il lavoro per una copia durevole.","case":"Mappa dei casi operativi","output":"Evidenza da produrre","review":"Autovalutazione ed esportazione","criteria":["Distingui fatti, inferenze e lacune","Indica la fonte o il test e il risultato effettivo","Motiva la decisione, l'incertezza e il prossimo controllo","Non considerare un quiz o una spunta prova di esecuzione"],"export":"Esporta il tuo lavoro (.md)","clear":"Azzera risposte scritte","confirm":"Eliminare le risposte scritte di questo corso in questa lingua?","saved":"Bozza salvata localmente.","restored":"Bozza ripristinata dal browser.","none":"Nessuna bozza salvata.","error":"Archiviazione locale non disponibile: esporta il lavoro.","cleared":"Risposte scritte azzerate.","label":"Caso","unverified":"Checklist di rilascio: dichiarazioni dello studente, non prove di esecuzione","decision":"Decisione da motivare: procedere, rivedere o fermare in base alle evidenze, non alla sicurezza apparente della risposta."},
"en":{"scope":"Open course, simulated cases, no accredited certification. Use only fictional or non-confidential data. Notes are not sent to servers. Only written responses are automatically saved in this browser by course and language when available; quiz, crossword and quality-gate checks are not saved. Export your work for a durable copy.","case":"Map of applied cases","output":"Evidence to produce","review":"Self-review and export","criteria":["Distinguish facts, inference and gaps","Identify the source or test and actual result","Justify the decision, uncertainty and next check","Do not treat a quiz or checkbox as proof of execution"],"export":"Export your work (.md)","clear":"Reset written responses","confirm":"Delete written responses for this course in this language?","saved":"Draft saved locally.","restored":"Draft restored from this browser.","none":"No saved draft.","error":"Local storage unavailable: export your work.","cleared":"Written responses reset.","label":"Case","unverified":"Release checklist: learner declarations, not proof of execution","decision":"Justify the decision: proceed, revise or stop according to evidence, not the apparent confidence of a response."},
"es":{"scope":"Curso abierto, casos simulados, sin certificación acreditada. Usa datos ficticios o no confidenciales. Las anotaciones no se envían a servidores. Solo las respuestas escritas se guardan automáticamente en este navegador por curso e idioma si está disponible; no se guardan cuestionarios, crucigramas ni casillas de control de calidad. Exporta el trabajo para conservar una copia duradera.","case":"Mapa de casos aplicados","output":"Evidencia que debes elaborar","review":"Autoevaluación y exportación","criteria":["Distingue hechos, inferencias y carencias","Identifica la fuente o prueba y el resultado real","Justifica la decisión, incertidumbre y próxima comprobación","No trates un cuestionario o casilla como prueba de ejecución"],"export":"Exportar tu trabajo (.md)","clear":"Reiniciar respuestas escritas","confirm":"¿Borrar las respuestas escritas de este curso en este idioma?","saved":"Borrador guardado localmente.","restored":"Borrador recuperado del navegador.","none":"Sin borrador guardado.","error":"Almacenamiento local no disponible: exporta el trabajo.","cleared":"Respuestas escritas reiniciadas.","label":"Caso","unverified":"Lista de entrega: declaraciones del estudiante, no pruebas de ejecución","decision":"Justifica la decisión: continuar, revisar o detener según las evidencias, no la confianza aparente de una respuesta."}}
def e(x):return escape(str(x),quote=True)
def cases(raw,kind):
    return [(v[1],v[2],v[3]) if kind=="core" else (v["title"],v["scenario"],v["task"]) for v in raw]
def target(kind,i):
    return ("hx-case-answer-" if kind=="core" else "hc-response-")+str(i)
def intro(lang,kind,raw):
    c=COPY[lang];entries=cases(raw,kind)
    links="".join(f'<li><a href="#{target(kind,i)}">{e(c["label"])} {i:02} · {e(title)}</a></li>' for i,(title,_,_) in enumerate(entries,1))
    first=entries[0]
    return f'<section class="hx-section" data-ma-pedagogy-block="transparency"><div class="hx-wrap"><p class="hx-note">{e(c["scope"])}</p></div></section><section class="hx-section hx-tint" data-ma-pedagogy-block="case"><div class="hx-wrap"><h2>{e(c["case"])}</h2><h3>{e(first[0])}</h3><p>{e(first[1])}</p><p>{e(first[2])}</p><ol>{links}</ol><p>{e(c["decision"])}</p></div></section>'
def output(lang,kind,n,raw):
    c=COPY[lang];source="core-unit-evidence.json" if kind=="core" else "coding-unit-evidence.json"
    unit=json.loads((ROOT/"product/learning-experience"/source).read_text(encoding="utf-8"))[lang]["units"][n-1]
    i=unit["case"];title,_,task=cases(raw,kind)[i-1]
    return f'<p class="hx-note"><strong>{e(c["output"])}:</strong> {e(task)} <a href="#{target(kind,i)}">{e(c["label"])} {i:02} · {e(title)}</a></p>'
def closure(lang,kind,raw,title):
    c=COPY[lang];cfg={**c,"kind":kind,"title":title,"fields":[{"id":target(kind,i),"label":v[0]} for i,v in enumerate(cases(raw,kind),1)]}
    checks="".join(f'<li>{e(x)}</li>' for x in c["criteria"])
    return f'<section class="hx-section" data-ma-pedagogy-block="closure"><div class="hx-wrap" data-pa-evidence="{kind}" data-pa-evidence-copy="{e(json.dumps(cfg,ensure_ascii=False))}"><h2>{e(c["review"])}</h2><ul>{checks}</ul><p>{e(c["decision"])}</p><div class="hx-actions"><button type="button" class="hx-btn hx-btn-primary" data-pa-evidence-export disabled>{e(c["export"])}</button><button type="button" class="hx-btn" data-pa-evidence-reset disabled>{e(c["clear"])}</button></div><p role="status" aria-live="polite" data-pa-evidence-status>{e(c["none"])}</p></div></section>'
def publish_asset(site):
    p=site/"assets"/"pa03-evidence.js";p.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(ROOT/"theme"/"pa03-evidence.js",p)
