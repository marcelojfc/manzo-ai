"""One public Academy inventory. Core card copy stays in learning-experience/labels.json.

Levels are editorial recommendations, not credentials. The Teaching Lab has
only an Italian native edition; its availability is disclosed in every locale.
"""
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ("it", "en", "es")
BASE = "/manzo-ai/"
HUBS = {"it": "it/academy", "en": "en/academy", "es": "es/academia"}
FOUNDATIONS = ("intro", "model", "prompt", "checking", "workflow")
FEATURED = ("hallucinations", "coding", "model", "prompt", "checking", "workflow")

def home_showcase_ids(rows):
    """Six specialist resources, distinct from the three Home entry points and foundations."""
    keys={r['id'] for r in rows}
    enterprise='enterprise-nervous-system' if 'enterprise-nervous-system' in keys else 'numbers-charts'
    return ('hallucinations','coding',enterprise,'project-context','reliability','centroni')

# Primary editorial classification, not a mandatory linear syllabus.
PATHS = {
    "foundations": ("intro", "model", "prompt", "checking", "workflow", "society", "prompt-primer"),
    "verification": ("hallucinations", "numbers-charts", "document-literacy", "reliability", "augmented",
                     "human-intelligence-lab", "build-safely", "autonomy", "compliance"),
    "development": ("coding", "credits-formats", "project-context", "prompt-skill", "skill-workshop",
                    "technical-prompts", "centroni", "teaching", "enterprise-nervous-system"),
}
GUIDED = (
    FOUNDATIONS,
    ("intro", "model", "prompt", "checking", "hallucinations"),
    ("intro", "model", "prompt", "checking", "hallucinations", "coding"),
)
PATH_BY_ID = {key: path for path, keys in PATHS.items() for key in keys}
if len(PATH_BY_ID) != sum(map(len, PATHS.values())):
    raise ValueError("Resource assigned to multiple primary paths")

def validate_guided(rows):
    by_id = {row["id"]: row for row in rows}
    for sequence in GUIDED:
        seen = set()
        for key in sequence:
            if key in seen or key not in by_id:
                raise ValueError("Invalid guided resource: " + key)
            required = by_id[key]["prerequisite"]
            if required and required not in seen:
                raise ValueError("Guided prerequisite missing: " + key + " -> " + required)
            seen.add(key)


def tr(it, en, es):
    return dict(zip(LOCALES, (it, en, es)))

INTRO = tr("it/impara/che-cos-e-l-intelligenza-artificiale", "en/learn/what-is-artificial-intelligence", "es/aprende/que-es-la-inteligencia-artificial")
OUTCOMES = {
 "intro": tr("Distinguere IA, machine learning e IA generativa", "Distinguish AI, machine learning and generative AI", "Distinguir IA, aprendizaje automático e IA generativa"),
 "model": tr("Spiegare token e contesto e riconoscere un limite del modello", "Explain tokens and context and identify a model limitation", "Explicar tokens y contexto e identificar un límite del modelo"),
 "prompt": tr("Scrivere un prompt con obiettivo, materiali e criteri di verifica", "Write a prompt with a goal, source materials and review criteria", "Escribir un prompt con objetivo, materiales y criterios de revisión"),
 "checking": tr("Controllare un'affermazione e documentare fonti e incertezza", "Check a claim and document sources and uncertainty", "Comprobar una afirmación y documentar fuentes e incertidumbre"),
 "workflow": tr("Progettare un flusso di lavoro con punti di controllo e responsabilità", "Design a workflow with checkpoints and responsibilities", "Diseñar un flujo de trabajo con controles y responsabilidades"),
 "hallucinations": tr("Riconoscere errori e costruire una catena di prove", "Identify errors and build a chain of evidence", "Identificar errores y construir una cadena de pruebas"),
 "coding": tr("Motivare il rilascio del codice con controlli verificabili", "Support a code release decision with verifiable checks", "Justificar la entrega de código con controles verificables"),
}
PREVIOUS = {"intro": None, "model": "intro", "prompt": "model", "checking": "prompt", "workflow": "checking", "hallucinations": "checking", "coding": "hallucinations"}

def extra(key, kind, level, topic, routes, titles, outcomes, prerequisite="prompt"):
    return dict(id=key, kind=kind, level=level, category=topic, routes=routes,
                titles=titles, outcomes=outcomes, prerequisite=prerequisite)

