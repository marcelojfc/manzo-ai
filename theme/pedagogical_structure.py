"""PA01: stable six-block vocabulary and localized enterprise instructional adapter."""
from pathlib import Path
from html import escape
import json

ROOT=Path(__file__).resolve().parents[1]
MODEL=json.loads((ROOT/"product/learning-experience/pedagogy-enterprise.json").read_text(encoding="utf-8"))
BLOCKS=("orientation","transparency","case","sequence","practice","closure")

def e(x):return escape(str(x),quote=True)
def config(lang):return MODEL["locales"][lang]["ui"]
def unit_data(lang,unit):return MODEL["locales"][lang]["units"][unit-1]
def validate():
    if sum(MODEL["minutes"])!=300 or len(MODEL["readingGroups"])!=4:
        raise ValueError("Invalid unit budget")
    for groups in MODEL["readingGroups"]:
        if len(groups)!=4 or sorted(i for g in groups for i in g)!=list(range(1,7)):
            raise ValueError("Reading coverage not exactly 1–6")
    for lang in ("it","en","es"):
        d=MODEL["locales"][lang]
        if len(d["units"])!=4 or set(d["ui"])!=set(config("it")):
            raise ValueError("Localization drift")
        for unit in d["units"]:
            if len(unit["groups"])!=4 or any(len(g)!=4 or not all(g) for g in unit["groups"]) or len(unit["checks"])!=3 or any(len(c)!=2 or not all(c) for c in unit["checks"]):
                raise ValueError("Incomplete instructional mapping")
validate()

def block(name,content):
    return f'<section class="ps-shell enx-pedagogy" data-ma-pedagogy-block="{name}">{content}</section>'
def scope(lang):
    t=config(lang)
    return block("transparency",f'<p class="note">{e(t["scope"])}</p>')
def case(lang,unit=None):
    t=config(lang)
    extra=f'<p><strong>{e(t["goal"])}:</strong> {e(unit_data(lang,unit)["focus"])}</p>' if unit else ""
    return block("case",f'<h2>{e(t["caseTitle"])}</h2><p>{e(t["caseLead"])}</p><p>{e(t["caseRoles"])}</p>'+extra)
def opening(lang,unit):
    t=config(lang);d=unit_data(lang,unit)
    prev=f'<a href="../unita{unit-1:02}/index.html#pa-delivery">{e(t["previous"])}</a>' if unit>1 else e(t["first"])
    phases="".join(f'<li><strong>{e(t[label])}</strong> · {minutes} min</li>' for label,minutes in zip(("opening","concept","lab","delivery","mastery"),MODEL["minutes"]))
    return f'<section class="ps-shell enx-pedagogy" data-ma-pedagogy-phase="opening"><h2>{e(t["opening"])} · 15 min</h2><p>{prev}</p><p><strong>{e(t["output"])}:</strong> {e(d["artifact"])}</p><p>{e(t["estimate"])}</p><ol class="enx-phase-plan">{phases}</ol></section>'
def concepts(lang,unit):
    t=config(lang);d=unit_data(lang,unit)
    groups=MODEL["readingGroups"][unit-1]
    cards=[]
    for i,(g,readings) in enumerate(zip(d["groups"],groups),1):
        links=" ".join(f'<a href="#reading-{n}" data-enx-open="reading-{n}">{e(t["readingGroup"])} {n}</a>' for n in readings)
        content="".join(f'<dt>{e(t[key])}</dt><dd>{e(value)}</dd>' for key,value in zip(("goal","method","apply","output"),g))
        cards.append(f'<article data-ma-pedagogy-nucleus="{unit}.{i}"><h3>{unit}.{i} · {e(g[0])}</h3><dl>{content}</dl><p>{e(t["reading"])}: {links}</p></article>')
    return f'<div data-ma-pedagogy-phase="concept"><h3>{e(t["concept"])} · 120 min</h3><div class="enx-nuclei">{"".join(cards)}</div></div>'
def lab_intro(lang):
    t=config(lang)
    return f'<div class="ps-shell enx-pedagogy" data-ma-pedagogy-block="practice" data-ma-pedagogy-phase="lab"><h2>{e(t["lab"])} · 120 min</h2><p>{e(t["practical"])}</p><a href="#lab">{e(t["lab"])} ↘</a></div>'
def delivery(lang,unit,question):
    t=config(lang);d=unit_data(lang,unit)
    return f'<section class="enx-pedagogy enx-delivery" id="pa-delivery" data-ma-pedagogy-phase="delivery"><h3>{e(t["delivery"])} · 30 min</h3><p><strong>{e(t["contribute"])} {unit}:</strong> {e(d["artifact"])}</p><p>{e(question)}</p><a class="ps-back" href="../index.html#reflection-{unit}">{e(t["projectGo"])} ↗</a></section>'
def mastery(lang,unit):
    t=config(lang);d=unit_data(lang,unit)
    checks="".join(f'<details data-ma-mastery-question="{i}"><summary>{e(q)}</summary><p><strong>{e(t["review"])}:</strong> {e(a)}</p></details>' for i,(q,a) in enumerate(d["checks"],1))
    next_url=f"../unita{unit+1:02}/index.html" if unit<4 else "../index.html#capstone"
    next_label=t["next"] if unit<4 else t["projectGo"]
    return block("closure",f'<div data-ma-pedagogy-phase="mastery"><h2>{e(t["mastery"])} · 15 min</h2><h3>{e(t["checkpoint"])}</h3>{checks}<p>{e(t["noPass"])}</p><a class="ps-main-cta" href="{next_url}">{e(next_label)} ↗</a></div>')
