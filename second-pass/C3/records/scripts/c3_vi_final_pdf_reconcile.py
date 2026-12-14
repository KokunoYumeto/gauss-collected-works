#!/usr/bin/env python3
"""Capture VI review metadata, then compare final PDF renders after root's build.

No edition source is changed. Preparation retains metadata and exact hashes only;
it does not copy an old PDF or image. Actual-reading receipts grant the recorded
reading credit; hash comparison grants no new visual or whole-page reading.
"""
from __future__ import annotations
import argparse, copy, hashlib, io, json, os, re, tempfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import fitz
from PIL import Image
from c3_records import OUT

EDITIONS=('original','english','german')
REVIEW=OUT/'reviews/VI'
DEST=REVIEW/'final_reconciliation'
BASELINE=DEST/'baseline.json'
RESULT=DEST/'comparison.json'
FINAL_PLAN=OUT/'analysis/VI_pdf_review_final_plan.json'

def sha_bytes(data): return hashlib.sha256(data).hexdigest()
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def rel(path): return path.relative_to(OUT).as_posix()
def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def atomic_json(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 fd,name=tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent)
 with os.fdopen(fd,'w') as f: json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
 os.replace(name,path)
def walk_images(value):
 if isinstance(value,dict):
  if isinstance(value.get('image'),str) and value['image'].startswith('reviews/VI/') and value.get('SHA-256'): yield value
  for x in value.values(): yield from walk_images(x)
 elif isinstance(value,list):
  for x in value: yield from walk_images(x)
def document_record(path):
 data=path.read_bytes()
 return {'file':rel(path),'SHA-256':sha_bytes(data),'bytes':len(data),'UTF-8 text':data.decode('utf-8')}
def pdf_record(path):
 with fitz.open(path) as doc:
  names=doc.resolve_names()
  return {'file':rel(path),'SHA-256':sha(path),'bytes':path.stat().st_size,'pages':len(doc),
   'page geometry':[list(p.rect) for p in doc],
   'native destinations':{name:list(doc.resolve_link('#'+name)) for name in sorted(names) if name.startswith('native-')},
   'other named destinations':{name:list(doc.resolve_link('#'+name)) for name in sorted(names) if not name.startswith('native-')}}
def render_png(doc,spec):
 mode=spec['mode']; color=fitz.csGRAY if mode in ('L','LA') else fitz.csRGB
 pix=doc[spec['PDF page']-1].get_pixmap(matrix=fitz.Matrix(spec['scale'],spec['scale']),clip=fitz.Rect(spec['clip points']),colorspace=color,alpha=mode in ('LA','RGBA'))
 if spec.get('PNG resolution'):pix.set_dpi(*spec['PNG resolution'])
 return pix.tobytes('png')

