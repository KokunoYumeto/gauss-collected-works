"""Append exact classifications for existing C3 event labels; never rewrite history."""
import csv
import hashlib
import json
from c3_records import OUT, read_tsv, append_tsv, append_markdown, event

mapping = {
 'computation supporting source-slip reading': ('computation or formal certificate','finite residue/order computation'),
 'build environment check': ('computation or formal certificate','actual engine and font compilation'),
 'record and edit audit': ('used and rechecked in this run','inspection of exact records and edit counterparts'),
 'paired translation accounting audit': ('used and rechecked in this run','inspection of physical edit ownership'),
 'rendered glyph check': ('targeted proof check','actual visual glyph comparison'),
 'notation check': ('computation or formal certificate','exact TeX box and node comparison'),
 'build': ('computation or formal certificate','actual compiler execution and diagnostic counts'),
 'rendered PDF comparison': ('targeted proof check','actual displayed PDF/native comparison'),
 'release diagnostic': ('computation or formal certificate','actual checker execution with scoped counts'),
 'evidence identity receipt': ('computation or formal certificate','exact evidence file identities and hashes'),
 'note file reading': ('targeted proof check','actual whole note-file reading for marked places'),
 'native glyph reading': ('targeted proof check','actual source-crop reading'),
 'independent source glyph check': ('computation or formal certificate','independent exact-fragment inverse and forward verification; prior native readings remain separately recorded'),
 'refuted, with refined statement C3-II327-DECIDENT-COMPUTE': ("refuted, with the refined statement's id",'the refined statement id C3-II327-DECIDENT-COMPUTE is retained verbatim in the original outcome'),
 'source glyph correction': ('computation or formal certificate','exact bounded text transaction and inverse byte check'),
 'notation transaction': ('computation or formal certificate','exact section transformation with inverse and forward certificates'),
 'record audit': ('used and rechecked in this run','inspection and linkage of already existing evidence'),
 'targeted PDF figure check': ('targeted proof check','actual displayed figure/native comparison'),
 'targeted PDF retained-slip check': ('targeted proof check','actual displayed printed-slip/native comparison'),
}
fields=['statement id','date','who','type','outcome']
rows=read_tsv('CHECK_EVENTS.tsv')
done={r['original event SHA-256'] for r in read_tsv('EVENT_TYPE_CORRECTIONS.tsv')} if (OUT/'EVENT_TYPE_CORRECTIONS.tsv').exists() else set()
updates=[]
for n,row in enumerate(rows,1):
    if 'GAUSS_STANDARD_CHECK_C3' not in row['who'] or row['type'] not in mapping:
        continue
    canonical=json.dumps([row[k] for k in fields],ensure_ascii=False,separators=(',',':'))
    digest=hashlib.sha256(canonical.encode()).hexdigest()
    if digest in done: continue
    kind,reason=mapping[row['type']]
    updates.append({'original data row':str(n),'original event SHA-256':digest,
        'statement id':row['statement id'],'original type':row['type'],'canonical type':kind,'reason':reason})
    event('C3-EVENT-CLASSIFICATION-'+str(n),'root',
        'Classification of existing event '+str(n)+' ('+digest+'), statement '+row['statement id']+
        '. Exact original type '+repr(row['type'])+' maps to '+repr(kind)+' because it records '+reason+
        '. This metadata correction asserts no additional source reading, calculation or independent worker. Original date, worker and outcome remain in the unmodified event.',kind)
if updates:
    append_tsv('EVENT_TYPE_CORRECTIONS.tsv',updates)
    append_markdown('OPEN_DECISIONS.md','\n- C3 check-event type vocabulary: '+str(len(updates))+' existing events used descriptive labels beyond the requested vocabulary. The log remains append-only. EVENT_TYPE_CORRECTIONS.tsv gives an exact event-index/SHA-256 mapping to the requested type, with the reason for each mapping; the appended classification events assert no additional check. Hash input is the UTF-8 compact JSON array of the five original field values in header order. Future event calls reject labels outside the requested vocabulary.\n')
print('Recorded',len(updates),'append-only event classifications; original events unchanged.')
