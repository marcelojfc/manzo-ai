#!/usr/bin/env python3
"""Final search discovery gate, after Home, Academy and private-page publishers.

Keep the authoritative sitemap.xml and all course/visual content intact. Publish
language sitemaps from canonical, indexable pages only; never invent lastmod.
"""
from __future__ import annotations
import argparse
from collections import Counter, deque
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

BASE='https://marcelojfc.github.io/manzo-ai/'
NS='http://www.sitemaps.org/schemas/sitemap/0.9'
XHTML='http://www.w3.org/1999/xhtml'
ET.register_namespace('',NS);ET.register_namespace('xhtml',XHTML)
MAPS={'it':('mappa-del-sito','Mappa del sito'),'en':('site-map','Site map'),'es':('mapa-del-sitio','Mapa del sitio')}
ABOUT={'it':'chi-siamo','en':'about','es':'quienes-somos'}
DISCOVERY_HUBS={'it/','en/','es/','it/academy/','en/academy/','es/academia/'}

class Page(HTMLParser):
    def __init__(self,html):
        super().__init__();self.links=[];self.anchors=[];self.metas=[];self.card_links=[];self.feed(html)
    def handle_starttag(self,tag,attributes):
        attrs=dict(attributes)
        if tag=='link':self.links.append(attrs)
        elif tag=='a' and attrs.get('href'):
            self.anchors.append(attrs['href'])
            if 'ma-course-link' in attrs.get('class','').split():self.card_links.append(attrs)
        elif tag=='meta':self.metas.append(attrs)
    @property
    def noindex(self):
        return any('noindex' in m.get('content','').lower() for m in self.metas if m.get('name','').lower() in ('robots','googlebot'))
    @property
    def alternates(self):return {l['hreflang']:l.get('href','') for l in self.links if l.get('rel')=='alternate' and 'hreflang' in l}

def canonical(path,site):
    rel=path.parent.relative_to(site).as_posix()
    return BASE+('' if rel=='.' else rel+'/')

def enhance(html,rel):
    if Page(html).noindex:return html
    # Two legacy Teaching Lab templates retain an earlier preview description
    # before the current public metadata. Keep the final authored head value.
    head=html[:html.lower().index('</head>')]
    descriptions=list(re.finditer(r'<meta\b(?=[^>]*\bname=["\']description["\'])[^>]*>',head,re.I))
    for match in reversed(descriptions[:-1]):html=html[:match.start()]+html[match.end():]
    if rel=='index.html':
        title='MANZO AI Academy | Free artificial intelligence courses'
        desc='Free AI lessons and practical labs in Italian, English and Spanish. Learn prompts, source checking and reusable skills. Choose a language to begin.'
        html=re.sub(r'<title\b[^>]*>.*?</title>', '<title>'+escape(title)+'</title>',html,count=1,flags=re.S|re.I)
        for attr,key,value in [('name','description',desc),('property','og:title',title),('property','og:description',desc),('name','twitter:title',title),('name','twitter:description',desc),('property','og:locale','en_US')]:
            pattern=r'<meta\b(?=[^>]*'+attr+r'=["\']'+key+r'["\'])[^>]*>'
            html=re.sub(pattern,'<meta '+attr+'="'+key+'" content="'+escape(value,quote=True)+'">',html,flags=re.I)
        if 'data-ma-search-identity=' not in html:
            data={'@context':'https://schema.org','@graph':[
                {'@type':'EducationalOrganization','@id':BASE+'#organization','name':'MANZO AI','url':BASE},
                {'@type':'WebSite','@id':BASE+'#website','name':'MANZO AI','alternateName':'MANZO AI Academy','url':BASE,'inLanguage':['it','en','es'],'publisher':{'@id':BASE+'#organization'}}]}
            html=html.replace('</head>','<script type="application/ld+json" data-ma-search-identity="1">'+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+'</script></head>',1)
    locale=rel.split('/')[0]
    if locale in MAPS:
        segment,label=MAPS[locale]
        # Link the human-readable map from the existing footer. Its three pages
        # were orphaned when the legacy Home main was replaced in final assembly.
        footer=re.search(r'<footer\b[^>]*class="site-footer"[^>]*>.*?</footer>',html,re.S)
        if footer and 'data-ma-search-map=' not in footer.group():
            link=' · <a data-ma-search-map="1" href="/manzo-ai/'+locale+'/'+segment+'/">'+label+'</a>'
            html=html[:footer.end()-9]+link+html[footer.end()-9:]
        if rel==locale+'/'+ABOUT[locale]+'/index.html':
            tags=''.join('<link rel="alternate" hreflang="'+lang+'" href="'+BASE+lang+'/'+route+'/">' for lang,route in ABOUT.items())
            if not Page(html).alternates:html=html.replace('</head>',tags+'</head>',1)
    return html

