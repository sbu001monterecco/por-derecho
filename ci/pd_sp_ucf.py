"""Exercise the approved public data and reader. No credential or private endpoint is used."""
from pathlib import Path
import hashlib,json,sys,time,re,urllib.request,urllib.error
digest=lambda raw:hashlib.sha256(raw).hexdigest()
def canonical(x):
 return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
pins=json.loads(Path('publication-manifests/PD-SP-UCF-20261215-001.json').read_text())
data_path='assets/sun-park-36/rag.json'
live='--live' in sys.argv
base='https://sbu001monterecco.github.io/por-derecho/'
def get(path):
 if not live:return Path(path).read_bytes()
 url=base+path.removesuffix("index.html")
 for step in range(14):
  try:
   with urllib.request.urlopen(url,timeout=22) as r:
    assert r.url==url and r.status==200
    content=r.read()
    if digest(content)==pins['files'][path]:
     time.sleep(.48)
     return content
  except urllib.error.HTTPError as e:
   if e.code==429:time.sleep(min(int(e.headers.get('Retry-After') or '45'),100))
   elif e.code not in (404,502,503,504):raise
  except (TimeoutError,urllib.error.URLError):pass
  time.sleep(12)
 raise ValueError('Live hash unavailable for '+path)
data=get(data_path)
assert digest(data)==pins['files'][data_path]
d=json.loads(data)
proof=d.pop('sha256')
assert digest(canonical(d))==proof and d['access']=='public'
g=d['unitary'];nodes=g['nodes']
assert len(g['folios'])==len(set(g['folios']))==262 and len(nodes)==200 and len(g['actors'])==28
assert g['registers']==130
assert all(e['from'] in nodes and e['to'] in nodes and e['source']==nodes[e['from']]['source'] and e['grade'] and e['inverse'] for e in g['edges'])
assert all(m['Master_ID'] in nodes for m in json.loads(Path('assets/data/proceedings-master-public-v1.json').read_text())['records'])
assert digest(Path('archive/PROCEEDINGS_MASTER_REGISTER.csv').read_bytes())==json.loads(Path('assets/data/proceedings-master-public-v1.json').read_text())['canonical_source_sha256']
def screen(s):
 assert not re.search(r'(?i)mail\.google|docs\.google|drive\.google|@monterecco|regage\d+|lexnet|libfile_|[0-9]{17,}|gitlab.com/|/private/|(?:^|\W)NIG\b',s)
screen(canonical(g).decode())
for path,pin in pins['files'].items():
 if path==data_path:continue
 if not path.endswith('/index.html'):
  assert digest(Path(path).read_bytes())==pin,path
  continue
 raw=get(path)
 assert digest(raw)==pin,path
 html=raw.decode()
 assert html.count('<!--pd-ucf-open-->')==html.count('<!--pd-ucf-close-->')==1
 block=html.split('<!--pd-ucf-open-->')[1].split('<!--pd-ucf-close-->')[0]
 screen(block)
 assert digest(block.encode())==pins['panels'][path]
 if '/sun-park-36/' in path:
  lang=path[:2]
  model=json.loads(re.search(r'<script id="uc-graph" type="application/json">(.*?)</script>',block,re.S)[1])
  assert model['edges'] and set(model['nodes'])==set(nodes)
  # A positional table previously shifted context into the review category.
  names=block.split('const rel={',1)[1].split('const edgeLabel=',1)[0]
  labels=dict(re.findall(r"\b(\w+):t\('([^']+)','[^']+'\)",names))
  keys={e[field] for e in g['edges'] for field in ('type','inverse')}
  assert keys<=labels.keys() and len(labels)==42
  assert [labels[x] for x in ('same_actor','context','context_for','review','ordered','opposes','notice')]==[
   'actor in common','context','context for','requests scrutiny of','orders action on','opposes','records receipt']
  groups=json.loads(re.search(r'const historicalKind=(\{.*?\});',block)[1])
  from collections import Counter
  assert {str(n) for n in g['folios']}==groups.keys()
  assert groups['8584']=='A' and groups['8653']==groups['8654']=='C'
  assert Counter(groups.values())=={'A':220,'F':40,'C':2}
  assert json.loads(re.search(r'const planCounts=(\[.*?\]);',block)[1])==[27,20,28,16,28,32,32,23,14]
  assert 'facilitación alegada por' in names and 'posible facilitación' not in names
  for k,n in nodes.items():
   if 'text' in n:
    for field in ('title','text','counter'):assert model['nodes'][k][field]==n[field][lang],k
print('PASS',len(pins['panels']),'public pages',len(g['edges']),'edges',proof,flush=True)


