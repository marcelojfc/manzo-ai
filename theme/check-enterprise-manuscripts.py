from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]/"editorial/learning/enterprise-nervous-system"
head={"it":"Lettura","en":"Reading","es":"Lectura"}
for i in range(1,5):
    for lang in head:
        p=root/f"unita{i:02}"/f"{lang}.md"
        s=p.read_text(encoding="utf-8")
        assert re.findall(r"(?m)^## "+head[lang]+r" ([1-6]) · .+$",s)==list("123456"),str(p)
        assert len(s.split())>=2000,str(p)
        assert "https://" in s,str(p)
        print(f"U{i} {lang}: 6 readings, {len(s.split())} words, reference links present")
print("12/12 manuscript structure checks passed. Not a translation fidelity or interactive localisation certification.")