EXTRAS = [
 extra("numbers-charts", "course", "intermediate", "verify",
       tr("it/formazione/numeri-grafici-ia", "en/learning/numbers-charts-ai", "es/formacion/numeros-graficos-ia"),
       tr("Numeri e grafici: quando una conclusione non regge", "Numbers and charts: when a conclusion does not hold up", "Números y gráficos: cuándo una conclusión no se sostiene"),
       tr("Verificare percentuali, medie, assenze e conclusioni nei dati", "Check percentages, means, missing data and conclusions", "Comprobar porcentajes, medias, ausencias y conclusiones"), "checking"),
 extra("credits-formats", "lab", "base", "workflow",
       tr("it/formazione/numeri-grafici-ia/crediti-formati", "en/learning/numbers-charts-ai/credits-formats", "es/formacion/numeros-graficos-ia/creditos-formatos"),
       tr("Crediti, formati e precisione: riduci gli sprechi", "Credits, formats and precision: reduce wasted work", "Créditos, formatos y precisión: reduce el trabajo innecesario"),
       tr("Confrontare consumi e qualità su due tentativi con un registro A/B", "Compare usage and quality across two attempts in an A/B log", "Comparar consumo y calidad de dos intentos con un registro A/B"), "numbers-charts"),
 extra("project-context", "course", "intermediate", "workflow",
       tr("it/formazione/contesto-memoria-progetti-ia", "en/learning/context-memory-ai-projects", "es/formacion/contexto-memoria-proyectos-ia"),
       tr("Contesto e memoria: portare avanti un progetto con l’IA", "Context and memory: carry an AI project forward", "Contexto y memoria: dar continuidad a un proyecto con IA"),
       tr("Preparare un dossier e una scheda verificabile per riprendere il progetto", "Prepare a dossier and a verifiable project handover", "Preparar un dosier y una ficha verificable para retomar el proyecto"), "workflow"),
 extra("document-literacy", "course", "intermediate", "verify",
       tr("it/formazione/leggere-verificare-documenti-ia", "en/learning/read-verify-documents-ai", "es/formacion/leer-verificar-documentos-ia"),
       tr("Leggere, capire e verificare documenti con l’IA", "Read, understand and verify documents with AI", "Leer, comprender y verificar documentos con IA"),
       tr("Preparare una sintesi con riscontri, versioni e informazioni mancanti", "Prepare a summary with evidence, version checks and missing information", "Preparar una síntesis con pruebas, versiones e información ausente"), "checking"),
 extra("intro", "lesson", "base", "fundamentals", INTRO,
       tr("Che cos’è davvero l’intelligenza artificiale", "What artificial intelligence really is", "Qué es realmente la inteligencia artificial"), OUTCOMES["intro"], None),
 extra("society", "lesson", "base", "fundamentals",
       tr("it/impara/ai-storia-lavoro-societa", "en/learn/ai-history-work-and-society", "es/aprende/ia-historia-trabajo-sociedad"),
       tr("L’IA nella storia, nel lavoro e nella società", "AI in history, work and society", "La IA en la historia, el trabajo y la sociedad"),
       tr("Distinguere evoluzione dell’IA, compiti e impatti sociali", "Distinguish AI development, tasks and social impacts", "Distinguir evolución de la IA, tareas e impactos sociales"), "intro"),
 extra("prompt-primer", "lesson", "base", "prompt",
       tr("it/prompt-mastery/che-cos-e-un-prompt", "en/prompt-mastery/what-is-a-prompt", "es/prompt-mastery/que-es-un-prompt"),
       tr("Che cos’è un prompt e come si scrive", "What a prompt is and how to write one", "Qué es un prompt y cómo se escribe"),
       tr("Trasformare una domanda generica in una richiesta precisa", "Turn a vague question into a precise request", "Convertir una pregunta genérica en una petición precisa"), "intro"),
 extra("prompt-skill", "course", "base", "prompt",
       tr("it/formazione/prompt-vs-skill", "en/learning/prompt-vs-skill", "es/formacion/prompt-vs-skill"),
       tr("Prompt vs Skill", "Prompt vs Skill", "Prompt vs Skill"),
       tr("Scegliere tra prompt, template e skill e motivare la scelta", "Choose between a prompt, template and skill and explain why", "Elegir entre prompt, plantilla y skill y justificar la decisión")),
 extra("skill-workshop", "lab", "intermediate", "prompt",
       tr("it/formazione/prompt-vs-skill/creare-skill-da-prompt", "en/learning/prompt-vs-skill/build-skill-from-prompt", "es/formacion/prompt-vs-skill/crear-skill-desde-prompt"),
       tr("Da prompt a skill · laboratorio pratico", "From prompt to skill · practical workshop", "De prompt a skill · taller práctico"),
       tr("Costruire SKILL.md e preparare test di accettazione", "Build SKILL.md and prepare acceptance tests", "Construir SKILL.md y preparar pruebas de aceptación"), "prompt-skill"),
 extra("technical-prompts", "lab", "advanced", "coding",
       tr("it/prompt-mastery/laboratorio-tecnico", "en/prompt-mastery/technical-lab", "es/prompt-mastery/laboratorio-tecnico"),
       tr("Prompt Engineering · laboratorio tecnico", "Prompt Engineering · technical lab", "Prompt Engineering · laboratorio técnico"),
       tr("Validare output strutturati con schemi e casi di test", "Validate structured outputs with schemas and test cases", "Validar salidas estructuradas con esquemas y casos de prueba")),
 extra("reliability", "course", "intermediate", "verify",
       tr("it/formazione/modelli-mentali-affidabilita-ai", "en/learning/mental-models-reliability", "es/formacion/modelos-mentales-fiabilidad-ia"),
       tr("Modelli mentali e affidabilità dell’IA", "Mental models and AI reliability", "Modelos mentales y fiabilidad de la IA"),
       tr("Confrontare ipotesi e valutare quanto regge un risultato", "Compare hypotheses and assess how well a result holds up", "Comparar hipótesis y evaluar la solidez de un resultado"), "checking"),
 extra("centroni", "course", "intermediate", "workflow",
       tr("it/formazione/ai-product-builder-centroni-city", "en/learning/ai-product-builder-centroni-city", "es/formacion/ai-product-builder-centroni-city"),
       tr("Costruire Centroni City", "Build Centroni City", "Construir Centroni City"),
       tr("Passare da un bisogno civico a un prototipo e a un piano di verifica", "Turn a civic need into a prototype and a verification plan", "Convertir una necesidad cívica en un prototipo y un plan de revisión"), "workflow"),
 extra("build-safely", "course", "intermediate", "governance",
       tr("it/formazione/costruire-in-sicurezza", "en/learning/build-safely", "es/formacion/construir-con-seguridad"),
       tr("Costruire in sicurezza", "Build safely", "Construir con seguridad"),
       tr("Definire controlli per dati, strumenti e supervisione umana", "Define checks for data, tools and human oversight", "Definir controles para datos, herramientas y supervisión humana"), "checking"),
 extra("autonomy", "course", "advanced", "governance",
       tr("it/formazione/governare-autonomia", "en/learning/governing-autonomy", "es/formacion/gobernar-la-autonomia"),
       tr("Governare l’autonomia", "Govern autonomy", "Gobernar la autonomía"),
       tr("Definire privilegi, approvazioni e condizioni di arresto per un agente", "Define an agent's privileges, approvals and stop conditions", "Definir privilegios, aprobaciones y condiciones de parada de un agente"), "build-safely"),
 extra("compliance", "course", "advanced", "governance",
       tr("it/formazione/compliance-dinamica-governance-continua", "en/learning/dynamic-ai-compliance", "es/formacion/compliance-dinamica-gobernanza-continua"),
       tr("Compliance dinamica e governance continua", "Dynamic compliance and continuous governance", "Compliance dinámica y gobernanza continua"),
       tr("Progettare un registro delle evidenze e un ciclo di revisione", "Design an evidence register and a review cycle", "Diseñar un registro de pruebas y un ciclo de revisión"), "build-safely"),
 extra("augmented", "course", "intermediate", "verify",
       tr("it/formazione/intelligenza-aumentata-non-sostituita", "en/learning/augmented-not-replaced", "es/formacion/inteligencia-aumentada-no-sustituida"),
       tr("Intelligenza aumentata, non sostituita", "Augmented intelligence, not replaced", "Inteligencia aumentada, no sustituida"),
       tr("Valutare il contributo dell’IA e conservare il giudizio umano", "Assess AI's contribution while retaining human judgement", "Evaluar la aportación de la IA conservando el criterio humano"), "checking"),
 extra("human-intelligence-lab", "course", "intermediate", "verify",
       tr("it/formazione/human-intelligence-lab", "en/learning/human-intelligence-lab", "es/formacion/human-intelligence-lab"),
       tr("E se domani l’IA sparisse?", "What if AI disappeared tomorrow?", "¿Y si mañana desapareciera la IA?"),
       tr("Distinguere prestazione assistita, apprendimento e autonomia", "Distinguish assisted performance, learning and autonomy", "Distinguir rendimiento asistido, aprendizaje y autonomía"), "augmented"),
 extra("teaching", "course", "intermediate", "teaching",
       tr("it/formazione/ia-per-la-didattica", "it/formazione/ia-per-la-didattica", "it/formazione/ia-per-la-didattica"),
       tr("AI Teaching Lab", "AI Teaching Lab", "AI Teaching Lab"),
       tr("Progettare una risorsa didattica con obiettivo e verifica", "Design a teaching resource with a learning goal and assessment", "Diseñar un recurso didáctico con objetivo y evaluación"), "checking"),
]

