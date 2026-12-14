#!/usr/bin/env python3
"""Independent raised-counterpart and raw-fragment audit; writes evidence only."""
import collections,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import c3_iv_apply_notation as tx
from c3_records import event

D=tx.D
sha=lambda x:hashlib.sha256(x.encode('utf-8')).hexdigest()
I={ed:tx.current_inventory(ed,None) for ed in tx.EDITIONS}
O={(r['page'],r['ordinal']):r for r in I['original'][1] if not tx.prime(r['family'])}
assert len(O)==1084
MAPS={
 'english':{
 227:[(r'\text{atque}',r'\text{and}')],262:[(r'\text{sive}',r'\text{or}')],
 274:[(r'\text{und für}',r'\text{and for}')],
 283:[(r'\text{u.\,s.\,w.}',r'\text{etc.}'),(r'\text{u.\,s.\,w}',r'\text{etc}')],284:[(r'\text{u.\,s.\,w.}',r'\text{etc.}')],
 339:[(r'\text{Breite von Inselsberg}',r'\text{Latitude of Inselsberg}'),
      (r'\text{Azimuth der Seite Inselsberg-Brocken}',r'\text{Azimuth of the side Inselsberg-Brocken}')]
 },
 'german':{
 227:[(r'\text{atque}',r'\text{und}')],262:[(r'\text{sive}',r'\text{oder}')],
 283:[(r'\text{u.\,s.\,w.}',r'\text{usw.}'),(r'\text{u.\,s.\,w}',r'\text{usw}')],284:[(r'\text{u.\,s.\,w.}',r'\text{usw.}')],
 339:[(r'\text{Azimuth der Seite Inselsberg-Brocken}',r'\text{Azimut der Seite Inselsberg-Brocken}')]
 }}
checks=[];phantoms=[]
for ed in ['english','german']:
 T={(r['page'],r['ordinal']):r for r in I[ed][1] if not tx.prime(r['family'])}
 assert O.keys()==T.keys()
 for k,a in O.items():
  b=T[k]
  assert a['old']==b['old'] and a['hidden']==b['hidden']
  old=I['original'][0][a['file']][a['math start']:a['math end']]
  target=I[ed][0][b['file']][b['math start']:b['math end']]
  pre=old[:a['start']-a['math start']];end=old[:a['end']-a['math start']]
  transformed=old;used=[]
  for x,y in MAPS[ed].get(k[0],[]):
   if x in old:used.append({'source':x,'target':y,'occurrences':old.count(x)})
   transformed=transformed.replace(x,y);pre=pre.replace(x,y);end=end.replace(x,y)
  assert transformed==target,(ed,k,'entire span differs')
  assert len(pre)==b['start']-b['math start']
  assert len(end)==b['end']-b['math start']
  checks.append({'edition':ed,'leaf':k[0],'ordinal':k[1],
      'source file':a['file'],'target file':b['file'],
      'source current range':[a['start'],a['end']],'target current range':[b['start'],b['end']],
      'source math SHA-256':sha(old),'target math SHA-256':sha(target),
      'literal text maps':used,'exact selected atom':a['old'],'hidden':a['hidden']})
for ed in tx.EDITIONS:
 f,rs=I[ed]
 h=[r for r in rs if not tx.prime(r['family']) and r['hidden']]
 assert [(r['page'],r['ordinal']) for r in h]==[(44,8),(44,9),(256,6)]
 phantoms.append({'edition':ed,'exact hidden positions':[(r['page'],r['ordinal']) for r in h]})
 r=next(r for r in rs if not tx.prime(r['family']) and r['page']==481 and r['ordinal']==8)
 assert r['old']=='^{0}'
 span=f[r['file']][r['math start']:r['math end']]
 assert span==r'\(28^{0}\)'
 assert f[r['file']][r['math start']-11:r['math start']]==r'\(301\)&' or r'\(301\)&' in f[r['file']][r['math start']-12:r['math start']]
 assert f[r['file']][r['math end']:r['math end']+12]==r'&\(3.791\)&' or f[r['file']][r['math end']:r['math end']+12].startswith(r'&\(3.791\)&')

initial,final,phases,residual,maprows=tx.compile_plan()
file_checks=[];phase_count=0
for phase in phases:
 for p in phase['files']:
  old=p['before'];new=p['after'];rows=p['rows']
  # Independently replay the literal recorded fragments in their recorded order.
  current=old
  for row in rows:
   assert row['before']!=row['after']
   assert row['before'] in current
   current=current.replace(row['before'],row['after'],1)
  assert current==new,(p['file'],p['family'],'forward replay')
  current=new
  for row in reversed(rows):
   assert row['after'] in current
   current=current.replace(row['after'],row['before'],1)
  assert current==old,(p['file'],p['family'],'inverse replay')
  assert old.count('\r\n')==new.count('\r\n')
  assert old.count('\n')==new.count('\n')
  assert tx.LEAF.findall(old)==tx.LEAF.findall(new)
  if p['family']=='absent481':
   assert len(rows)==1 and rows[0]['before']==r'\(28^{0}\)' and rows[0]['after']==r'\(28\)'
  file_checks.append({'edition':p['edition'],'family':p['family'],'file':p['file'],
      'before SHA-256':sha(old),'after SHA-256':sha(new),'literal fragments':len(rows),
      'independent exact forward replay':True,'independent exact inverse replay':True})
  phase_count+=len(rows)
expected=tx.summary(initial,final,phases,residual)
assert expected==json.loads((D/'notation_dry_run.json').read_text())
report={'worker':'iv_figures','volume':'IV','status':'independent dry-run inspection complete; no edition writes',
        'counterpart check':'Each of 1084 ordered raised-sign positions is matched to both targets by the entire exact math span plus explicit existing text-word substitutions. Transformed prefix lengths place the same selected atom at the exact target offset. No whitespace folding or mathematical rewriting is used.',
        'raised counterpart pairs':len(checks),'counterpart mappings':checks,'phantom check':phantoms,
        'absence481':'All three actual selected spans are exactly \\(28^{0}\\), bounded by the table cells \\(301\\) and \\(3.791\\). The final phase contains precisely \\(28^{0}\\) to \\(28\\) in each edition.',
        'raw-fragment phase checks':file_checks,'total phase fragments':phase_count,
        'summary matches saved dry run':True,'whole-file input hashes':{k:sha(v) for k,v in initial.items()},
        'current-byte independent check after application':'pending actual mutation; this preview establishes the projected transaction only'}
(D/'notation_preview_independent_iv_figures.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
event('C3-IV-NOTATION-PREVIEW-INDEPENDENT-iv_figures','iv_figures',
      'Independently inspected the IV notation transaction and saved dry run. The2168 source-target raised-sign pairs match whole math spans under explicit existing text-word maps and exact selected-atom offset transport; the3 phantom positions per edition agree. The481 final phase touches only the exact28 cell between301 and3.791. All projected raw fragments replay forward/inverse with unchanged SourceLeaf and newline sequences. Exact evidence is in G028/notation_preview_independent_iv_figures.json. No edition mutation; final current-byte comparison remains pending.',kind='computation or formal certificate')
print({'raised counterpart pairs':len(checks),'phase fragments':phase_count,'phase file checks':len(file_checks),'unique changed files':expected['unique changed files']})
