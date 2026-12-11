#!/usr/bin/env python3
"""PA01 structural gate: two pilot archetypes, no blanket certification."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import json
from academy_catalog import inventory
from enterprise_release import ROUTES as ENTERPRISE, ready
from pedagogical_structure import BLOCKS, MODEL, validate

DOC={"it":"it/formazione/leggere-verificare-documenti-ia","en":"en/learning/read-verify-documents-ai","es":"es/formacion/leer-verificar-documentos-ia"}
class Page(HTMLParser):
    def __init__(self,html):
        super().__init__();self.blocks=[];self.phases=[];self.nuclei=[];self.questions=[];self.readings=[];self.ids=[];self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        for key,dest in (("data-ma-pedagogy-block",self.blocks),("data-ma-pedagogy-phase",self.phases),("data-ma-pedagogy-nucleus",self.nuclei),("data-ma-mastery-question",self.questions),("data-ma-pedagogy-reading",self.readings),("id",self.ids)):
            if key in a:dest.append(a[key])
def check(site,report=None):
    validate()
    results=[]
    for locale,route in DOC.items():
        targets=[("document-literacy",route,None)]
        if ready():
            targets.extend(("enterprise-nervous-system",ENTERPRISE[locale]+(f"/unita{n:02}" if n else ""),n) for n in (0,1,2,3,4))
        for kind,route,n in targets:
            page=Page((site/route/"index.html").read_text(encoding="utf-8"))
            if tuple(page.blocks)!=BLOCKS:raise RuntimeError("Six-block order invalid: "+route+" "+str(page.blocks))
            if len(page.ids)!=len(set(page.ids)):raise RuntimeError("Duplicate IDs: "+route)
            if kind=="document-literacy":
                if page.readings!=list(map(str,range(1,7))) or not {"dc-quick-dossier","dc-draft-status","dc-reset","dc-print","dc-export"}<=set(page.ids):
                    raise RuntimeError("Document pedagogical component missing: "+route)
            elif n:
                if page.phases!=["opening","concept","lab","delivery","mastery"] or page.nuclei!=[f"{n}.{i}" for i in range(1,5)] or page.questions!=["1","2","3"] or not {"reading-"+str(i) for i in range(1,7)}<=set(page.ids):
                    raise RuntimeError("Enterprise unit structure invalid: "+route)
            elif not {"reflection-"+str(i) for i in range(1,6)}|{"project-export","project-clear","project-print"}<=set(page.ids):
                raise RuntimeError("Enterprise final project incomplete: "+route)
            results.append({"route":route,"locale":locale,"resource":kind,"unit":n,"status":"STRUCTURAL_PASS"})
    records=[]
    for row in inventory("it"):
        status="PILOT_STRUCTURAL_PASS" if row["id"] in {"document-literacy","enterprise-nervous-system"} else "PENDING_PEDAGOGICAL_AUDIT"
        records.append({"id":row["id"],"title":row["title"],"format":row["kind_key"],"route":row["route"],"status":status})
    if report:
        report.parent.mkdir(parents=True,exist_ok=True)
        report.write_text(json.dumps({"contract_version":1,"pilot_pages":results,"catalogue":records,"scope":"Structural pilot gate only; not human pedagogical or whole catalogue certification"},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"PASS PA01: {len(results)} pilot pages, six blocks in order; four nuclei and three mastery checks per enterprise unit; {len(records)} catalogue resources tracked")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--site",type=Path,required=True);p.add_argument("--report",type=Path);a=p.parse_args();check(a.site,a.report)
