#!/usr/bin/env python3
"""Read-only public HTTP checks after GitHub Pages deployment."""
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import json
import time

BASE = "https://marcelojfc.github.io/manzo-ai/"
ROUTES = {"it": "it/formazione/human-intelligence-lab/", "en": "en/learning/human-intelligence-lab/", "es": "es/formacion/human-intelligence-lab/"}
HUBS = {"it": "it/academy/", "en": "en/academy/", "es": "es/academia/"}

class Inspect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = None
        self.canon = []
        self.alternates = {}
        self.body_kind = None
        self.readings = 0
        self.maps = set()
        self.stations = 0
        self.cross = 0
        self.ids = set()
        self.cards = 0
        self.hrefs = set()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class", "").split()
        if tag == "html": self.lang = a.get("lang")
        if tag == "body": self.body_kind = a.get("data-ma-final-course")
        if tag == "link" and a.get("rel") == "canonical": self.canon.append(a.get("href"))
        if tag == "link" and a.get("rel") == "alternate": self.alternates[a.get("hreflang")] = a.get("href")
        if tag == "section" and "ps-reading" in cls: self.readings += 1
        if (a.get("id") or "").startswith("ft-map-"): self.maps.add(a["id"])
        if "ft-station" in cls: self.stations += 1
        if "ft-cross-cell" in cls: self.cross += 1
        if a.get("id"): self.ids.add(a["id"])
        if tag == "article" and a.get("data-ma-resource-id") == "human-intelligence-lab" and "ma-course-card" in cls: self.cards += 1
        if tag == "a": self.hrefs.add(a.get("href"))

def fetch(url):
    req = Request(url, headers={"User-Agent": "MANZO-AI-HIL-Release-QA/1.0", "Cache-Control": "no-cache"})
    with urlopen(req, timeout=20) as res:
        if res.status != 200 or res.geturl() != url:
            raise RuntimeError(f"{res.status} {res.geturl()}")
        return res.read().decode("utf-8")

def check(item):
    loc, typ = item
    url = BASE + (ROUTES[loc] if typ == "course" else HUBS[loc])
    try:
        html = fetch(url)
        p = Inspect(); p.feed(html)
        assert p.lang == loc, "language"
        assert p.canon == [url], ("canonical", p.canon)
        if typ == "course":
            assert p.body_kind == "hil", "course marker"
            assert p.readings == 6 and len(p.maps) == 4 and p.stations == 4 and p.cross >= 27, "component counts"
            assert {"ft-lab", "ft-crossword", "ft-quiz", "ft-payload"} <= p.ids, "interactive sections"
            assert all(p.alternates.get(l) == BASE + ROUTES[l] for l in ROUTES), "language alternates"
            assert "10.1073/pnas.2422633122" in html, "scientific references"
        else:
            assert p.cards == 1 and "/manzo-ai/" + ROUTES[loc] in p.hrefs, "native catalogue card and course link"
        return {"url": url, "http": 200, "status": "PASS"}
    except Exception as exc:
        return {"url": url, "status": "FAIL", "reason": str(exc)}

def main():
    items = [(loc, typ) for loc in ROUTES for typ in ("course", "academy")]
    for attempt in range(1, 9):
        with ThreadPoolExecutor(max_workers=6) as pool:
            result = list(pool.map(check, items))
        print(json.dumps({"attempt": attempt, "checks": result}, ensure_ascii=False), flush=True)
        if all(r["status"] == "PASS" for r in result):
            print("HIL LIVE PASS: three courses and three Academy pages", flush=True)
            return
        if attempt < 8: time.sleep(10)
    raise SystemExit("HIL public HTTP verification did not pass")

if __name__ == "__main__":
    main()