def prepare():
 if BASELINE.exists(): raise RuntimeError('Baseline already captured; do not overwrite historical metadata.')
 plan=json.loads(FINAL_PLAN.read_text());assert len(plan['source_leaves'])==180
 result={'volume':'VI','created UTC':now(),'status':'Historical review metadata captured before final rebuild. No old PDF/image copy is created.',
  'scope':'Exact source-page/crop identities, image hashes and worker reading records. No new visual reading claim.',
  'final plan':document_record(FINAL_PLAN),'editions':{},'documents':[],'image specifications':[],
  'retention':'C3 Telegram001: retain these notes, geometry, hashes and certificates; omit reproducible images and obsolete PDF/build copies from subsequent checkpoints. Existing workspace assets and saved archives are not deleted.'}
 for edition in EDITIONS:
  folder=REVIEW/edition;pdf=OUT/'builds/VI'/edition/f'VI_{edition}.pdf'
  pdfinfo=pdf_record(pdf);specs={};docs=[];receipts=[]
  for path in sorted(folder.glob('*.json')):
   data=json.loads(path.read_text());docs.append(document_record(path))
   if 'regions' in data:
    assert data.get('PDF SHA-256')==pdfinfo['SHA-256'],str(path)
    for r in data['regions']:
     p=OUT/r['image'];assert sha(p)==r['SHA-256'],str(p)
     with Image.open(p) as im:
      dims=list(im.size);mode=im.mode
      resolution=[round(x) for x in im.info.get('dpi',())]
     assert mode in ('L','LA','RGB','RGBA'),(p,mode)
     dpi=r.get('dpi',data.get('dpi'));scale=r.get('scale',data.get('scale'))
     assert dpi is not None or scale is not None,(p,'missing actual scale')
     scale=float(scale) if scale is not None else float(dpi)/72
     spec={'edition':edition,'image':r['image'],'source leaf':r.get('source leaf'),
      'PDF page':r['PDF page'],'clip points':r['clip points'],'scale':scale,'mode':mode,
      'dimensions':dims,'PNG resolution':resolution,'SHA-256':r['SHA-256'],'bytes':p.stat().st_size,'descriptors':[rel(path)],
      'original region':copy.deepcopy(r)}
     for key,val in zip(('width','height'),dims):
      if key in r: assert r[key]==val,(p,key,r[key],val)
     if spec['image'] in specs:
      old=specs[spec['image']]
      for key in ('edition','source leaf','PDF page','clip points','scale','mode','dimensions','PNG resolution','SHA-256'):assert old[key]==spec[key],(p,key)
      old['descriptors'].append(rel(path))
     else: specs[spec['image']]=spec
   if 'readings' in data and path.name.endswith('_actual_review.json'):
    assert data.get('PDF SHA-256')==pdfinfo['SHA-256'],str(path)
    receipts.append((path,data))
  pngs={rel(p) for p in folder.glob('*.png')};assert pngs==set(specs),(edition,'unregistered image',pngs-set(specs))
  refs=defaultdict(list);leaves=[]
  for path,data in receipts:
   leaves.extend(data['source leaves'])
   for region in walk_images(data):
    assert region['image'] in specs,(path,region['image'])
    assert region['SHA-256']==specs[region['image']]['SHA-256'],(path,region['image'])
    refs[region['image']].append(rel(path))
  assert len(leaves)==175 and len(set(leaves))==175,(edition,len(leaves),len(set(leaves)))
  for key,spec in specs.items():spec['actual reading receipts']=sorted(set(refs.get(key,())))
  # Verify each actual renderer mode/scale against an existing old image. All
  # remaining baseline image hashes are read directly from their actual bytes.
  samples={}
  for spec in specs.values():samples.setdefault((spec['scale'],spec['mode'],tuple(spec['PNG resolution'])),spec)
  with fitz.open(pdf) as doc:
   checks=[]
   for spec in samples.values():
    regenerated=sha_bytes(render_png(doc,spec));assert regenerated==spec['SHA-256'],(spec['image'],'renderer mismatch')
    checks.append({'image':spec['image'],'scale':spec['scale'],'mode':spec['mode'],'actual PNG SHA-256':regenerated})
  for path in sorted(folder.glob('*.md')):docs.append(document_record(path))
  result['documents'].extend(docs)
  result['image specifications'].extend(specs.values())
  pdfinfo.update({'manifest files':[x['file'] for x in docs if x['file'].endswith('_manifest.json')],
   'worker receipts':[rel(x[0]) for x in receipts],'reviewed source leaves':sorted(leaves),
   'generated images':len(specs),'actual reviewed image identities':len(refs),'renderer sample checks':checks})
  result['editions'][edition]=pdfinfo
 # Retain exact metadata bytes and geometry. No before-PDF/render folder exists.
 atomic_json(BASELINE,result)
 retention={'volume':'VI','created UTC':now(),'authority':'incoming/C3_001/GAUSS_STANDARD_CHECK_C3_in_001.md',
  'policy':'Keep useful notes, exact review records, manifests, hashes, source certificates and current PDF/log. Omit reproducible renders and obsolete PDF/build copies from checkpoints. Do not delete saved archives or workspace assets.',
  'historical metadata':{'file':rel(BASELINE),'SHA-256':sha(BASELINE)},
  'old PDF versions':[{'file':x['file'],'SHA-256':x['SHA-256'],'bytes':x['bytes'],'policy':'Historical version identity retained here; no duplicate PDF copy created.'} for x in result['editions'].values()],
  'render assets':[{'file':s['image'],'SHA-256':s['SHA-256'],'bytes':s['bytes'],'geometry in':rel(BASELINE),'actual reading receipts':s['actual reading receipts'],'policy':'Reproducible image omitted from checkpoint by existing Telegram001 filter.'} for s in result['image specifications']],
  'documents retained':[{'file':x['file'],'SHA-256':x['SHA-256'],'exact historical UTF-8 bytes in':rel(BASELINE)} for x in result['documents']]}
 atomic_json(DEST/'retention.json',retention)
 (DEST/'RETENTION.md').write_text('# Volume VI final-review metadata retention\n\nThe baseline retains the exact historical manifest and worker-receipt texts, their SHA-256 values, every generated image hash and crop geometry, and the historical PDF hashes and named destinations. It contains no copy of an old PDF or render. The current review was captured after all 175 selected source contexts had actual receipts in each edition. The separate final plan adds source leaves 154, 157, 159, 160 and 162.\n\nC3 Telegram001 keeps useful notes, derivations and certificates plus the current PDF/log. Reproducible page images and obsolete build copies stay outside later checkpoints. The existing workspace images and earlier saved ZIPs are not deleted. `retention.json` lists the exact historical identities; `baseline.json` preserves the metadata needed to regenerate or compare them.\n\nThe comparison command will render only after the parent announces the final build. It preserves actual-reading receipts, reports geometry changes and pixel changes separately, and gives no new visual-reading credit. Changed reviewed regions require an actual new view.\n')
 print(json.dumps({'baseline':rel(BASELINE),'SHA-256':sha(BASELINE),'images':len(result['image specifications']),'editions':{e:{k:v[k] for k in ('pages','generated images','actual reviewed image identities')} for e,v in result['editions'].items()}},indent=2),flush=True)


