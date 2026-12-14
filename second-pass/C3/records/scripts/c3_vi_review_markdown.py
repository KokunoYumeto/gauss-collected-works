#!/usr/bin/env python3
"""Write a readable companion to this worker's actual VI review records."""
import json
from c3_records import OUT

for edition in ('original','german'):
    p=OUT/'reviews/VI'/edition/'vi_notation_actual_review.json'
    if not p.exists():
        continue
    j=json.loads(p.read_text())
    lines=['# Volume VI '+edition+' marked-region comparisons — vi_notation','',
           'PDF: `'+j['PDF']+'`. SHA-256: `'+j['PDF SHA-256']+'`.','',
           str(len(j['readings']))+' source contexts; '+str(j['actual PDF image count'])+' actually opened PDF images; '+str(j['actual native image count'])+' actually opened native images. Only the exact named regions receive reading credit. The linked machine record retains full image hashes. These findings preserve the state of this PDF; later source corrections and final render reconciliation are separate.','']
    for r in sorted(j['readings'],key=lambda x:x['source leaf']):
        lines += ['## Source leaf '+str(r['source leaf']),'',r['finding'],'',
                  'PDF images: '+', '.join('`'+x['image']+'`' for x in r['actual PDF images'])+'.','',
                  'Native images: '+', '.join('`'+x['image']+'`' for x in r['actual native images'])+'.','']
        for f in r.get('follow-up comparisons',[]):
            lines += ['Follow-up: '+f.get('finding',''),'']
            if f.get('receipt'):
                lines += ['Receipt: `'+f['receipt']+'`.','']
    p.with_suffix('.md').write_text('\n'.join(lines).rstrip()+'\n')
    print(edition,len(j['readings']),j['actual PDF image count'],j['actual native image count'])
