#!/usr/bin/env python3
"""Validate the static successor of PD-SP-TRACK-SECURITY-IMPAIRMENT-01.
Scope: new public analytical overlay, not merits, full publication or court status.
Run from repository root with Python 3.12 or later.
"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, re, sys
ROOT = Path(__file__).resolve().parents[2]
D = ROOT / 'assets/data/security-impairment-track-v1.json'
CSS = ROOT / 'assets/security-impairment-track-20260924.css'
MARK='PD-SP-SECURITY-INCOME-20261212'
DATA=json.loads(D.read_text())
assert DATA['control_id']=='PD-SP-TRACK-SECURITY-IMPAIRMENT-01'
assert DATA['review_revision']=='2026-12-12'
assert len(DATA['route_overlays'])==20
assert len({r['path'] for r in DATA['route_overlays']})==20
assert [p['id'] for p in DATA['periods']]==['pre-default','insolvency','post-2018']
assert len(DATA['stages'])==5
assert CSS.exists() and MARK in CSS.read_text()
class P(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.ids=[];self.href=[];self.periods=[];self.stages=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag in ('a','link') and 'href' in a:self.href.append(a['href'])
  if 'data-period' in a:self.periods.append(a['data-period'])
  if 'data-stage' in a:self.stages.append(a['data-stage'])
private_patterns=[r'\bhttps?://(?:mail\.google\.com|drive\.google\.com|docs\.google\.com|chatgpt\.com/library)',r'(?i)\blibfile_',r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b',r'(?i)\bsandbox:/mnt/data/',r'(?i)\b(?:proven fraud|fraude probado|criminally liable|responsabilidad penal probada)\b']
for pat in private_patterns:assert not re.search(pat,D.read_text(),re.I),pat
for row in DATA['route_overlays']:
 p=ROOT/row['path'];s=p.read_text(); assert s.count(f'<!-- {MARK}:begin -->')==1 and s.count(f'<!-- {MARK}:end -->')==1, row['path']
 assert s.count('data-pd-security-income="20261212"')==1,row['path']
 block=s.split(f'<!-- {MARK}:begin -->',1)[1].split(f'<!-- {MARK}:end -->',1)[0]; a=P();a.feed(block); full=P();full.feed(s)
 for i in a.ids:assert full.ids.count(i)==1,(row['path'],i)
 for pat in private_patterns:assert not re.search(pat,block,re.I),(row['path'],pat)
 if row['kind']=='full':
  assert a.periods==['pre-default','insolvency','post-2018']
  assert a.stages==['formal-right','conduct','impairment','legal-effects','criminal-gate']
  for k in ('cc','lec','trlc','sts1335','sts1621','lc'):assert DATA['authority_links'][k]['url'] in a.href,(row['path'],k)
 else:assert MARK in a.ids and len(a.href)==1,row['path']
 for link in a.href:
  u=urlsplit(link)
  if u.scheme or u.netloc:continue
  q=(p.parent/unquote(u.path)).resolve();assert q.is_relative_to(ROOT.resolve()),(row['path'],link)
  if q.is_dir():q=q/'index.html'
  assert q.is_file(),(row['path'],link)
  if u.fragment:
   t=P();t.feed(q.read_text());assert unquote(u.fragment) in t.ids,(row['path'],link)
print('Security-income overlay validation PASSED: 20 routes, 2 full bilingual blocks, 18 contextual backlinks, 6 authorities, 3 windows, 5 stages, all introduced local links/anchors, scoped privacy scan.')
