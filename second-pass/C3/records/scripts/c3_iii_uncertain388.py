#!/usr/bin/env python3
"""Bounded post-notation N404 step: preserve displayed71-zero, store71 alternative."""
import collections,hashlib,json,re
from c3_records import ROOT,OUT,active_path,append_tsv,append_markdown,add_place,event,read_tsv
from c3_i_notation import inverse_file,forward_file,record_changed
from c3_iii_notation import EDITIONS,inventory
CASE=OUT/'knowledge/CHEATSHEET/cases/G025';sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
macro=r'\newcommand{\SourceUncertain}[2]{#1}'
old=r'71^{0}';new=r'\SourceUncertain{71^{0}}{71}'
assert not any(r['id']=='A0003' for r in read_tsv('PLACES_ADDED_BY_RUN.tsv'))
plans=[]
for ed,(base,_,ledger) in EDITIONS.items():
 common=base+'/common.tex';t=active_path(common).read_bytes().decode();assert r'\SourceUncertain' not in t
 lines=t.splitlines(keepends=True);last=next(x for x in reversed(lines) if x.strip());start=t.rfind(last);newline='\r\n' if last.endswith('\r\n') else '\n'
 assert t.count(last)==1 and last.endswith(newline)
 after=last+macro+newline;result=t[:start]+after+t[start+len(last):]
 evidence='N404 definition copied literally from the established contract. Its two-argument expansion is exactly its first argument; the stored second argument contributes no displayed tokens. Existing common.tex bytes and mixed line endings remain untouched.'
 row={'volume':'III','scan page':'388','file':common,'line':str(t.count('\n',0,start)+1),'before':last,'after':after,'kind':'uncertainty macro definition','what the scan shows' if ed=='original' else 'why':evidence,'place':'A0003'}
 plans.append({'edition':ed,'file':common,'before':t,'after':result,'rows':[row]})
 rel=base+'/sections/'+('agm_384_391.tex' if ed=='original' else 'AGM11OPEN_CONTINUATION12_383_388.tex')
 t=active_path(rel).read_bytes().decode();assert t.count(old)==1 and new not in t;start=t.index(old);result=t[:start]+new+t[start+len(old):]
 evidence='Native388 fifth raised-sign candidate after71 in the a-four-prime row is only a broken thin vertical trace; same-copy grey shows no raised mark. The two readers cannot count a readable oval there. N404 retains the existing displayed71-zero and stores71 without a raised sign as the alternative. First four table zero signs are separately readable and unchanged; the native52-minute value stays as printed.'
 row={'volume':'III','scan page':'388','file':rel,'line':str(t.count('\n',0,start)+1),'before':old,'after':new,'kind':'doubt marked without display change','what the scan shows' if ed=='original' else 'why':evidence,'place':'A0003'}
 plans.append({'edition':ed,'file':rel,'before':t,'after':result,'rows':[row]})
for p in plans:
 assert inverse_file(p['after'],p['rows'])==p['before'];assert forward_file(p['before'],p['rows'])==p['after']
 assert re.findall(r'\\SourceLeaf\{\d+\}',p['before'])==re.findall(r'\\SourceLeaf\{\d+\}',p['after'])
for p in plans:
 assert active_path(p['file']).read_bytes().decode()==p['before']
 dest=OUT/'repo'/p['file'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p['after'].encode())
 append_tsv(EDITIONS[p['edition']][2],p['rows']);record_changed(p['file'],'C3 III N404: explicit retained doubt at native388, literal display identity')
original=next(p for p in plans if p['edition']=='original' and '/sections/' in p['file'])
append_tsv('PLACES_ADDED_BY_RUN.tsv',{'id':'A0003','volume':'III','scan page':'388','file (under repo/)':'repo/'+original['file'],'line':original['rows'][0]['line'],'kind':'unresolved raised-sign trace encountered in zero/ring census','what the note says':r'The principal trace after\(71\) in the \(a^{\prime\prime\prime\prime}\) row does not decide a raised zero; the grey witness shows no raised sign. Retain the existing display\(71^{0}\) under N404, alternative\(71\).','note file':'knowledge/CHEATSHEET/cases/G025/case.md'})
append_tsv('DOUBTS.tsv',{'volume':'III','scan page':'388','place':'a-four-prime table row, fifth raised-sign candidate','the readings the ink allows':r'\(71^{0}\);\(71\) with no raised sign','why it does not decide':'Principal native shows only a thin broken trace; same-copy grey no visible raised mark. Neither determines a closed zero contour. The prior displayed reading is preserved and the absence alternative stored.','place id':'A0003'})
add_place('A0003',r'The principal crop shows a thin broken vertical trace after\(71\), without a readable oval; the corresponding grey row has no visible raised mark. Both iii_pages and iii_notation opened those exact crops. The first four table signs are readable zeros. The fifth existing\(71^{0}\) display remains literal through\(\SourceUncertain{71^{0}}{71}\); the alternative records the absent mark.','doubt kept','carried into English and German','iii_pages',checked='iii_notation')
for ed in EDITIONS:
 append_tsv('NOTATION_APPLIED.tsv',{'volume':'III','edition':ed,'section':'AGM table on388 / unresolved71','printed sign':'unresolved broken raised trace in principal, absent sign in grey','the scan pages looked at':'388','the LaTeX form':new,'the row of NOTATION.tsv':'N404','occurrences changed':'1','place ids':'A0003 P0803 P0799 P0801'})
