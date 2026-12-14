#!/usr/bin/env python3
"""Record named VI native views and exact selected physical candidates."""
import fcntl
import hashlib
import json
from pathlib import Path
from c3_records import OUT

CASE = OUT/'knowledge/CHEATSHEET/cases/G030'


def record(leaf, worker, names, finding, raised=(), primes=(), selected_atom=None,
           message_basis=None, scope_id=None):
    initial=json.loads((CASE/'initial_inventory.json').read_text())['original']['occurrences']
    selected=[]
    for kind,ordinals in [('raised',raised),('prime',primes)]:
        rows=[x for x in initial if x['page']==leaf and
              (x['family'].startswith(('zero','ring')) if kind=='raised' else x['family'].startswith('p'))]
        for ordinal in ordinals:
            match=[x for x in rows if x['leaf kind ordinal']==ordinal]
            assert len(match)==1,(leaf,kind,ordinal)
            item=dict(match[0]);item['candidate kind']=kind
            if selected_atom is not None and kind=='raised':
                item['selected atom']=selected_atom if isinstance(selected_atom,str) else selected_atom[str(ordinal)]
            selected.append(item)
    assert selected
    images=[]
    for name in names:
        p=CASE/name
        assert p.is_file(),p
        images.append({'file':str(p.relative_to(OUT)),
                       'SHA-256':hashlib.sha256(p.read_bytes()).hexdigest()})
    row={'source leaf':leaf,'worker':worker,'finding':finding,'images':images,
         'selected physical candidates':selected,
         'scope id':scope_id or f'{worker}-{leaf}-'+','.join(names)}
    if message_basis:row['reported actual reading basis']=message_basis
    lock=CASE/'native_readings.lock'
    with lock.open('w') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX)
        p=CASE/'native_readings.json'
        result=json.loads(p.read_text()) if p.exists() else {
            'volume':'VI','scope':'Named actual native views only. A worker-reported view is attributed to that worker; prepared crops and source inventories confer no reading credit. Physical source association is retained separately from section application.',
            'readings':[]}
        assert not any(x['scope id']==row['scope id'] for x in result['readings']),row['scope id']
        result['readings'].append(row)
        result['actually viewed image-worker pairs']=len({(x['worker'],i['file']) for x in result['readings'] for i in x['images']})
        p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(leaf,worker,len(selected),len(images))

