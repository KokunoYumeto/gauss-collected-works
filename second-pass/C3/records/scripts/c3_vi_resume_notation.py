#!/usr/bin/env python3
"""Resume the recorded VI bookkeeping interruption with identical source maps."""
import collections,hashlib,json
import c3_vi_notation as N
import c3_vi_apply_notation as A
from c3_records import event

def sha(s):return hashlib.sha256(s.encode()).hexdigest()

D=N.CASE
audit=json.loads((D/'notation_preview_second_check_vi_pages.json').read_text())
snap=json.loads((D/'notation_source_decisions.json').read_text())
pairs=json.loads((D/'counterpart_preview.json').read_text())
tokens=collections.defaultdict(dict)
for d in snap['decisions']:
 x=d['current physical candidate'];tokens[x['file']][x['start']]=(x,d['desired'])
for pair in pairs['pairs']:
 x=pair['target'];o=pair['original'];d=tokens[o['file']][o['start']][1]
 tokens[x['file']][x['start']]=(x,d)
hashes={r['file']:r for r in audit['all reached file hashes']}
states=collections.defaultdict(list)
for p in audit['phase certificates']:states[p['file']].append(p)
live={}
for ed in N.EDITIONS:live.update(N.inventory(ed)[0])
assert set(live)==set(hashes)
initial={};recovered=[]
for rel,text in live.items():
 if sha(text)==hashes[rel]['actual preimage SHA-256']:
  initial[rel]=text;continue
 hits=[p for p in states[rel] if p['after SHA-256']==sha(text)];assert len(hits)==1,(rel,len(hits))
 phase=hits[0]['phase'];assert phase in ('p1-note','p1-body'),(rel,phase)
 eligible={'p1-note'}|({'p1-body'} if phase=='p1-body' else set())
 edits=sorted((x['start'],x['end'],x['old'],new) for x,new in tokens[rel].values() if A.phase_of(x) in eligible and x['old']!=new)
 delta=0;inverse=[]
 for a,b,old,new in edits:
  start=a+delta;assert text[start:start+len(new)]==new,(rel,start,new)
  inverse.append((start,start+len(new),old));delta+=len(new)-(b-a)
 before=text
 for a,b,old in reversed(inverse):before=before[:a]+old+before[b:]
 assert sha(before)==hashes[rel]['actual preimage SHA-256'],rel
 initial[rel]=before
 recovered.append({'file':rel,'observed partial phase':phase,'observed current SHA-256':sha(text),'reconstructed actual preimage SHA-256':sha(before),'exact inverted selected tokens':len(edits)})
receipt={'cause':'The first application completed retained families and p1-note, then stopped during original p1-body after writing the named file because CHANGED_FILES contained two path aliases. No p1-body ledger or census row had been appended.','failure file':'original-language/volume-VI/edition-20261114/sections/review_seeberg_503b_504.tex','changed-path alias receipt':'changed_path_alias_reconciliation_vi_pages.json','reconstruction':'Every reached file is either the exact saved preimage or an independently previewed p1-note/p1-body state. Selected original token offsets reconstruct the exact initial bytes in memory; no edition rollback or before/after copy is made.','files':recovered}
(D/'notation_resume_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
actual_inventory=N.inventory
def preimage_inventory(ed,overrides=None):return actual_inventory(ed,initial if overrides is None else overrides)
N.inventory=preimage_inventory
try:plan=A.compile_plan(True)
finally:N.inventory=actual_inventory
summary=A.summary(plan)
expected={r['file']:r['predicted final SHA-256'] for r in audit['file certificates']}
assert {r['file']:r['after sha256'] for r in summary['files']}==expected
event('C3-VI-NOTATION-RESUME','vi_notation','The duplicate changed-path alias guard interrupted p1-body. All observed partial file states match the saved independent preview; exact selected-token inversion recovers every actual preimage in memory. The identical final hashes are re-established before resuming the same physical family order.','computation or formal certificate')
A.apply(plan,resume=True)