def schema_payloads(html):
    """Parse JSON-LD script blocks only; never execute scripts or fetch remote contexts."""
    pattern = r'<script\b(?=[^>]*\btype\s*=\s*["\']application/ld\+json["\'])[^>]*>(.*?)</script\s*>'
    result = []
    for block in re.findall(pattern, html, re.I | re.S):
        try:
            data = json.loads(block)
        except ValueError as ex:
            raise RuntimeError("Invalid JSON-LD") from ex
        if not isinstance(data, dict) or data.get("@context") != "https://schema.org" or not (data.get("@type") or isinstance(data.get("@graph"), list)):
            raise RuntimeError("Invalid Schema.org context/type")
        result.append(data)
    return result

def synchronize_hub_schema(html,url):
    """Align the six rebuilt public hubs with their final head metadata.
    Preserve the Academy ItemList, learning outcomes, source dates and all body HTML.
    Do not overwrite course-specific schema descriptions or author declarations.
    """
    if url[len(BASE):] not in DISCOVERY_HUBS or Page(html).noindex:return html
    page=Page(html)
    match=re.search(r'<title\b[^>]*>(.*?)</title\s*>',html,re.I|re.S)
    desc=[m.get('content','') for m in page.metas if m.get('name')=='description']
    if not match or len(desc)!=1 or not desc[0].strip():raise RuntimeError('Hub metadata missing: '+url)
    title=unescape(match.group(1)).strip()
    pattern=r'(<script\b(?=[^>]*\btype\s*=\s*["\']application/ld\+json["\'])[^>]*>)(.*?)(</script\s*>)'
    def replace(m):
        data=json.loads(m[2])
        if data.get('@type')!='WebPage' or data.get('url')!=url:return m[0]
        data.update(name=title,description=desc[0],publisher={'@id':BASE+'#organization'},isPartOf={'@id':BASE+'#website'})
        crumb=data.get('breadcrumb',{}).get('itemListElement',[])
        if crumb and crumb[-1].get('item')==url:crumb[-1]['name']=title
        return m[1]+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+m[3]
    return re.sub(pattern,replace,html,flags=re.I|re.S)

def ensure_schema(html, url, locale):
    if schema_payloads(html):
        return html
    page=Page(html)
    title_match=re.search(r'<title\b[^>]*>(.*?)</title\s*>',html,re.I|re.S)
    desc=[m.get("content","") for m in page.metas if m.get("name")=="description"]
    if not title_match or len(desc)!=1 or not desc[0].strip():
        raise RuntimeError("Missing source metadata for schema: "+url)
    title=unescape(re.sub(r"<[^>]+>","",title_match.group(1))).strip()
    if not title:raise RuntimeError("Empty title: "+url)
    rel=url[len(BASE):]
    if re.search(r"/unita0[1-4]/$",rel):kind="LearningResource"
    elif rel in {lang+"/"+route+"/" for lang,route in ABOUT.items()}:kind="AboutPage"
    elif rel in {lang+"/"+route+"/" for lang,(route,_) in MAPS.items()}:kind="CollectionPage"
    else:kind="WebPage"
    data={"@context":"https://schema.org","@type":kind,"@id":url+"#content","url":url,"name":title,"description":desc[0],"inLanguage":locale,
          "publisher":{"@id":BASE+"#organization"},"isPartOf":{"@id":BASE+"#website"}}
    return html.replace("</head>",'<script type="application/ld+json" data-ma-schema-baseline="1">'+json.dumps(data,ensure_ascii=False).replace("<","\\u003c")+'</script></head>',1)