if "--source" in sys.argv:sys.exit(0)
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json, threading, os, http.server, functools, sys, traceback
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler); threading.Thread(target=srv.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(srv.server_port)
if live:base="https://sbu001monterecco.github.io/por-derecho"
reports=[]
with sync_playwright() as p:
 b=p.chromium.launch()
 for host in ['p']:
  for lang in ['en','es']:
   for width,height in [(390,844),(1400,940),(320,800)]:
    page=b.new_page(viewport=dict(width=width,height=height),has_touch=width<720)
    page.set_default_timeout(12500)
    errs=[];page.on('pageerror',lambda err:errs.append(str(err)))
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
    url=base+'/'+lang+'/sun-park-36/'
    try:
     assert page.goto(url,wait_until="domcontentloaded").ok
     assert page.locator('#tiles .tile').count()==159
     assert page.locator('#list .record').count()==30
     assert page.locator('#uc-tabs button').count()==7,errs
     assert page.locator('#uc-pick option').count()==200
     page.locator('#uc-reader').scroll_into_view_if_needed()
     page.evaluate("document.querySelector('#uc-reader').scrollIntoView({block:'start'})")
     
     page.locator('.uc-compare summary').click()
     assert page.locator('.uc-compare button').count()==14
     page.locator('.uc-compare summary').click()
     for key,label in [('DEC-05',('opposes','se opone a')),('SEP-16',('orders action on','ordena actuar sobre')),('TF-APP-004',('context','contexto'))]:
      page.locator('#uc-pick').select_option(key)
      names=page.locator('#uc-detail details button small').all_text_contents()
      assert any(n.startswith(label[lang=='es']+' ·') for n in names) and all('undefined' not in n for n in names)
     page.locator('#uc-clear').click()
     page.locator('#uc-filter').fill('1126')
     assert page.locator('#uc-pick option').count()>=1
     page.locator('#uc-clear').click()
     page.locator('#uc-area').select_option('VAL')
     assert 0<page.locator('#uc-pick option').count()<20
     page.locator('#uc-pick').select_option('VAL-CIV-001')
     assert '1859' in page.locator('#uc-detail').inner_text()
     page.locator('#uc-clear').click()
     over=[]
     for m in ['map','time','who','folio','chain','test','money']:
      page.locator('[data-mode="'+m+'"]').first.click()
      over.append([m,page.locator('#uc-reader').evaluate('x=>x.scrollWidth-x.clientWidth')])
      if m=='time':assert page.locator('.uc-timeline tr').count()>10
      if m=='who':
       assert page.locator('#uc-panel select option').count()==28
       page.locator('#uc-panel select').select_option('PD-SP-O-0029')
       assert 'Bankia' in page.locator('#uc-detail').inner_text()
      if m=='folio':
       assert page.locator('#uc-panel select option').count()==262
       for n in [8584,8588,8718,8541,8712]:page.locator('#uc-panel select').select_option(str(n));assert str(n) in page.locator('#uc-panel h3').inner_text()
       page.locator('#uc-panel select').select_option('8584')
       page.locator('#uc-panel details summary').first.click()
       assert page.locator('#uc-panel details button[aria-label]').count()==20
       page.locator('#uc-panel details button[aria-label="Finca 8588"]').click()
       assert '8588' in page.locator('#uc-panel h3').inner_text()
       expect(page.locator('#uc-panel img')).to_have_js_property('naturalWidth',1122,timeout=14000)
      if m=='chain':
       first=page.locator('#uc-panel .uc-point').first.inner_text()
       page.locator('#uc-panel > button').first.click()
       assert page.locator('#uc-panel .uc-point').first.inner_text()!=first
      if m=='test':assert page.locator('.uc-checks button').count()==6
     page.goto(url+'#uc-GC-CRI-008')
     expect(page.locator('#uc-detail h3')).to_contain_text('1901')
     assert not errs,errs
     assert all(v<=2 for _,v in over),over
     reports.append([host,lang,width,'pass',over])
    except Exception as e:print(host,lang,width,str(e)[:240],errs[:3],flush=True);reports.append([host,lang,width,'fail',str(e)[:280]])
    page.close()
 for lang,slug in [('en','master-proceedings-register'),('es','registro-maestro-procedimientos')]:
  page=b.new_page(viewport=dict(width=390,height=844))
  page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
  assert page.goto(base+'/'+lang+'/'+slug+'/#record-TF-APP-004',wait_until='domcontentloaded').ok
  row=page.locator('tr[data-master-id="TF-APP-004"]')
  row.wait_for(timeout=30000)
  assert '1126/2026' in row.inner_text() and 'UNVERIFIED' not in row.inner_text()
  assert row.locator('a.pd-detail[href$="#uc-TF-APP-004"]').count()==1
  assert page.locator('[data-isolation-master-id]').count()==106
  assert row.locator('[data-isolation-master-id]').count()==0
  page.close()
 b.close()
srv.shutdown()
print(reports)
print(len(reports),sum(r[3]=='pass' for r in reports))
sys.exit(any(r[3]!='pass' for r in reports))
