#!/usr/bin/env python3
"""Native-shell review build in IT/EN/ES, all four units and local capstone.
No production publisher, no language fallback and no catalogue registration.
"""
from pathlib import Path
from html import escape
import argparse, re, shutil
import markdown
import pedagogical_structure as pedagogy
from enterprise_learning_journal import COPY as JOURNAL_COPY

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"editorial/learning/enterprise-nervous-system"
AVAILABLE={lang:(1,2,3,4) for lang in ("it","en","es")}
UI={
 "it":{"reading":"Lettura","lab":"Laboratorio","unit":"Unità","course":"Il sistema nervoso dell’impresa","hours":"5 ore","notice":"Anteprima italiana RC1 · non pubblicata · dati simulati","skip":"Vai al contenuto","navigation":"Navigazione unità","languages":"Lingue disponibili","open":"Apri la lettura","done":"Lettura completata","back":"Torna alle letture","start":"Inizia il percorso","readings":"Le sei letture","tools":"Strumenti operativi, glossario e fonti","footer":"Non pubblicata"},
 "en":{"reading":"Reading","lab":"Laboratory","unit":"Unit","course":"The enterprise nervous system","hours":"5 hours","notice":"English review preview RC1 · unpublished · simulated data","skip":"Skip to content","navigation":"Unit navigation","languages":"Available languages","open":"Open reading","done":"Reading completed","back":"Back to readings","start":"Start the course","readings":"The six readings","tools":"Operational toolkit, glossary and sources","footer":"Unpublished"},
 "es":{"reading":"Lectura","lab":"Laboratorio","unit":"Unidad","course":"El sistema nervioso de la empresa","hours":"5 horas","notice":"Vista previa en español RC1 · no publicada · datos simulados","skip":"Ir al contenido","navigation":"Navegación de unidades","languages":"Idiomas disponibles","open":"Abrir lectura","done":"Lectura completada","back":"Volver a las lecturas","start":"Iniciar el recorrido","readings":"Las seis lecturas","tools":"Herramientas operativas, glosario y fuentes","footer":"No publicada"},
}
def route(unit,lang):
    return Path(f"unita{unit:02}") if lang=="it" else Path(lang)/f"unita{unit:02}"
def relative_link(unit,lang,other,otherlang):
    from posixpath import relpath
    return relpath(route(other,otherlang).as_posix()+"/index.html",route(unit,lang).as_posix())

def md(s):
    # Link bare URLs in the supplied editorial Markdown.
    s=re.sub(r'(?<![<(])https://[^\s<>]+',lambda m:"<"+m.group()+">",s)
    return markdown.markdown(s,extensions=["tables","fenced_code","sane_lists"])
def e(s): return escape(str(s),quote=True)
def source(unit,lang="it"):
    folder=SOURCE/f"unita{unit:02}"
    text=(folder/(lang+".md")).read_text(encoding="utf-8")
    head=re.compile(r"(?m)^## "+UI[lang]["reading"]+r" ([1-6]) · ([^\n]+)\n")
    tools=re.compile(r"(?m)^## "+UI[lang]["lab"]+r"[^\n]*\n")
    headings=list(head.finditer(text)); tool=tools.search(text)
    if [int(m.group(1)) for m in headings]!=list(range(1,7)) or not tool or tool.start()<=headings[-1].end():
        raise ValueError(f"U{unit}: editorial sections missing")
    intro=text.split("\n",1)[1][:headings[0].start()-text.index("\n")-1].strip()
    title=text.splitlines()[0].removeprefix("# ").strip()
    readings=[(m.group(2),text[m.end():(headings[i+1].start() if i<5 else tool.start())].strip()) for i,m in enumerate(headings)]
    if any(len(body)<900 for _,body in readings): raise ValueError("truncated reading")
    return title,intro,readings,text[tool.start():]
