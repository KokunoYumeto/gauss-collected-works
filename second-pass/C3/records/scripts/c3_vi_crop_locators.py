#!/usr/bin/env python3
"""Prepare selected 1:1 VI native locator tiles; preparation grants no reading credit."""
import argparse
import fcntl
import hashlib
import json
from PIL import Image
from c3_records import ROOT, OUT

D = OUT/'knowledge/CHEATSHEET/cases/G030'
MANIFEST = D/'native_crop_locators.json'


def prepare(leaves):
    candidates = json.loads((D/'raised_sign_candidates.json').read_text())['leaves']
    prepared = []
    for leaf in leaves:
        source = ROOT/'scans/VI'/f'VI_s{leaf:04d}.png'
        im = Image.open(source)
        row = {'source leaf':leaf,'candidate count':len(candidates.get(str(leaf),[])),
               'source':str(source.relative_to(ROOT)),
               'source SHA-256':hashlib.sha256(source.read_bytes()).hexdigest(),
               'source dimensions':list(im.size),'images':[]}
        for band,(top,bottom) in enumerate([(0,1300),(1250,2550),(2500,im.height)],1):
            for side,(left,right) in [('left',(0,1450)),('right',(1350,im.width))]:
                box=[left,top,min(right,im.width),min(bottom,im.height)]
                path=D/f'VI{leaf:03d}-native-locator-{band}-{side}.png'
                tile=im.crop(box)
                if path.exists():
                    with Image.open(path) as old:assert old.mode==tile.mode and old.tobytes()==tile.tobytes()
                else:tile.save(path)
                row['images'].append({'file':str(path.relative_to(OUT)),'box':box,
                    'SHA-256':hashlib.sha256(path.read_bytes()).hexdigest(),
                    'width':tile.width,'height':tile.height})
        prepared.append(row)
    with MANIFEST.open('a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX);f.seek(0);old=f.read()
        data=json.loads(old) if old else {'scope':'Unscaled native-pixel locator tiles only. Their creation carries no glyph or whole-page reading credit. Readers select and record only the actual regions opened.','leaves':[]}
        byleaf={x['source leaf']:x for x in data['leaves']}
        for row in prepared:
            if row['source leaf'] in byleaf:assert byleaf[row['source leaf']]==row
            byleaf[row['source leaf']]=row
        data['leaves']=[byleaf[n] for n in sorted(byleaf)]
        f.seek(0);f.truncate();f.write(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    return prepared


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('leaves',type=int,nargs='+');a=p.parse_args()
    rows=prepare(a.leaves)
    print('Prepared',len(rows),'leaves and',sum(len(r['images']) for r in rows),'native tiles; no reading credit')
