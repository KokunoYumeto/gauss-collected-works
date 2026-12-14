#!/usr/bin/env python3
"""Render current III regions and compare them with the retained pre333 review.

This compares actual output bytes. It grants no visual reading credit.
"""
import hashlib
import json
from pathlib import Path
import fitz
from PIL import Image
from c3_records import OUT

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

root=OUT/'reviews/III'
old=root/'before_333_fix'
assert old.exists()
docs={};proof={'editions':{},'manifests':[],'scope':'Byte comparisons of rendered regions only. Changed reviewed regions require an actual new visual reading.'}
for ed in ('original','english','german'):
    current=OUT/'builds/III'/ed/f'III_{ed}.pdf'
    prior=old/'builds'/ed/current.name
    a=fitz.open(prior);b=fitz.open(current)
    assert len(a)==len(b),(ed,len(a),len(b))
    keys={k for k in a.resolve_names() if k.startswith('native-')}
    assert keys=={k for k in b.resolve_names() if k.startswith('native-')}
    moved=[{'name':k,'old':a.resolve_link('#'+k),'new':b.resolve_link('#'+k)} for k in sorted(keys) if a.resolve_link('#'+k)!=b.resolve_link('#'+k)]
    proof['editions'][ed]={'old PDF SHA-256':sha(prior),'new PDF SHA-256':sha(current),'pages':len(b),'unchanged native anchor coordinates':len(keys)-len(moved),'changed native anchor coordinates':moved}
    a.close();docs[ed]=b

for path in sorted(root.rglob('*.json')):
    if old in path.parents: continue
    m=json.loads(path.read_text())
    if not isinstance(m,dict) or 'regions' not in m or 'PDF' not in m:continue
    ed=Path(m['PDF']).parent.name
    if ed not in docs:continue
    previous=old/'reviews'/path.relative_to(root)
    assert previous.exists(),previous
    before=json.loads(previous.read_text())
    assert m==before,'Manifest changed after retention: '+str(path)
    assert m['PDF SHA-256']==proof['editions'][ed]['old PDF SHA-256']
    comparisons=[];scale=m.get('dpi',300)/72
    old_regions={r['image']:r for r in m['regions']}
    for r in m['regions']:
        assert sha(OUT/r['image'])==r['SHA-256']
    if path.name=='render_manifest.json':
        # Recompute the same bounded leaf layout from current anchors. The
        # original333 correction moves the following native334 anchor slightly.
        doc=docs[ed];keys={int(k.split('-')[1]):k for k in doc.resolve_names() if k.startswith('native-') and k.split('-')[1].isdigit()};available=sorted(keys)
        current_regions=[]
        for leaf in sorted({r['source leaf'] for r in m['regions']}):
            start=doc.resolve_link('#'+keys[leaf]);nxt=next((x for x in available if x>leaf),None)
            stop=doc.resolve_link('#'+keys[nxt]) if nxt else (len(doc)-1,0,doc[-1].rect.height-45)
            for number in range(start[0],stop[0]+1):
                page=doc[number];top=max(40,(start[2]-16) if number==start[0] else 40);bottom=min(page.rect.height-38,(stop[2]+20) if number==stop[0] else page.rect.height-38)
                if bottom<=top:continue
                offset=top;part=0
                while offset<bottom:
                    part+=1;end=min(offset+1150/scale,bottom)
                    clip=fitz.Rect(43,offset,page.rect.width-43,end)
                    target=path.parent/f's{leaf:04}_pdf{number+1:04}_band{part:02}.png'
                    current_regions.append({'source leaf':leaf,'PDF page':number+1,'clip points':list(clip),'image':target.relative_to(OUT).as_posix()})
                    if end==bottom:break
                    offset=end-12
        m['regions']=current_regions
    for r in m['regions']:
        p=OUT/r['image']
        prior_hash=old_regions.get(r['image'],{}).get('SHA-256')
        prior_image=old/'reviews'/Path(r['image']).relative_to('reviews/III')
        mode=Image.open(prior_image).mode if prior_image.exists() else 'L'
        colorspace=fitz.csRGB if mode=='RGB' else fitz.csGRAY
        pix=docs[ed][r['PDF page']-1].get_pixmap(matrix=fitz.Matrix(scale,scale),clip=fitz.Rect(r['clip points']),colorspace=colorspace)
        pix.save(p);new_hash=sha(p)
        comparisons.append({'image':r['image'],'source leaf':r['source leaf'],'PDF page':r['PDF page'],'old SHA-256':prior_hash,'new SHA-256':new_hash,'identical':prior_hash==new_hash})
        r.update({'SHA-256':new_hash,'width':pix.width,'height':pix.height})
    current_images={r['image'] for r in m['regions']}
    for n,r in old_regions.items():
        if n not in current_images:comparisons.append({'image':n,'source leaf':r['source leaf'],'PDF page':r['PDF page'],'old SHA-256':r['SHA-256'],'new SHA-256':None,'identical':False,'status':'old crop outside new bounds'})
    m['PDF SHA-256']=proof['editions'][ed]['new PDF SHA-256']
    path.write_text(json.dumps(m,indent=2)+'\n')
    proof['manifests'].append({'file':path.relative_to(OUT).as_posix(),'edition':ed,'comparisons':comparisons})

for ed,d in docs.items():d.close()
proof['changed images']=[r for m in proof['manifests'] for r in m['comparisons'] if not r['identical']]
proof['compared image count']=sum(len(m['comparisons']) for m in proof['manifests'])
(root/'post_333_render_comparison.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps({'editions':proof['editions'],'compared image count':proof['compared image count'],'changed images':proof['changed images']},indent=2))