def validate_schema(site,pages):
    report=[];titles=set();academy_items=0
    for url,page in pages.items():
        relative=url[len(BASE):]
        html=(site/relative/"index.html").read_text(encoding="utf-8")
        lang_match=re.search(r'<html\b[^>]*\blang=["\']([^"\']+)["\']',html,re.I)
        title_match=re.search(r'<title\b[^>]*>(.*?)</title\s*>',html,re.I|re.S)
        if not lang_match or not title_match:raise RuntimeError("Missing language/title: "+url)
        lang=lang_match.group(1).split("-")[0].lower()
        title=unescape(title_match.group(1)).strip()
        key=(lang,title)
        if not title or key in titles:raise RuntimeError("Missing or repeated title: "+url)
        titles.add(key)
        payloads=schema_payloads(html)
        if not payloads:raise RuntimeError("Missing structured metadata: "+url)
        types=[]
        for data in payloads:
            kind=data.get("@type","@graph");types.extend(kind if isinstance(kind,list) else [kind])
            if "url" in data and data["url"]!=url:raise RuntimeError("Schema URL differs from canonical: "+url)
            if relative in DISCOVERY_HUBS and data.get("@type") in ("WebPage","CollectionPage"):
                desc=next((m.get("content") for m in page.metas if m.get("name")=="description"),None)
                if data.get("name")!=title or data.get("description")!=desc:raise RuntimeError("Stale public hub metadata: "+url)
            if isinstance(data.get("inLanguage"),str) and data["inLanguage"].split("-")[0].lower()!=lang:
                raise RuntimeError("Schema language differs from page: "+url)
            if data.get("@type")=="CollectionPage" and isinstance(data.get("mainEntity"),dict) and data["mainEntity"].get("@type")=="ItemList" and relative in ("it/academy/","en/academy/","es/academia/"):
                entity=data["mainEntity"];entries=entity["itemListElement"]
                card_links=[urljoin(url,a["href"]) for a in page.card_links]
                if entity["numberOfItems"]!=len(entries) or len(entries)!=len(card_links) or len(set(card_links))!=len(card_links):
                    raise RuntimeError("Academy schema cardinality mismatch: "+url)
                if [x["position"] for x in entries]!=list(range(1,len(entries)+1)) or [x["item"]["url"] for x in entries]!=card_links:
                    raise RuntimeError("Academy schema order differs from rendered cards: "+url)
                for entry in entries:
                    item=entry["item"];target=item["url"]
                    if target not in pages or item.get("inLanguage")!=target[len(BASE):].split("/")[0] or not item.get("teaches"):
                        raise RuntimeError("Invalid Academy resource schema: "+target)
                    if "competencyRequired" in item or "coursePrerequisites" in item:
                        raise RuntimeError("Editorial recommendation incorrectly marked mandatory: "+target)
                    if "mentions" in item:
                        recommended=item["mentions"]
                        if recommended.get("url") not in pages or recommended.get("inLanguage")!=item["inLanguage"] or not recommended.get("description"):
                            raise RuntimeError("Invalid recommended learning resource: "+target)
                academy_items+=len(entries)
        report.append({"url":url,"language":lang,"title":title,"schema_types":types,"schema_blocks":len(payloads),"alternate_count":len(page.alternates)})
    if academy_items==0:raise RuntimeError("Academy schema missing")
    return {"public_pages":len(report),"public_pages_with_jsonld":len(report),"schema_blocks":sum(x["schema_blocks"] for x in report),"academy_list_items":academy_items,"pages":report,
            "scope":"Local structural validation, not an external Schema.org validator, Google indexing report or rich-result eligibility test"}

def xml_bytes(root):
    ET.indent(root,space='  ')
    return ET.tostring(root,encoding='utf-8',xml_declaration=True)+b'\n'

def inventory(site):
    result={}
    for path in sorted(site.rglob('index.html')):
        obj=Page(path.read_text(encoding='utf8'))
        if obj.noindex:continue
        url=canonical(path,site)
        declared=[l.get('href') for l in obj.links if l.get('rel')=='canonical']
        if declared!=[url]:raise RuntimeError('Invalid canonical: '+str(path))
        result[url]=obj
    return result