def leaf_specs(doc,edition,leaves,scale=300/72):
 names={int(m.group(1)):name for name in doc.resolve_names() if (m:=re.fullmatch(r'native-(\d+)',name))}
 available=sorted(names)
 for leaf in leaves:
  start=doc.resolve_link('#'+names[leaf]);nxt=next((x for x in available if x>leaf),None)
  stop=doc.resolve_link('#'+names[nxt]) if nxt else (len(doc)-1,0,doc[-1].rect.height-45)
  for index in range(start[0],stop[0]+1):
   page=doc[index];top=max(40,start[2]-16 if index==start[0] else 40)
   bottom=min(page.rect.height-38,stop[2]+20 if index==stop[0] else page.rect.height-38)
   if bottom<=top:continue
   offset=top;part=0
   while offset<bottom:
    part+=1;end=min(offset+1150/scale,bottom)
    yield {'edition':edition,'source leaf':leaf,'PDF page':index+1,
     'clip points':[43.0,offset,page.rect.width-43,end],
     'image':f'reviews/VI/{edition}/s{leaf:04}_pdf{index+1:04}_band{part:02}.png',
     'mode':'L','scale':scale,'PNG resolution':[96,96],
     'descriptors':[f'reviews/VI/{edition}/render_manifest.json']}
    if end==bottom:break
    offset=end-12


