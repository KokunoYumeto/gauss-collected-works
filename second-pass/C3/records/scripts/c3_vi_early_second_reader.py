"""Record vi_glyphs' explicitly opened early raised-sign witnesses only."""
import fcntl
import hashlib
import json
from pathlib import Path
from c3_records import OUT, event

D = OUT/'knowledge/CHEATSHEET/cases/G030'

def record(leaf, names, locations, finding, atoms=None, supplement=False):
    """locations maps exact historical ordinal (or supplement start) to image name."""
    if supplement:
        rows = [r for r in json.loads((D/'math_emission_supplement.json').read_text())['editions']['original']['extra candidates'] if r['page']==leaf]
        key = 'start'
    else:
        rows = [r for r in json.loads((D/'initial_inventory.json').read_text())['original']['occurrences'] if r['page']==leaf and r['family'].startswith(('zero','ring'))]
        key = 'leaf kind ordinal'
    selected = []
    for r in rows:
        if r[key] not in locations:
            continue
        name = locations[r[key]]
        assert name in names
        c = dict(r)
        c['candidate kind'] = 'raised' if r['family'].startswith(('zero','ring')) else 'prime'
        c['native image'] = str((D/name).resolve().relative_to(OUT.resolve()))
        c['read by'] = 'vi_glyphs'
        if c['candidate kind']=='raised':
            c['selected atom'] = (atoms or {}).get(r[key], '^{0}')
            c['glyph reading'] = 'raised ring' if c['selected atom']=='^{\\circ}' else 'raised zero'
        else:
            c['actually visible prime strokes'] = len(r['old'])
        selected.append(c)
    assert len(selected)==len(locations), (leaf,len(selected),len(locations))
    images=[]
    for name in names:
        p=(D/name).resolve()
        images.append({'file':str(p.relative_to(OUT.resolve())), 'SHA-256':hashlib.sha256(p.read_bytes()).hexdigest()})
    scope=f'vi_glyphs-early-second-{leaf}'+('-emitter-supplement' if supplement else '')
    row={'source leaf':leaf,'worker':'vi_glyphs','finding':finding,'images':images,
         'selected physical candidates':selected,'scope id':scope,
         'scope':'Only the listed actually opened native images and explicitly located candidates; no whole-page reading credit.'}
    with (D/'native_readings.lock').open('w') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX)
        p=D/'native_readings.json'
        result=json.loads(p.read_text())
        assert not any(r['scope id']==scope for r in result['readings'])
        result['readings'].append(row)
        result['actually viewed image-worker pairs']=len({(r['worker'],i['file']) for r in result['readings'] for i in r['images']})
        p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    event('C3-VI-EARLY-RAISED-SECOND-'+str(leaf)+('-EMITTER' if supplement else ''),
          'vi_glyphs',finding+' Exact source candidates, actual crop hashes and per-position image mapping: G030/native_readings.json, '+scope+'.','targeted proof check')
    print(scope,len(selected),len(images))
