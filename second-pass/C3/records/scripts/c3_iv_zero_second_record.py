#!/usr/bin/env python3
"""Append only actual native early-IV raised-sign second readings."""
import hashlib,json
from pathlib import Path
from c3_records import OUT
CASE=OUT/'knowledge/CHEATSHEET/cases/G028'

def record(leaf,names,finding,beta_scope=None,selected_atoms=None):
    inventory=json.loads((CASE/'raised_sign_candidates.json').read_text())
    candidates=inventory['leaves'][str(leaf)]
    images=[]
    for name in names:
        p=CASE/name
        assert p.is_file()
        images.append({'file':str(p.relative_to(OUT)),'SHA-256':hashlib.sha256(p.read_bytes()).hexdigest()})
    decisions=[]
    for c in candidates:
        v=c['emits its glyphs'];ord_=c['leaf kind ordinal'];atom=(selected_atoms or {}).get(ord_,r'^{0}')
        decisions.append({'ordinal':ord_,'file':c['file'],'range':[c['start'],c['end']],'old':c['old'],'math span':c['math span'],'emits its glyphs':v,'selected LaTeX':atom,'printed sign':'vertically elongated raised zero' if v and atom==r'^{0}' else 'no printed glyph; phantom spacing atom' if not v else 'raised ring','native credit':v})
    p=CASE/'EARLY_RAISED_SECOND_iv_notation.json'
    data=json.loads(p.read_text()) if p.exists() else {'worker':'iv_notation','volume':'IV','scope':'Only explicitly named images actually opened; stable original candidate ordinals. Phantom arguments receive no printed-glyph reading credit.','leaves':[]}
    assert not any(x['leaf']==leaf for x in data['leaves'])
    data['leaves'].append({'leaf':leaf,'finding':finding,'actual images':images,'decisions':decisions,'bounded beta scope':beta_scope or []})
    data['leaves'].sort(key=lambda x:x['leaf'])
    data['physical candidates associated']=sum(len(x['decisions']) for x in data['leaves'])
    data['emitting candidates actually read']=sum(y['native credit'] for x in data['leaves'] for y in x['decisions'])
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    lines=['# IV early raised signs: independent second readings','','Each row names actual native images in the accompanying JSON; hidden spacing atoms receive no ink credit.','','| Leaf | Emitting positions read | Finding |','|---|---:|---|']
    for x in data['leaves']:lines.append('| '+str(x['leaf'])+' | '+str(sum(y['native credit'] for y in x['decisions']))+' | '+x['finding'].replace('|',r'\|')+' |')
    (CASE/'EARLY_RAISED_SECOND_iv_notation.md').write_text('\n'.join(lines)+'\n')
    print(leaf,len(candidates),sum(x['emits its glyphs'] for x in candidates))