def activities(unit,lang="it"):
    raw=(SOURCE/f"unita{unit:02}"/(lang+"-preview-source.html")).read_text(encoding="utf-8")
    # These are known, repository-controlled static prototypes, not external input.
    start=raw.index('<section id="mappe">')
    finish=raw.index('</main>',start)
    markup=raw[start:finish]
    if any(markup.count(f'<section id="{x}">')!=1 for x in ("mappe","lab","quiz","crossword")):
        raise ValueError(f"U{unit}: missing interactive section")
    scripts=re.findall(r'<script>(.*?)</script>',raw,re.S)
    if len(scripts)!=1 or len(re.findall(r'<svg\b',markup))!=4:
        raise ValueError(f"U{unit}: interactive source incomplete")
    js=scripts[0]
    if unit==1:
        old="let data={version:'0.1',scenario:'simulato'"
        new="let data={unit:1,simulation:true,version:'0.1',scenario:'simulato'"
        if lang=="it":
            if old in js:js=js.replace(old,new,1)
            elif new not in js:raise ValueError("U1 dossier envelope changed")
        elif "unit:1,simulation:true" not in js or f"locale:'{lang}'" not in js:raise ValueError("U1 localized dossier envelope changed")
    if lang=="it":
        marker=f"unit:{unit},simulation:true"
        if marker not in js:raise ValueError("missing dossier envelope")
        js=js.replace(marker,marker+",locale:'it'",1)
    elif f"unit:{unit},simulation:true,locale:'{lang}'" not in js:raise ValueError("missing localized dossier envelope")
    css=raw.split("<style>",1)[1].split("</style>",1)[0]
    cols=re.findall(r'\.cross\s*\{[^}]*grid-template-columns:repeat\((\d+),',css)
    if not cols:raise ValueError(f"U{unit}: crossword geometry missing")
    # Crossword feedback was color-only; give each cell a localized accessible state.
    # Preserve the original clue and the existing scoring algorithm.
    state_words={"it":("corretta","da rivedere"),"en":("correct","review needed"),"es":("correcta","revisar")}[lang]
    import json
    words=json.dumps(state_words,ensure_ascii=False)
    js+=f"""\n;(()=>{{const words={words},cells=[...document.querySelectorAll('#crossword input[data-letter]')];for(const c of cells){{const label=c.getAttribute('aria-label');c.addEventListener('input',()=>{{c.classList.remove('good','bad');c.removeAttribute('aria-invalid');c.setAttribute('aria-label',label)}});c.dataset.enxBase=label}}document.getElementById('checkcross').addEventListener('click',()=>{{for(const c of cells){{const ok=c.value.trim().toUpperCase()===c.dataset.letter; c.setAttribute('aria-invalid',String(!ok));c.setAttribute('aria-label',c.dataset.enxBase+' · '+words[ok?0:1])}}}});document.getElementById('resetcross').addEventListener('click',()=>{{for(const c of cells){{c.removeAttribute('aria-invalid');c.setAttribute('aria-label',c.dataset.enxBase)}}}})}})();"""
    from enterprise_learning_journal import adapt_lab
    markup,js=adapt_lab(markup,js,unit,lang)
    return markup,js,int(cols[-1])
