#!/usr/bin/env python3
"""Record explicit, actually opened IV prime witnesses after visual inspection."""
import hashlib
import json
from pathlib import Path
from c3_records import OUT

CASE = OUT/'knowledge/CHEATSHEET/cases/G028'


def record(leaf, names, finding, context_names=()):
    plan=json.loads((CASE/'prime_witness_plan.json').read_text())
    selected=[x for x in plan['selected occurrences'] if x['page']==leaf]
    assert selected
    images={Path(x['file']).name:x for x in plan['images']}
    for x in json.loads((CASE/'root_crop_manifest.json').read_text()):
        images[x['image']]={'file':str((CASE/x['image']).relative_to(OUT)), 'SHA-256':x['image SHA-256'], 'native SHA-256':x['native SHA-256'], 'box':x['box']}
    rows=[]
    for name in list(names)+list(context_names):
        if name not in images:
            p=CASE/name
            assert p.is_file()
            images[name]={'file':str(p.relative_to(OUT)), 'SHA-256':hashlib.sha256(p.read_bytes()).hexdigest(), 'native crop provenance':'iv_figures_crop_manifest.json; actual opening recorded here'}
        row=dict(images[name]);p=OUT/row['file']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==row['SHA-256']
        row['use']='actual selected-glyph reading' if name in names else 'actually opened context; no selected-candidate credit'
        rows.append(row)
    path=CASE/'primary_prime_readings.json'
    result=json.loads(path.read_text()) if path.exists() else {
        'worker':'iv_notation','volume':'IV',
        'scope':'Only the explicitly named native images were actually opened. '
                'Each candidate retains the initial physical source association; '
                'no whole-page reading or inference from a lexical count is claimed.',
        'leaves':[]}
    assert not any(x['source leaf']==leaf for x in result['leaves'])
    result['leaves'].append({'source leaf':leaf,'finding':finding,'images':rows,
                            'selected candidates':selected})
    result['leaves'].sort(key=lambda x:x['source leaf'])
    result['selected candidates actually read']=sum(len(x['selected candidates']) for x in result['leaves'])
    result['actually opened unique images']=len({r['file'] for x in result['leaves'] for r in x['images']})
    path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    md=['# Volume IV primary prime readings','',result['scope'],'',
        '| Source leaf | Selected positions read | Finding |','|---|---:|---|']
    for x in result['leaves']:md.append('| '+str(x['source leaf'])+' | '+str(len(x['selected candidates']))+' | '+x['finding'].replace('|',r'\|')+' |')
    (CASE/'PRIMARY_PRIME_READINGS.md').write_text('\n'.join(md)+'\n')
    print(leaf,len(selected),len(rows))
