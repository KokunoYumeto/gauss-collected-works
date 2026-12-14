#!/usr/bin/env python3
"""Render exact deferred-note bands; this script grants no visual reading credit."""
import hashlib,json
from pathlib import Path
import fitz
from c3_records import OUT

D=OUT/'reviews/III/german'
m=json.loads((D/'render_manifest.json').read_text())
pdf=OUT/m['PDF']
assert hashlib.sha256(pdf.read_bytes()).hexdigest()==m['PDF SHA-256']
specs=[
 (183,180,19,[43,599,425,636]),
 (268,272,21,[43,578,425,636]),
 (352,399,26,[43,532,425,636]),
 (382,462,30,[43,599,425,639]),
]
doc=fitz.open(pdf);rows=[]
for leaf,page,note,clip in specs:
 name=f's{leaf:04d}_pdf{page:04d}_note{note}_supplement.png';dest=D/name
 pix=doc[page-1].get_pixmap(matrix=fitz.Matrix(300/72,300/72),clip=fitz.Rect(*clip));pix.save(dest)
 rows.append({'source leaf':leaf,'PDF page':page,'clip points':clip,'image':str(dest.relative_to(OUT)),
  'SHA-256':hashlib.sha256(dest.read_bytes()).hexdigest(),'width':pix.width,'height':pix.height,
  'supplemental scope':f'Source{leaf} note{note} actually emitted at PDF{page} bottom; image production alone does not grant reading credit.'})
(D/'notation_supplemental_manifest.json').write_text(json.dumps({'PDF':m['PDF'],'PDF SHA-256':m['PDF SHA-256'],'regions':rows},ensure_ascii=False,indent=2)+'\n')
print('Rendered four exact deferred-note bands; review receipts name only actual opened files.')