def render(unit,assets,lang="it"):
    u=UI[lang]
    t=pedagogy.config(lang)
    title,intro,readings,toolkit=source(unit,lang)
    interactive,js,cols=activities(unit,lang)
    nav=f'<a href="../index.html">{ {"it":"Indice","en":"Overview","es":"Índice"}[lang] }</a>'+"".join(f'<a href="{relative_link(unit,lang,n,lang)}"'+(' aria-current="page"' if n==unit else '')+f'>{u["unit"]} {n:02}</a>' for n in AVAILABLE[lang])
    names={"it":"Italiano","en":"English","es":"Español"}
    langs="".join(f'<a href="{relative_link(unit,lang,unit,other)}" hreflang="{other}" lang="{other}"'+(' aria-current="page"' if other==lang else '')+'>'+names[other]+'</a>' for other in AVAILABLE if unit in AVAILABLE[other])

    toc="".join(f'<a class="ps-toc-card" href="#reading-{n}" data-enx-open="reading-{n}"><span class="ps-toc-count">{u["reading"]} {n}</span><strong>{e(title)}</strong><small>{u["open"]} ↗</small></a>' for n,(title,_) in enumerate(readings,1))
    panels="".join(f'<section class="ps-reading" id="reading-{n}"><details {"open" if n==1 else ""}><summary><span class="ps-reading-index">{u["reading"]} <em>{n} / 6</em></span><span class="ps-reading-title">{e(title)}</span><span class="ps-reading-toggle" aria-hidden="true">+</span></summary><div class="ps-reading-copy">{md(body)}<label class="ps-completion"><input type="checkbox" class="enx-read"> {u["done"]}</label><a class="ps-back" href="#letture">{u["back"]} ↑</a></div></details></section>' for n,(title,body) in enumerate(readings,1))
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>{e(title)} · MANZO AI · RC1</title>
<link rel="stylesheet" href="{assets}/prompt-vs-skill.css"><link rel="stylesheet" href="{assets}/final-two-courses.css"><link rel="stylesheet" href="{assets}/enterprise-preview.css"></head>
<body data-ma-prompt-skill="course-v1" data-enterprise-preview="{lang}"><a class="ps-skip" href="#main">{u["skip"]}</a><header class="ps-topbar"><div class="ps-shell ps-topbar-row"><span class="ps-brand">MANZO<span>AI</span></span><nav aria-label="{u["navigation"]}">{nav}</nav></div></header>
<main id="main"><section class="ps-hero ft-hero" data-ma-pedagogy-block="orientation"><div class="ps-shell"><p class="ps-eyebrow">MANZO AI / PROFESSIONAL SERIES</p><p class="ps-context">{u["course"]} · {u["unit"]} {unit}/4 · {e(t["minutes"])} · {e(t["advanced"])}</p><h1>{e(title)}</h1><p class="ps-subtitle">{u["notice"]}</p><nav class="enx-languages" aria-label="{u["languages"]}">{langs}</nav><a class="ps-main-cta" href="#letture">{e(t["start"])} ↘</a> <a class="ps-back" href="#pa-delivery">{e(t["delivery"])}</a></div></section>
{pedagogy.scope(lang)}{pedagogy.case(lang,unit)}{pedagogy.opening(lang,unit)}
<section class="ps-shell ft-overview"><div class="ft-markdown">{md(intro)}</div></section><section id="letture" class="ps-shell ps-guide" data-ma-pedagogy-block="sequence"><h2>{u["readings"]}</h2>{pedagogy.concepts(lang,unit)}<div class="ps-toc">{toc}</div><p id="enx-progress" role="status" aria-live="polite">0 / 6</p></section><div class="ps-shell ps-readings">{panels}</div>
{pedagogy.lab_intro(lang)}<div class="ps-shell enx-activity" style="--enx-cross-cols:{cols}">{interactive}</div><section class="ps-shell ft-tools"><details><summary>{u["tools"]}</summary><div class="ft-markdown">{md(toolkit)}</div></details></section>{pedagogy.mastery(lang,unit)}</main>
<footer class="ps-footer"><div class="ps-shell">MANZO AI · RC1 · {u["footer"]}</div></footer><script>(()=>{{{js}}})();function openReading(id){{if(/^reading-[1-6]$/.test(id)){{const panel=document.getElementById(id);if(panel)panel.querySelector('details').open=true}}}}document.querySelectorAll('[data-enx-open]').forEach(a=>a.addEventListener('click',()=>openReading(a.dataset.enxOpen)));window.addEventListener('hashchange',()=>openReading(location.hash.slice(1)));openReading(location.hash.slice(1));document.querySelectorAll('.enx-read').forEach(x=>x.addEventListener('change',()=>{{document.getElementById('enx-progress').textContent=document.querySelectorAll('.enx-read:checked').length+' / 6';}}));</script></body></html>'''
def run(out,assets_src):
    out=out.resolve()
    # Do not silently write into the production site.
    if out.name in {"_site","docs","public","dist"}:raise ValueError("review output only: choose a dedicated preview directory")
    assets=out/"assets";assets.mkdir(parents=True,exist_ok=True)
    for name in ("prompt-vs-skill.css","final-two-courses.css"):
        if not (assets_src/name).is_file():raise ValueError("missing native Academy style: "+name)
        shutil.copy2(assets_src/name,assets/name)
    shutil.copy2(ROOT/"theme/enterprise-preview.css",assets/"enterprise-preview.css")
    for lang,units in AVAILABLE.items():
        for n in units:
            d=out/route(n,lang);d.mkdir(parents=True,exist_ok=True)
            page=render(n,("../assets" if lang=="it" else "../../assets"),lang)
            assert page.count('class="ps-reading"')==6
            assert page.count('<svg')==4
            assert 'noindex,nofollow' in page
            ids=re.findall(r'\sid="([^"]+)"',page)
            if len(set(ids))!=len(ids):raise ValueError(f"U{n} {lang}: duplicate HTML IDs")
            (d/"index.html").write_text(page,encoding="utf-8")
            print(f"U{n} {lang}: structural preview PASS")
    from enterprise_preview_overview import overview
    for lang in AVAILABLE:
        dest=out if lang=="it" else out/lang
        (dest/"index.html").write_text(overview(lang, [source(n,lang)[0] for n in AVAILABLE[lang]]),encoding="utf-8")
    print("REVIEW ONLY: all 12 localized units and 3 overview/capstone pages. Catalogue, source/fidelity review, accessibility and release remain pending.")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--preview-out",type=Path,required=True)
    p.add_argument("--academy-assets",type=Path,required=True)
    a=p.parse_args();run(a.preview_out,a.academy_assets)
