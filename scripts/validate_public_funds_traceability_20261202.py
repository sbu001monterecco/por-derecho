"""Read-only source and accessibility checks; not a publication command."""
import json, pathlib, re, sys, unittest
from html.parser import HTMLParser
ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT/"ops/continuity/PD_PUBLIC_FUNDS_20261202_REVIEW.json").read_text(encoding="utf-8"))
DATA = json.loads((ROOT/"assets/data/public-funds-institutional-events-v1.json").read_text(encoding="utf-8"))
MARK = 'id="pd-public-funds-20261202"'
KEYS = ("chain","timeline","matrix","money","property","access")
class NewSection(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active=False; self.depth=0; self.links=[]; self.ids=[]; self.headers=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=="section" and attrs.get("id")=="pd-public-funds-20261202":
            self.active=True; self.depth=1
        elif self.active and tag=="section": self.depth+=1
        if self.active:
            if "id" in attrs: self.ids.append(attrs["id"])
            if tag=="a" and "href" in attrs: self.links.append(attrs["href"])
            if tag=="th" and attrs.get("scope") in ("row","col"): self.headers+=1
    def handle_endtag(self,tag):
        if self.active and tag=="section":
            self.depth-=1
            if self.depth==0: self.active=False
def mod(s,key):
    a="<!-- pdpf:"+key+":begin -->"; b="<!-- pdpf:"+key+":end -->"
    assert s.count(a)==1 and s.count(b)==1
    return s.split(a,1)[1].split(b,1)[0]
class Review(unittest.TestCase):
    def test_data(self):
        self.assertEqual(len(DATA["events"]),17)
        self.assertEqual(len({(e[0],e[1],e[2]) for e in DATA["events"]}),17)
        for e in DATA["events"]:
            self.assertIn(e[3], DATA["states"])
            self.assertTrue(e[4] and e[5])
            self.assertIn(e[6], set(DATA["sources"])|set(DATA["routes"]))
        self.assertEqual([r[2] for r in DATA["financial"]],[11469714,6573703.10,3440914.20])
        self.assertIsNone(DATA["actual_payment"]); self.assertIsNone(DATA["certified_erdf"]); self.assertIsNone(DATA["overlap"])
        self.assertEqual(DATA["employment_commitment"],60)
        self.assertAlmostEqual(6573703.10-6570713.56,DATA["ricpe_difference"],places=2)
    def test_pages(self):
        self.assertEqual(len(MANIFEST["pages"]),27)
        self.assertEqual(len(set(MANIFEST["pages"])),27)
        hubs={l:(ROOT/p).read_text(encoding="utf-8") for l,p in {"en":"en/institutional-records/index.html","es":"es/registros-institucionales/index.html"}.items()}
        for path in MANIFEST["pages"]:
            p=ROOT/path; s=p.read_text(encoding="utf-8")
            self.assertEqual(s.count(MARK),1,path)
            self.assertIn("public-funds-traceability-v1.css",s,path)
            parser=NewSection();parser.feed(s)
            self.assertEqual(len(parser.ids),len(set(parser.ids)),path)
            for href in parser.links:
                if href.startswith(("http://","https://","#")): continue
                rel,_,fragment=href.partition("#"); t=(p.parent/rel).resolve()
                self.assertTrue(t==ROOT or ROOT in t.parents, (path,href))
                if t.is_dir(): t=t/"index.html"
                self.assertTrue(t.is_file(),(path,href))
                if fragment and t.suffix==".html": self.assertIn('id="'+fragment+'"',t.read_text(encoding="utf-8"),(path,href))
            lang=path.split("/")[0]
            if lang in hubs:
                for key in KEYS:
                    if "<!-- pdpf:"+key+":begin -->" in s: self.assertEqual(mod(s,key),mod(hubs[lang],key),(path,key))
            snippet=s[s.index(MARK):]
            # limit scan to the added section by counting the nested section tags
            pos=0; depth=1
            for tag in re.finditer(r"</?section\b[^>]*>",snippet,re.I):
                depth+= -1 if tag.group().startswith("</") else 1
                if depth==0: pos=tag.end(); break
            self.assertGreater(pos,0,path)
            block=snippet[:pos]
            self.assertNotRegex(block,r"(?i)(?:mail\.google\.com|drive\.google\.com|docs\.google\.com|@monterecco\.com|\b[XYZ]\d{7}[A-Z]\b)")
        for lang,s in hubs.items():
            for k in KEYS: self.assertIn('id="pdpf-'+k+'"',s)
            self.assertEqual(s.count("data-pdpf-row="),17)
            self.assertIn('aria-live="polite"',s)
        for path,old in [("en/ricpe-hnt-gc836-traceability/index.html","if EU/ERDF financing existed"),("es/ricpe-hnt-gc836-trazabilidad/index.html","si existió financiación UE/FEDER")]:
            self.assertNotIn(old,(ROOT/path).read_text(encoding="utf-8"))
    def test_gates(self):
        self.assertEqual(MANIFEST["protected_merge"],"HOLD")
        self.assertEqual(MANIFEST["live_deployment"],"HOLD")
    def test_paired_event_index(self):
        import hashlib, html
        events=DATA['event_index']
        self.assertEqual(len(events), len(DATA['events']))
        self.assertEqual(sum(r['source_kind']=='clearance_pending' for r in events.values()), 10)
        h=hashlib.sha256((ROOT/'assets/data/public-funds-institutional-events-v1.json').read_bytes()).hexdigest()
        self.assertEqual(h, MANIFEST['current_reconciliation']['event_index_sha256'])
        paths={}
        for i,event in enumerate(DATA['events']):
            key=hashlib.sha256(json.dumps(event[:3],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()[:10]
            uid='pdpf-'+event[0].replace('-','')+'-'+key
            record=events[uid]
            self.assertEqual(record['pointer'], '/events/'+str(i))
            self.assertEqual((record['state'],record['source_key']),(event[3],event[6]))
            self.assertEqual(record['source_kind']=='clearance_pending',event[6]=='review')
            for n,language in enumerate(('en','es')):
                pair=record['anchors'][language]
                for kind in ('timeline','matrix'):
                    anchor=uid+'-'+kind
                    self.assertEqual(pair[kind],language+'/'+DATA['routes']['hub'][n]+'/#'+anchor)
                    relative=pair[kind].partition('#')[0]+'index.html'
                    self.assertIn(relative, MANIFEST['pages'])
                    if relative not in paths:
                        paths[relative]=(ROOT/relative).read_text(encoding='utf-8')
                    document=paths[relative]
                    self.assertEqual(document.count('id="'+anchor+'"'),1)
                    row=document.split('id="'+anchor+'"',1)[1].split('</li>' if kind=='timeline' else '</tr>',1)[0]
                    self.assertIn(event[4+n],html.unescape(row))
                    self.assertIn('href="../../'+pair['matrix' if kind=='timeline' else 'timeline']+'"',row)
                    self.assertIn('href="../../'+record['anchors'][('es','en')[n]][kind]+'"',row)
                    if record['source_kind']=='clearance_pending':
                        self.assertIn('class="pdpf-review"',row)
                        self.assertNotIn('href="http',row)
        self.assertEqual(DATA['status'], 'REVIEW_ONLY')
        for path in MANIFEST['current_reconciliation'].get('legacy_registry_numbers_withheld',[]):
            self.assertNotRegex((ROOT/path).read_text(encoding='utf-8'),r'(?i)REGAGE\d{2}e\d+')

if __name__=="__main__": unittest.main()
