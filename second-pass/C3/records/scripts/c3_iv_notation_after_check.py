#!/usr/bin/env python3
"""Independent actual-byte check against the previously saved IV preview."""
import collections,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import OUT,active_path,event
from c3_iv_notation import inventory
D=OUT/'knowledge/CHEATSHEET/cases/G028'
prior=json.loads((D/'notation_preview_independent_iv_figures.json').read_text())
expected=dict(prior['whole-file input hashes'])
last={}
for r in prior['raw-fragment phase checks']:
 expected[r['file']]=r['after SHA-256'];last[r['file']]=r
assert len(last)==613
rows=[]
for rel,wanted in expected.items():
 p=active_path(rel);actual=hashlib.sha256(p.read_bytes()).hexdigest()
 assert actual==wanted,(rel,wanted,actual)
 rows.append({'file':rel,'actual current SHA-256':actual,'matches independently projected SHA-256':True,
              'notation changed this file':rel in last})
counts={};absent=[]
for ed in ['original','english','german']:
 files,items,_=inventory(ed)
 counts[ed]=dict(collections.Counter(r['family'] for r in items))
 assert counts[ed]=={'zero-retained':804,'ring-retained':279}
 rel=('original-language/volume-IV/sections/abrisse_481.tex' if ed=='original' else 'translations/volume_IV/'+ed+'/sections/abrisse_481.tex')
 text=files[rel]
 marker=r'\(301\)&\(28\)&\(3.791\)&'
 assert text.count(marker)==1 and r'\(301\)&\(28^{0}\)' not in text
 line=next(s for s in text.splitlines() if marker in s)
 absent.append({'edition':ed,'file':rel,'exact current row':line,'exact retained selected cell':r'\(28\)'})
receipt={'worker':'iv_figures','volume':'IV','status':'actual current files independently checked after application',
 'basis':'The previously saved independent preview projected each phase before mutation and replayed every raw fragment in both directions. The actual current bytes of every physical input file now match the corresponding saved projected hash, including all613 notation-changed paths. The actual current graph is also independently inventoried.',
 'current files checked':len(rows),'notation changed files checked':len(last),'files':rows,
 'actual residual candidates':counts,'exact481currentrows':absent,
 'prior preview receipt SHA-256':hashlib.sha256((D/'notation_preview_independent_iv_figures.json').read_bytes()).hexdigest(),
 'native readings':'The separate paired-native receipts remain the glyph evidence; this check adds no new native or PDF reading credit.',
 'edition writes by this checker':False}
(D/'notation_actual_after_independent_iv_figures.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
event('C3-IV-NOTATION-ACTUAL-AFTER-INDEPENDENT-iv_figures','iv_figures',
 'After the stable mutation signal, independently read all current IV physical input bytes and compared them to the pre-application projected hashes: all613 notation-changed paths and all unchanged input files agree. Actual residual inventories are804 zero atoms and279 rings per edition. All three live481 rows contain the exact bare28 cell between301 and3.791. The prior independent raw-fragment inverse certificate is thereby bound to the actual current files. Exact current hashes and rows are in G028/notation_actual_after_independent_iv_figures.json. No source edits or PDF reading credit.',kind='computation or formal certificate')
print({'all current input paths checked':len(rows),'changed paths checked':len(last),'actual inventories':counts})