def compare():
 if RESULT.exists():raise RuntimeError('Comparison already exists; preserve the completed result.')
 baseline=json.loads(BASELINE.read_text());plan=json.loads(FINAL_PLAN.read_text())
 assert plan['source_leaf_count']==180 and len(plan['source_leaves'])==180
 oldspec={s['image']:s for s in baseline['image specifications']}
 documents={d['file']:d for d in baseline['documents']}
 manifests={name:json.loads(d['UTF-8 text']) for name,d in documents.items() if name.endswith('_manifest.json')}
 for name,d in documents.items():
  if name.endswith('.json'):assert sha(OUT/name)==d['SHA-256'],('Historical metadata changed before comparison',name)
 proof={'volume':'VI','created UTC':now(),'baseline':rel(BASELINE),'baseline SHA-256':sha(BASELINE),
  'final plan':rel(FINAL_PLAN),'final plan SHA-256':sha(FINAL_PLAN),
  'scope':'Exact geometry and PNG/pixel comparison only. Historical worker receipts remain unchanged. Changed reviewed regions and the five new source leaves require actual final visual comparisons.',
  'editions':{},'manifests':[],'comparisons':[]}
 docs={};newspec={};jobs={}
 try:
  for edition in EDITIONS:
   pdf=OUT/'builds/VI'/edition/f'VI_{edition}.pdf';current=pdf_record(pdf);old=baseline['editions'][edition]
   assert current['SHA-256']!=old['SHA-256'],('Final build signal has no new PDF bytes',edition)
   docs[edition]=fitz.open(pdf)
   oldanchors=old['native destinations'];newanchors=current['native destinations']
   proof['editions'][edition]={'old PDF SHA-256':old['SHA-256'],'new PDF SHA-256':current['SHA-256'],
    'PDF':current['file'],'old pages':old['pages'],'new pages':current['pages'],
    'page geometry equal':old['page geometry']==current['page geometry'],
    'removed native destinations':sorted(set(oldanchors)-set(newanchors)),
    'added native destinations':sorted(set(newanchors)-set(oldanchors)),
    'moved native destinations':[{'name':k,'old':oldanchors[k],'new':newanchors[k]} for k in sorted(set(oldanchors)&set(newanchors)) if oldanchors[k]!=newanchors[k]]}
   main=f'reviews/VI/{edition}/render_manifest.json'
   specs=list(leaf_specs(docs[edition],edition,plan['source_leaves']))
   jobs[main]={'PDF':current['file'],'PDF SHA-256':current['SHA-256'],'dpi':300,'regions':[]}
   for s in specs:assert s['image'] not in newspec;newspec[s['image']]=s
  for name,metadata in manifests.items():
   if Path(name).name=='render_manifest.json':continue
   edition=Path(name).parts[2];updated=copy.deepcopy(metadata);updated['PDF SHA-256']=proof['editions'][edition]['new PDF SHA-256'];updated['regions']=[];jobs[name]=updated
   for region in metadata['regions']:
    s=copy.deepcopy(oldspec[region['image']]);s['descriptors']=[name]
    assert s['image'] not in newspec,('Duplicate new descriptor',s['image'])
    newspec[s['image']]=s
  # Stage all new images and compute their exact relation before installing any.
  with tempfile.TemporaryDirectory(prefix='c3-vi-final-render-',dir=OUT.parent) as tmp:
   staged={};newrows={}
   for index,(key,spec) in enumerate(newspec.items(),1):
    data=render_png(docs[spec['edition']],spec);target=Path(tmp)/spec['edition']/Path(key).name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    with Image.open(io.BytesIO(data)) as im:dimensions=list(im.size);mode=im.mode;pixelsha=sha_bytes(im.tobytes())
    old=oldspec.get(key);oldpixelsha=None
    if old:
     assert sha(OUT/key)==old['SHA-256'],('Old image changed',key)
     with Image.open(OUT/key) as im:oldpixelsha=sha_bytes(im.tobytes())
    samegeometry=bool(old and all(old.get(f)==spec.get(f) for f in ('PDF page','clip points','scale','mode','PNG resolution')) and old['dimensions']==dimensions)
    row={'edition':spec['edition'],'image':key,'source leaf':spec['source leaf'],'PDF page':spec['PDF page'],
     'old SHA-256':old['SHA-256'] if old else None,'new SHA-256':sha_bytes(data),
     'old clip points':old['clip points'] if old else None,'new clip points':spec['clip points'],
     'old dimensions':old['dimensions'] if old else None,'new dimensions':dimensions,'mode':mode,'scale':spec['scale'],'PNG resolution':spec['PNG resolution'],
     'geometry equal':samegeometry,'PNG bytes equal':bool(old and old['SHA-256']==sha_bytes(data)),
     'pixel bytes equal':bool(old and oldpixelsha==pixelsha and old['mode']==mode and old['dimensions']==dimensions),
     'actual historical reading receipts':old.get('actual reading receipts',[]) if old else [],
     'old PDF SHA-256':proof['editions'][spec['edition']]['old PDF SHA-256'],
     'new PDF SHA-256':proof['editions'][spec['edition']]['new PDF SHA-256'],
     'descriptors':spec['descriptors']}
    row['historical reading carries by exact identity']=bool(row['actual historical reading receipts'] and row['geometry equal'] and row['PNG bytes equal'])
    row['needs actual final view']=bool(row['actual historical reading receipts'] and not row['historical reading carries by exact identity'])
    region=copy.deepcopy(spec.get('original region',{}))
    region.update({'source leaf':spec['source leaf'],'PDF page':spec['PDF page'],'clip points':spec['clip points'],'image':key,'SHA-256':row['new SHA-256'],'width':dimensions[0],'height':dimensions[1]})
    for descriptor in spec['descriptors']:jobs[descriptor]['regions'].append(region)
    staged[key]=target;newrows[key]=row
    if index%500==0:print(f'Rendered {index}/{len(newspec)} final VI regions',flush=True)
   for key,old in oldspec.items():
    if key in newrows:continue
    assert sha(OUT/key)==old['SHA-256'],('Removed old image changed',key)
    newrows[key]={'edition':old['edition'],'image':key,'source leaf':old['source leaf'],'PDF page':old['PDF page'],'old SHA-256':old['SHA-256'],'new SHA-256':None,
     'old clip points':old['clip points'],'new clip points':None,'geometry equal':False,'PNG bytes equal':False,
     'actual historical reading receipts':old['actual reading receipts'],'historical reading carries by exact identity':False,
     'needs actual final view':bool(old['actual reading receipts']),'status':'Old anchor band no longer generated; current leaf regions require relocalization.'}
   proof['comparisons']=sorted(newrows.values(),key=lambda x:x['image'])
   proof['new source leaves']=plan['final_supplement_new_leaves']
   proof['changed previously reviewed regions']=[r for r in proof['comparisons'] if r['needs actual final view']]
   proof['new final-review regions']=[r for r in proof['comparisons'] if r['source leaf'] in set(plan['final_supplement_new_leaves']) and r['new SHA-256']]
   proof['changed generated regions']=[r for r in proof['comparisons'] if r['old SHA-256'] and not(r['geometry equal'] and r['PNG bytes equal'])]
   proof['summary']={e:{'generated current images':sum(s['edition']==e for s in newspec.values()),
     'historical reviewed identities carried':sum(r['edition']==e and r['historical reading carries by exact identity'] for r in proof['comparisons']),
     'historical reviewed identities needing actual view':sum(r['edition']==e and r['needs actual final view'] for r in proof['comparisons']),
     'new source-leaf bands':sum(r['edition']==e for r in proof['new final-review regions'])} for e in EDITIONS}
   # Historical metadata remains in the baseline. Only current manifests/images
   # are installed; no worker finding is rewritten and no old asset is deleted.
   for key,path in staged.items():os.replace(path,OUT/key)
   for name,metadata in jobs.items():
    oldhash=documents[name]['SHA-256'];atomic_json(OUT/name,metadata)
    proof['manifests'].append({'file':name,'old SHA-256':oldhash,'new SHA-256':sha(OUT/name),'regions':len(metadata['regions'])})
  for name,d in documents.items():
   if name.endswith('_actual_review.json'):assert sha(OUT/name)==d['SHA-256'],('Actual receipt changed',name)
  proof['status']='Final render and exact comparison complete; listed changed/new contexts await actual review. No visual credit was added by this program.'
  atomic_json(RESULT,proof)
  retention={'authority':'incoming/C3_001/GAUSS_STANDARD_CHECK_C3_in_001.md',
   'policy':'Historical metadata and actual findings remain in baseline.json; comparison.json records old/current geometry and image identities. Current PDF/log remain deliverables. Reproducible images and obsolete PDF/build copies are omitted by the existing checkpoint filter; no duplicate old binary tree was made and no workspace or saved archive was deleted.',
   'historical generated image count':len(oldspec),'current generated image count':len(newspec),
   'unique evidence':'Exact historical manifest/receipt bytes and old PDF geometry occur only in baseline.json; their substantive current comparison occurs only in comparison.json.'}
  atomic_json(DEST/'retention.json',retention)
  print(json.dumps({'comparison':rel(RESULT),'summary':proof['summary'],'changed reviewed images':[r['image'] for r in proof['changed previously reviewed regions']]},indent=2),flush=True)
 finally:
  for doc in docs.values():doc.close()


def main():
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['prepare','compare']);args=ap.parse_args()
 if args.action=='prepare':prepare()
 else:compare()
if __name__=='__main__':main()