from enterprise_release import ready as enterprise_ready, ROUTES as ENTERPRISE_ROUTES, TITLE as ENTERPRISE_TITLE, LEAD as ENTERPRISE_LEAD
ENTERPRISE=extra("enterprise-nervous-system","course","advanced","workflow",ENTERPRISE_ROUTES,ENTERPRISE_TITLE,ENTERPRISE_LEAD,"autonomy")

@lru_cache(maxsize=1)
def editorial_catalog():
    data=json.loads((ROOT / "product/learning-experience/catalog-editorial.json").read_text(encoding="utf-8"))
    rows=data["resources"]
    if data["version"]!=1 or set(rows)!=set(PATH_BY_ID):
        raise ValueError("Editorial inventory differs from resource identities")
    for key,local in rows.items():
        if set(local)!=set(LOCALES):
            raise ValueError("Editorial locale coverage: "+key)
        for loc,entry in local.items():
            summary,minutes=entry["summary"],entry["minutes"]
            if not isinstance(summary,str) or not 130<=len(summary)<=155:
                raise ValueError("Editorial summary length: "+key+"/"+loc)
            if minutes is not None and (not isinstance(minutes,list) or len(minutes) not in (1,2) or any(type(n) is not int or n<=0 for n in minutes) or (len(minutes)==2 and minutes[0]>=minutes[1])):
                raise ValueError("Editorial duration invalid: "+key+"/"+loc)
    return rows

