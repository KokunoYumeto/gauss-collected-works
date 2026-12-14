#!/usr/bin/env python3
"""Prepare bounded German note images; preparation confers no reading credit."""
import fitz, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'out'
pdf=OUT/'builds/VI/german/VI_german.pdf'
dest=OUT/'reviews/VI/german'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(pdf)=='aa16340fe43750a63c66f5bf93745bb61b8a3402c46d9ce14f33bedec36ca095'
scopes=[(53,53,604,634,'note01'),(148,151,539,625,'note06'),
        (152,154,607,628,'note07'),(163,166,593,634,'note11'),
        (207,213,563,627,'note17'),(224,242,604,634,'note20'),
        (228,250,601,634,'note21'),(642,1170,588,630,'note36')]
D=fitz.open(pdf)
rows=[]
for leaf,p,y0,y1,tag in scopes:
    clip=fitz.Rect(43,y0,D[p-1].rect.width-43,y1)
    path=dest/f's{leaf:04}_pdf{p:04}_{tag}_vi_glyphs.png'
    pix=D[p-1].get_pixmap(matrix=fitz.Matrix(300/72,300/72),clip=clip,colorspace=fitz.csGRAY)
    pix.save(path)
    rows.append({'source leaf':leaf,'PDF page':p,'clip points':list(clip),
                 'image':path.relative_to(OUT).as_posix(),'SHA-256':sha(path),
                 'width':pix.width,'height':pix.height,'scope':tag})
(dest/'vi_glyphs_supplement_manifest.json').write_text(json.dumps({
    'PDF':pdf.relative_to(OUT).as_posix(),'PDF SHA-256':sha(pdf),'dpi':300,
    'scope':'Render preparation only. Explicit deferred notes located in current German PDF; no actual-view claim.',
    'regions':rows},indent=2)+'\n')
print('Prepared',len(rows),'supplemental images')