receipt={'status':'applied after notation transaction','exact display identity':r'\SourceUncertain{71^{0}}{71} expands literally to71^{0}; macro body#1','reader':'iii_pages','checker':'iii_notation','files':[]}
for p in plans:
 now=active_path(p['file']).read_bytes().decode();assert now==p['after']
 receipt['files'].append({'edition':p['edition'],'file':p['file'],'before sha256':sha(p['before']),'after sha256':sha(now),'exact fragments':p['rows'],'inverse recovered notation-final preimage':inverse_file(now,p['rows'])==p['before'],'forward recovered current bytes':forward_file(p['before'],p['rows'])==now})
(CASE/'uncertain388_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
# Refresh notation certificate against current bytes, removing exactly this later step first.
notation=json.loads((CASE/'notation_applied_receipt.json').read_text());post={p['file']:p for p in plans};certs=[]
ledgers={ed:read_tsv(spec[2]) for ed,spec in EDITIONS.items()}
for item in notation['file certificates']:
 rel=item['file'];current=active_path(rel).read_bytes().decode();historical=inverse_file(current,post[rel]['rows']) if rel in post else current
 assert sha(historical)==item['after sha256']
 ed=item['edition'];ledger=EDITIONS[ed][2]
 rows=[r for r in ledgers[ed] if r['volume']=='III' and r['file']==rel and r['kind']=='notation' and (r.get('what the scan shows') or r.get('why','')).startswith('C3 III notation family ')]
 prior=inverse_file(historical,rows);assert sha(prior)==item['before sha256'];assert forward_file(prior,rows)==historical
 certs.append({'edition':ed,'file':rel,'actual final sha256':sha(current),'notation-final sha256':sha(historical),'notation-preimage sha256':sha(prior),'post-notation step':'A0003/N404 exact fragment reversed first' if rel in post else 'none','notation fragments':len(rows),'inverse and forward exact':True})
# Target common files have no notation candidates; still certify their N404 steps separately.
extras=[{'edition':p['edition'],'file':p['file'],'actual final sha256':sha(p['after']),'post-notation preimage sha256':sha(p['before']),'post-notation step':'A0003/N404 macro only; not a notation-candidate file'} for p in plans if p['file'] not in {x['file'] for x in certs}]
actual={}
for ed in EDITIONS:
 _,items,_=inventory(ed);actual[ed]=dict(collections.Counter(x['family'] for x in items));assert actual[ed]=={'zero-retained':328}
final={'scope':'Current final source bytes after main notation and explicit N404 step; retained388 atom is one unresolved candidate, not print-confirmed','notation file certificates':certs,'additional macro file certificates':extras,'actual lexical residual':actual,'physical zero selections':328,'witness-supported zero selections':327,'unresolved candidates':1,'post-notation receipt':'uncertain388_receipt.json'}
(CASE/'final_source_certificate.json').write_text(json.dumps(final,indent=2)+'\n')
event('C3-III-N404-388','iii_notation','Applied N404 in all3 editions after notation: one literal displayed71-zero cell and one macro definition per edition. Exactly6 files reverse and replay. Final source certificate explicitly removes this post-notation step before reversing all notation fragments, then verifies each current file hash. No other glyph or table value changed.','computation or formal certificate')
append_markdown('OPEN_DECISIONS.md','\n\n### Native388 retained uncertainty\n\nAfter the complete notation census, A0003 stores the ambiguous raised trace after71 with the established N404 two-argument macro. The macro expands literally to its first argument, so the existing displayed71-zero remains byte-identical after expansion. The alternative stores71 without a raised sign. This one sign is excluded from print-confirmed zero totals. The main transaction has328 selected zero atoms per edition,327 with the stated witness support, plus this one retained doubt. G025/final_source_certificate.json reverses the explicit post-notation step before its notation reconstruction.\n')
print('ALL III EDITION SOURCE WRITES COMPLETE',len(certs),'notation files +',len(extras),'additional macro files')
