from pathlib import Path
import tempfile,sys,json,importlib.util
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,unquote
from academy_catalog import inventory,FEATURED
from enterprise_release import ROOT,ROUTES,ready
def load(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/"theme"/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
p=load("enterprise_pub","publish-enterprise-nervous-system.py")
catalog=load("native_catalog","publish-academy-catalog.py")
class Doc(HTMLParser):
    def __init__(self,html):
        super().__init__();self.tags=[];self.feed(html)
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
    def get(self,tag,**where):return [a for t,a in self.tags if t==tag and all(a.get(k)==v for k,v in where.items())]
site=Path(sys.argv[1])
with tempfile.TemporaryDirectory() as d:
    dest=Path(d)/"production"
    original=p.ready
    try:
        p.ready=lambda:False
        assert not p.publish(dest);assert not dest.exists()
    finally:p.ready=original
assert p.publish(site,True)
ui=json.loads((ROOT/"product/learning-experience/catalog-ui.json").read_text())
for lang,route in ROUTES.items():
    baseline=inventory(lang,include_enterprise=False);rows=inventory(lang,include_enterprise=True)
    assert len(rows)==len(baseline)+1
    assert {r["id"] for r in rows if r["featured"]}==set(FEATURED)
    assert not any(r["id"]=="enterprise-nervous-system" for r in baseline)
    new=next(r for r in rows if r["id"]=="enterprise-nervous-system")
    assert new["route"]==route and new["level"]=="advanced"
    card=catalog.render_card(new,rows,dict(ui[lang],locale=lang))
    assert 'ma-course-card' in card and 'ma-course-art' in card and 'ma-course-info' in card and 'ma-course-link' in card
    assert card.count("<a ")==1 and "/manzo-ai/"+route+"/" in card
    compare=[r for r in rows if r["id"] in ("autonomy","compliance")]
    cards="".join(catalog.render_card(r,rows,dict(ui[lang],locale=lang)) for r in [*rows[:2],*compare,new])
    # Preserve the shared renderer's first-two featured geometry; compare only normal-position cards.
    # Isolated comparison page, not a new public catalogue.
    target=site/lang/"enterprise-card-review.html"
    css=(ROOT/"product/learning-experience/guide.css").read_text()
    catcss=(ROOT/"product/learning-experience/catalog.css").read_text()
    target.write_text(f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><style>{css}\n{catcss}</style><main class="ma-pathways ma-academy-catalog"><div class="ma-course-grid">{cards}</div></main></html>',encoding="utf-8")
    for n in (None,1,2,3,4):
        r=p.route(lang,n);f=site/r/"index.html";doc=Doc(f.read_text());url=p.BASE+r+"/"
        assert doc.get("html")[0]["lang"]==lang
        assert doc.get("link",rel="canonical")==[{"rel":"canonical","href":url}]
        alt={a["hreflang"]:a["href"] for a in doc.get("link",rel="alternate")}
        assert alt=={**{l:p.BASE+p.route(l,n)+"/" for l in ROUTES},"x-default":p.BASE+p.route("it",n)+"/"}
        assert doc.get("meta",name="robots")[0]["content"]=="noindex,nofollow"
        assert len(doc.get("h1"))==1
        for a in doc.get("a"):
            href=a.get("href","")
            if not href or href.startswith(("#","https:","/manzo-ai/")):continue
            u=urlsplit(urljoin(url,href))
            if u.path.startswith("/manzo-ai/"):
                t=site/unquote(u.path.removeprefix("/manzo-ai/"))
                assert t.is_file(),(r,href,t)
    print("PASS",lang,"5 native routes, reciprocal SEO, native card, no featured drift")
print("PASS release gate blocked; 15 isolated native pages")