def inventory(locale, *, include_enterprise=None):
    if include_enterprise is None: include_enterprise=enterprise_ready()
    labels = json.loads((ROOT / "product/learning-experience/labels.json").read_text(encoding="utf-8"))[locale]["hub"]
    rows = []
    for source in labels["catalog"]:
        key = source["id"]
        rows.append(dict(source, kind_key="lesson" if key in FOUNDATIONS else "course",
                         level="advanced" if key == "coding" else "intermediate" if key == "hallucinations" else "base",
                         outcome=OUTCOMES[key][locale], prerequisite=PREVIOUS[key], featured=True,
                         language=locale))
    for source in EXTRAS + ([ENTERPRISE] if include_enterprise else []):
        rows.append(dict(id=source["id"], route=source["routes"][locale], title=source["titles"][locale],
                         description=source["outcomes"][locale], outcome=source["outcomes"][locale],
                         kind_key=source["kind"], level=source["level"], category=source["category"],
                         prerequisite=source["prerequisite"], featured=False,
                         language="it" if source["id"] == "teaching" else locale,
                         tone="teal" if source["level"] == "base" else "blue", code="LAB" if source["kind"] == "lab" else "AI"))
    for row in rows:
        if row["id"]=="enterprise-nervous-system":
            row["code"]="ERP"
            row["facts"]=[tr("20 ore","20 hours","20 horas")[locale]]
            row["outcome"]=tr("Integrare dati ERP, API e IA operativa con controlli verificabili", "Integrate ERP data, APIs and operational AI with verifiable controls", "Integrar datos ERP, API e IA operativa con controles verificables")[locale]
            row["description"]=row["outcome"]
            row["keywords"]=tr("ERP SSOT architettura informativa integrazione dati agenti supply chain RAG", "ERP SSOT information architecture data integration agents supply chain RAG", "ERP SSOT arquitectura informativa integración de datos agentes cadena de suministro RAG")[locale]
    order = {key: i for i, key in enumerate(FOUNDATIONS)}
    rows.sort(key=lambda row: (0, order[row["id"]]) if row["id"] in order else (1, 0))
    # Keep the five foundation lessons in sequence; surface the new professional course first after them.
    if include_enterprise:
        entry=next(r for r in rows if r["id"]=="enterprise-nervous-system")
        rows.remove(entry)
        rows.insert(len(FOUNDATIONS),entry)
    if len({r["id"] for r in rows}) != len(rows) or len({r["route"] for r in rows}) != len(rows):
        raise ValueError("Duplicated Academy resource")
    for row in rows:
        row["path"] = PATH_BY_ID[row["id"]]
        entry=editorial_catalog()[row["id"]][locale]
        row["summary"]=entry["summary"]
        row["duration_minutes"]=entry["minutes"]
        if locale=="es" and row["id"]=="credits-formats":
            row["title"]="Créditos, formatos y precisión: reduce trabajo innecesario"
    validate_guided(rows)
    return rows

def foundational_route(locale):
    return BASE + INTRO[locale] + "/?journey=0"

def outcome_for(locale, route):
    item = next(row for row in inventory(locale) if BASE + row["route"] + "/" == route)
    return item["outcome"]