def sitemap_files(pages):
    files={};index=ET.Element('{'+NS+'}sitemapindex')
    for locale in ('common','it','en','es'):
        root=ET.Element('{'+NS+'}urlset')
        for url,page in pages.items():
            group='common' if url==BASE else url[len(BASE):].split('/')[0]
            if group!=locale:continue
            node=ET.SubElement(root,'{'+NS+'}url');ET.SubElement(node,'{'+NS+'}loc').text=url
            for lang,target in sorted(page.alternates.items()):
                if target not in pages:raise RuntimeError('Alternate is missing or noindex: '+target)
                if pages[target].alternates.get(url[len(BASE):].split('/')[0] if url!=BASE else 'x-default')!=url:
                    raise RuntimeError('Alternate is not reciprocal: '+url+' -> '+target)
                ET.SubElement(node,'{'+XHTML+'}link',{'rel':'alternate','hreflang':lang,'href':target})
        name='sitemap-'+locale+'.xml';files[name]=xml_bytes(root)
        ET.SubElement(ET.SubElement(index,'{'+NS+'}sitemap'),'{'+NS+'}loc').text=BASE+name
    files['sitemap-index.xml']=xml_bytes(index)
    return files

def run(site,verify=False,report_path=None):
    from search_intent import plan, apply as apply_intent, audit as audit_intents
    intents=plan()
    for path in sorted(site.rglob('index.html')):
        original=path.read_text(encoding='utf8');updated=enhance(original,path.relative_to(site).as_posix())
        if not Page(updated).noindex:
            match=re.search(r'<html\b[^>]*\blang=["\']([^"\']+)["\']',updated,re.I)
            if not match:raise RuntimeError("Missing html language: "+str(path))
            url=canonical(path,site)
            updated=ensure_schema(updated,url,match.group(1))
            updated=synchronize_hub_schema(updated,url)
            route=url[len(BASE):].rstrip('/')
            if route in intents:updated=apply_intent(updated,intents[route])
        if original!=updated:
            if verify:raise RuntimeError('Final search enhancement missing: '+str(path))
            path.write_text(updated,encoding='utf8')
    pages=inventory(site)
    report=validate_schema(site,pages)
    report['semantic_intelligence']=audit_intents(site)
    print(f"PASS SG02 semantic intelligence: {report['semantic_intelligence']['targets']} mapped targets; {report['semantic_intelligence']['answer_blocks']} source-linked answers; no measured ranking claims")
    robots=(site/"robots.txt").read_text(encoding="utf-8")
    if f"Sitemap: {BASE}sitemap.xml" not in robots or re.search(r"(?mi)^\s*Disallow:\s*/\s*$",robots):
        raise RuntimeError("Project discovery policy invalid")
    descriptions=Counter(m.get('content','') for page in pages.values() for m in page.metas if m.get('name')=='description')
    if sum(descriptions.values())!=len(pages) or '' in descriptions or any(count>1 for count in descriptions.values()):raise RuntimeError('Missing or duplicated public search description')
    expected=[e.text for e in ET.parse(site/'sitemap.xml').findall('.//{'+NS+'}loc')]
    if Counter(expected)!=Counter(pages.keys()):raise RuntimeError('Authoritative sitemap and indexable pages differ')
    seen=set();queue=deque([BASE])
    while queue:
        url=queue.popleft()
        if url in seen or url not in pages:continue
        seen.add(url)
        queue.extend(urlsplit(urljoin(url,href))._replace(query='',fragment='').geturl() for href in pages[url].anchors)
    if seen!=set(pages):raise RuntimeError('Orphan public pages: '+str(sorted(set(pages)-seen)))
    for name,data in sitemap_files(pages).items():
        path=site/name
        if verify:
            if not path.is_file() or path.read_bytes()!=data:raise RuntimeError('Missing/stale language sitemap: '+name)
        else:path.write_bytes(data)
    if report_path:
        report_path.parent.mkdir(parents=True,exist_ok=True)
        report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"PASS IA05 structured discovery: {report['public_pages_with_jsonld']} public pages with JSON-LD; {report['schema_blocks']} blocks; {report['academy_list_items']} Academy entries; local structure/URL/language checks")
    print(f'PASS final search discovery: {len(pages)} canonical/indexable/reachable pages; 4 language sitemaps; reciprocal real translations; no private URLs or invented dates; verify={verify}')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--site',type=Path,required=True);parser.add_argument('--verify-only',action='store_true');parser.add_argument('--report',type=Path)
    args=parser.parse_args();run(args.site,args.verify_only,args.report)
