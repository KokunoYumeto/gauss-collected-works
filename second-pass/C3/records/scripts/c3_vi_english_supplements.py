#!/usr/bin/env python3
"""Render exact English notes and restored notice; preparation confers no reading credit."""
import fitz,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'out'
pdf=OUT/'builds/VI/english/VI_english.pdf';dest=OUT/'reviews/VI/english'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(pdf)=='5ef44b445b402df58c82699a3ee5cd70a66bbd2af5bb8c9645258172ab4d452d'
scopes=[(53,51,600,636,'note01'),(148,145,536,628,'note06'),(152,149,604,631,'note07'),(163,161,586,632,'note11'),(207,206,575,633,'note17'),(224,234,602,636,'note20'),(228,242,601,636,'note21'),(642,1131,592,638,'note36'),(466,755,355,533,'letter01'),(466,755,529,639,'letter02'),(466,756,45,195,'letter03')]
D=fitz.open(pdf);rows=[]
for leaf,p,y0,y1,tag in scopes:
 clip=fitz.Rect(43,y0,D[p-1].rect.width-43,y1)
 path=dest/f's{leaf:04}_pdf{p:04}_{tag}_vi_pages.png'
 pix=D[p-1].get_pixmap(matrix=fitz.Matrix(300/72,300/72),clip=clip,colorspace=fitz.csGRAY);pix.save(path)
 rows.append({'source leaf':leaf,'PDF page':p,'clip points':list(clip),'image':path.relative_to(OUT).as_posix(),'SHA-256':sha(path),'width':pix.width,'height':pix.height,'scope':tag})
(dest/'vi_pages_supplement_manifest.json').write_text(json.dumps({'PDF':pdf.relative_to(OUT).as_posix(),'PDF SHA-256':sha(pdf),'dpi':300,'scope':'Render preparation only. Explicit deferred notes and native-466-letter; no actual-view claim.','regions':rows},indent=2)+'\n')
print('Prepared',len(rows),'supplemental images')
