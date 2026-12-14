#!/usr/bin/env python3
"""Select physical IV prime witnesses; no native-reading credit is created here."""
import collections
import hashlib
import json
from PIL import Image
from c3_records import ROOT, OUT

case = OUT / 'knowledge/CHEATSHEET/cases/G028'
items = json.loads((case/'initial_inventory.json').read_text())['original']['occurrences']
groups = [
    ('Theoria, first part', 18), ('Theoria, second part', 42),
    ('Supplementum', 84), ('Notice1826', 110), ('Accuracy of observations', 119),
    ('Mapping', 199), ('Curved surfaces', 225), ('Higher geodesy I, text', 272),
    ('Higher geodesy I, table', 298), ('Higher geodesy II, numerical text', 315),
    ('Curved-surfaces notice', 350), ('Higher-geodesy notice1830', 352),
    ('Higher-geodesy notice1843', 356), ('Mollweide1808 notice', 363),
    ('Parallel-lines1816 notice', 371), ('Operations1830 notice', 381),
    ('Ellipse1810', 390), ('Carnot additions1810', 399), ('Geometrical solution1823', 412),
    ('Ruemker1850 solution', 413), ('Coordinate remarks', 451),
    ('Survey outlines', 454), ('Historical errata', 494),
]
selected = {}
scope = []
for name, leaf in groups:
    page = [x for x in items if x['page']==leaf and x['family'].startswith('p') and x['emits its glyphs']]
    spans = collections.defaultdict(list)
    for x in page: spans[(x['file'],x['math start'],x['math end'])].append(x)
    chosen_spans = []
    missing = {x['family'] for x in page}
    while missing:
        chosen = max(spans.values(), key=lambda rows: (len({x['family'] for x in rows} & missing), len(rows), -len(rows[0]['math span'])))
        assert {x['family'] for x in chosen} & missing
        chosen_spans.append(chosen)
        missing -= {x['family'] for x in chosen}
    chosen = [x for rows in chosen_spans for x in rows]
    scope.append({'section':name, 'source leaf':leaf,
                  'selected math spans':[{k:rows[0][k] for k in ['file','math start','math end','math span']} for rows in chosen_spans],
                  'selected candidate count':len(chosen)})
    for x in chosen:selected[x['file'],x['start']] = dict(x, **{'selection basis':'section witness: '+name})
for x in items:
    if x['family']=='p4' or x['combined superscript']:
        selected[x['file'],x['start']] = dict(x, **{'selection basis':
            'every actual four-prime occurrence' if x['family']=='p4' else 'every actual combined prime/power occurrence'})
by_leaf = collections.defaultdict(list)
for x in selected.values():by_leaf[x['page']].append(x)
manifest={'scope':'Prepared physical candidate association and native viewing tiles only; '
                  'no printed reading is claimed until actual views are recorded.',
          'sections':scope,'selected occurrences':sorted(selected.values(),key=lambda x:(x['page'],x['file'],x['start'])),
          'leaf counts':{str(k):len(v) for k,v in sorted(by_leaf.items())},'images':[]}
early=json.loads((case/'early_zero_crop_locators.json').read_text())
early={x['source leaf']:x['images'] for x in early['leaves']}
for leaf in sorted(by_leaf):
    if leaf in early:
        for row in early[leaf]:manifest['images'].append(dict(row, **{'source leaf':leaf,'existing asset reused':True}))
        continue
    source=ROOT/'scans/IV'/('IV_s%04d.png'%leaf);im=Image.open(source)
    for band,(top,bottom) in enumerate([(200,1350),(1300,2450),(2400,3550)],1):
        for side,(left,right) in [('left',(150,1510)),('right',(1410,2720))]:
            box=[left,top,min(right,im.width),min(bottom,im.height)]
            path=case/('IV%03d-prime-locator-%d-%s.png'%(leaf,band,side));im.crop(box).save(path)
            manifest['images'].append({'source leaf':leaf,'file':str(path.relative_to(OUT)),'box':box,
                                      'SHA-256':hashlib.sha256(path.read_bytes()).hexdigest(),
                                      'width':box[2]-box[0],'height':box[3]-box[1],'existing asset reused':False})
(case/'prime_witness_plan.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print('sections',len(groups),'leaves',len(by_leaf),'selected candidates',len(selected))
print('leaf counts',manifest['leaf counts'])
