#!/usr/bin/env python3
"""Prepare native-resolution early IV viewing tiles; creation grants no reading credit."""
import hashlib
import json
from PIL import Image
from c3_records import ROOT, OUT

case = OUT / 'knowledge/CHEATSHEET/cases/G028'
candidates = json.loads((case / 'raised_sign_candidates.json').read_text())
manifest = {'scope': 'Viewing tiles only, at native pixel resolution. Choose the tiles '
                     'containing the exact source candidates; image production alone '
                     'is not a reading or a contour decision.', 'leaves': []}
for leaf in candidates['root primary / iv_notation secondary']:
    source = ROOT / 'scans/IV' / ('IV_s%04d.png' % leaf)
    im = Image.open(source)
    rows = candidates['leaves'][str(leaf)]
    entry = {'source leaf': leaf, 'candidate count': len(rows),
             'source': str(source.relative_to(ROOT)),
             'source SHA-256': hashlib.sha256(source.read_bytes()).hexdigest(),
             'images': []}
    for band, (top, bottom) in enumerate([(200, 1350), (1300, 2450), (2400, 3550)], 1):
        for side, (left, right) in [('left', (150, 1510)), ('right', (1410, 2720))]:
            box = [left, top, min(right, im.width), min(bottom, im.height)]
            name = 'IV%03d-zero-locator-%d-%s.png' % (leaf, band, side)
            path = case / name
            im.crop(box).save(path)
            entry['images'].append({'file': str(path.relative_to(OUT)), 'box': box,
                                    'SHA-256': hashlib.sha256(path.read_bytes()).hexdigest(),
                                    'width': box[2]-box[0], 'height': box[3]-box[1]})
    manifest['leaves'].append(entry)
(case / 'early_zero_crop_locators.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(len(manifest['leaves']), 'leaves,', sum(len(x['images']) for x in manifest['leaves']), 'native viewing tiles; no read credit')
