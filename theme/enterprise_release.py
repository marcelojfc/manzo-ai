"""Fail-closed release manifest shared by publisher and Academy inventory."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"editorial/learning/enterprise-nervous-system/release.json"
ROUTES={"it":"it/formazione/sistema-nervoso-impresa","en":"en/learning/enterprise-nervous-system","es":"es/formacion/sistema-nervioso-empresa"}
TITLE={"it":"Il sistema nervoso dell’impresa","en":"The enterprise nervous system","es":"El sistema nervioso de la empresa"}
LEAD={"it":"Progettare dati affidabili, flussi interoperabili e IA operativa governata","en":"Design trusted data, interoperable flows and governed operational AI","es":"Diseñar datos fiables, flujos interoperables e IA operativa gobernada"}
GATES=("source_and_legal","translation_fidelity","manual_visual_accessibility","full_site_release","owner_approval")
def ready():
    d=json.loads(MANIFEST.read_text(encoding="utf-8"))
    gates=d.get("gates",{})
    if d.get("schema")!=1 or set(gates)!=set(GATES):return False
    if not all(isinstance(gates[g],dict) and all(isinstance(gates[g].get(k),str) and gates[g][k].strip() for k in ("reviewer","evidence")) for g in GATES):return False
    if d.get("status")=="APPROVED":return all(gates[g]["status"]=="PASS" for g in GATES)
    # Scope-limited public educational edition, explicitly authorized by owner.
    # No human/legal/independent review is represented as PASS. Full site QA is
    # a mandatory premerge/deployment gate, not a claim encoded by the manifest.
    return (d.get("status")=="APPROVED_EDUCATIONAL" and d.get("scope")=="public_educational_noncertifying"
            and gates["owner_approval"]["status"]=="PASS"
            and gates["full_site_release"]["status"]=="BUILD_REQUIRED"
            and all(gates[g]["status"]=="REVIEWED_WITH_LIMITS" for g in ("source_and_legal","translation_fidelity","manual_visual_accessibility")))
