#!/usr/bin/env python3
"""Preserve the actual tighter A0023 witness comparison; no source mutation."""
import hashlib
import json
from c3_records import OUT, active_path, event

D = OUT / 'knowledge/CHEATSHEET/cases/G030'
W = OUT.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
items = []
for source, crop, box in [
    ('scans/VI/VI_s0246.png', 'VI246-A0023-row19-principal.png', [440,2250,970,2440]),
    ('scans_second/VI/VI_grey_leaf0251_p241.jpg', 'VI246-A0023-grey-context.png', [250,1650,1450,3000]),
    ('scans_second/VI/VI_grey_leaf0251_p241.jpg', 'VI246-A0023-row19-grey.png', [250,2180,850,2420]),
]:
    items.append({'source': source, 'source SHA-256': sha(W/source),
                  'image': (D/crop).relative_to(OUT).as_posix(),
                  'SHA-256': sha(D/crop), 'native pixel box': box,
                  'actually opened by': 'vi_notation'})
fragments = []
for rel in [
    'original-language/volume-VI/edition-20261114/sections/ceres_tables_242_248.tex',
    'translations/volume_VI/english/sections/ceres_perturbations_tables_242_248.tex',
    'translations/volume_VI/german/sections/ceres_perturbations_tables_242_248.tex',
]:
    raw = active_path(rel).read_bytes()
    token = b'$94,\\ 15$'
    assert raw.count(token) == 1
    a = raw.index(token)
    fragments.append({'file': rel, 'SHA-256': hashlib.sha256(raw).hexdigest(),
                      'byte offset': a, 'line': raw[:a].count(b'\n')+1,
                      'exact current fragment': token.decode()})
finding = 'The tight principal crop shows a detached low comma-like trace between94 and15 in row19, VI-s B column. The matched grey row has no resolved comma there. The current $94,\\ 15$ retains the principal trace. The earlier broad-crop report of no visible comma is explicitly corrected by this tighter actual view; neither punctuation intent nor an image-processing cause is assigned. No edition byte is changed.'
receipt = {'inquiry': 'A0023', 'volume': 'VI', 'source leaf': 246,
           'status': 'current principal trace retained; source unchanged',
           'primary tight reader': 'vi_notation',
           'independent principal reader': 'root (actual broad native and PDF views reported separately)',
           'finding': finding, 'actually opened images': items,
           'exact current counterparts': fragments,
           'earlier observation': 'The initial broad-crop no-comma impression was provisional and is superseded by the tight principal observation above.'}
path = D/'A0023_punctuation_inquiry.json'
assert not path.exists()
path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+'\n')
review_path = OUT/'reviews/VI/original/vi_notation_actual_review.json'
review = json.loads(review_path.read_text())
row = next(r for r in review['readings'] if r['source leaf']==246)
row.setdefault('follow-up comparisons', []).append({'finding': finding,
    'receipt': path.relative_to(OUT).as_posix(), 'receipt SHA-256': sha(path),
    'actual native images': items, 'historical PDF SHA-256': review['PDF SHA-256']})
review['actual native image count'] = len({v['image'] for r in review['readings'] for v in r['actual native images']} | {v['image'] for r in review['readings'] for f in r.get('follow-up comparisons',[]) for v in f.get('actual native images',[])})
review_path.write_text(json.dumps(review, ensure_ascii=False, indent=2)+'\n')
event('C3-VI246-A0023-TIGHT-WITNESS-vi_notation', 'vi_notation', finding+' Exact native crop and counterpart hashes: '+path.relative_to(OUT).as_posix(), 'targeted proof check')
print('Saved tight A0023 inquiry; no source edit')
