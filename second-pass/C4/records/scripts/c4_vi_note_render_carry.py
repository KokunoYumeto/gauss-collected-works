"""Exact render carry for the authorized A0011–A0015 note synchronization.

Historical reviews stay unchanged. Current source-note pages need new actual views.
Only changed page images are written, in scratch; evidence retains hashes/geometry.
"""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ProcessPoolExecutor
import hashlib, json
import fitz
from c3_vi_final_pdf_reconcile import render_png

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'out'
BEFORE=ROOT/'_hexagon_review/A0011_before'
SCRATCH=ROOT/'_hexagon_review/VI_note_batch_changed'
SOURCE=OUT/'reviews/VI/final_reconciliation/comparison.json'
SHA16={
 'original':'7c2cde857c7743eac8f1aa7a0a8f63e9a2ae097f7fdf89feb5c10051f11c8e52',
 'english':'80f32365e50f50ff506a1a0a50433507df97307c9a3d04da6952781a335b2556',
 'german':'e9400415abe63319aa063304206a6d5821711fbb63e07ea89683702f58ac40ad'}
IMAGE16={e:f'reviews/VI/{e}/s0016_pdf0015_band02.png' for e in ('original','english')}
IMAGE16['german']='reviews/VI/german/s0016_pdf0016_band01.png'

def sha(data): return hashlib.sha256(data).hexdigest()
def geometry(page):return [list(page.rect),list(page.mediabox),list(page.cropbox),page.rotation]

def pages(job):
 label,before,after=job;old=fitz.open(before);new=fitz.open(after)
 assert len(old)==len(new),(label,'page count changed')
 folder=SCRATCH/label;folder.mkdir(parents=True,exist_ok=True)
 same=[];changed=[];geo=[];views={}
 if label=='VI.15':
  record=json.loads((OUT/'hexagon/VI.15/ACTUAL_REVIEW_RESTORE.json').read_text())
  before_sha=sha(Path(before).read_bytes())
  views={x['PDF_page']:x['render_sha256'] for x in record['views'] if x.get('actual_opened_PDF_sha256',record['PDF_sha256'])==before_sha}
  assert len(views)==40,('expected forty retained prior actual VI.15 page identities',len(views))
 verified=[]
 for n,(a,b) in enumerate(zip(old,new),1):
  ga=geometry(a);gb=geometry(b)
  pa=a.get_pixmap(matrix=fitz.Matrix(130/72,130/72),alpha=False).tobytes('png')
  pb=b.get_pixmap(matrix=fitz.Matrix(130/72,130/72),alpha=False).tobytes('png')
  ha=sha(pa);hb=sha(pb)
  if n in views:
   assert ha==views[n],(label,n,'actual old render identity failed');verified.append(n)
  if ga!=gb:geo.append(n)
  if ha==hb and ga==gb:same.append(n)
  else:
   path=folder/f'p{n:04d}.png';path.write_bytes(pb)
   changed.append({'PDF_page':n,'before_PNG_sha256':ha,'after_PNG_sha256':hb,'render':str(path.relative_to(ROOT)),'page_rect':list(b.rect)})
 result={'label':label,'before_PDF':str(Path(before).relative_to(ROOT)),'before_PDF_sha256':sha(Path(before).read_bytes()),'after_PDF':str(Path(after).relative_to(ROOT)),'after_PDF_sha256':sha(Path(after).read_bytes()),'pages':len(new),'render':{'dpi':130,'scale':130/72,'colorspace':'RGB','alpha':False,'clip':'whole page'},'exact_unchanged_pages':same,'exact_unchanged_count':len(same),'changed_pages':changed,'geometry_changes':geo,'prior_actual_render_identities_verified':verified,'prior_actual_views_carried':[n for n in verified if n in same],'scope':'Computational carry only; changed pages require an actual new view.'}
 print(label,'changed pages',[x['PDF_page'] for x in changed],flush=True)
 return result

def regions(edition):
 comparison=json.loads(SOURCE.read_text())
 current=OUT/f'builds/VI/{edition}/VI_{edition}.pdf'
 previous=current if edition=='original' else BEFORE/f'VI_{edition}.pdf'
 old=fitz.open(previous);new=fitz.open(current);assert len(old)==len(new)
 specs=[r for r in comparison['comparisons'] if r['edition']==edition]
 changed=[];baseline_mismatch=[];same=0;contexts={};geometry_changes=[]
 for n,(a,b) in enumerate(zip(old,new),1):
  if geometry(a)!=geometry(b):geometry_changes.append(n)
 for r in specs:
  spec={'PDF page':r['PDF page'],'clip points':r['new clip points'],'mode':r['mode'],'scale':r['scale'],'PNG resolution':r['PNG resolution']}
  expected=r['new SHA-256']
  if r['image']==IMAGE16[edition]:expected=SHA16[edition]
  ha=sha(render_png(old,spec));hb=ha if edition=='original' else sha(render_png(new,spec))
  valid=ha==expected
  if not valid:baseline_mismatch.append({'image':r['image'],'expected':expected,'before_actual':ha})
  equal=ha==hb and r['PDF page'] not in geometry_changes
  if equal:same+=1
  else:changed.append({'image':r['image'],'source_leaf':r['source leaf'],'PDF_page':r['PDF page'],'clip_points':r['new clip points'],'mode':r['mode'],'scale':r['scale'],'PNG_resolution':r['PNG resolution'],'before_PNG_sha256':ha,'after_PNG_sha256':hb})
  contexts.setdefault(str(r['source leaf']),[]).append(equal and valid)
 carries=sorted(int(k) for k,v in contexts.items() if all(v))
 result={'edition':edition,'before_PDF_sha256':sha(previous.read_bytes()),'after_PDF_sha256':sha(current.read_bytes()),'pages':len(new),'regions_compared':len(specs),'exact_unchanged_regions':same,'changed_regions':changed,'baseline_identity_mismatches':baseline_mismatch,'geometry_changes':geometry_changes,'contexts_all_regions_exactly_carried':carries,'context_count_exactly_carried':len(carries),'scope':'Every retained C3 final region is checked against its exact PNG hash, with the three explicitly actually viewed C4 A0024 source16 hashes substituted. Then exact prior/current PNG bytes and geometry are compared. No new actual-view credit.'}
 print(edition,'region carry',same,'/',len(specs),'contexts',len(carries),'baseline mismatches',len(baseline_mismatch),flush=True)
 return result

def main():
 SCRATCH.mkdir(parents=True,exist_ok=True)
 jobs=[('whole_'+e,BEFORE/f'VI_{e}.pdf',OUT/f'builds/VI/{e}/VI_{e}.pdf') for e in ('english','german')]
 jobs += [(f'VI.{n}',ROOT/'_hexagon_review/VI.12_before_scope_fix.pdf' if n==12 else BEFORE/f'VI.{n}.pdf',OUT/f'hexagon/VI.{n}/VI.{n}.pdf') for n in (12,14,15)]
 with ProcessPoolExecutor(max_workers=3) as pool:page_results=list(pool.map(pages,jobs))
 partial={'UTC':datetime.now(timezone.utc).isoformat(timespec='seconds'),'source_note_decisions':['A0011','A0012','A0013','A0014','A0015'],'page_comparisons':page_results,'region_comparisons_status':'running'}
 target=OUT/'hexagon/VI_evidence/NOTE_BATCH_RENDER_CARRY.json'
 target.write_text(json.dumps(partial,ensure_ascii=False,indent=2)+'\n')
 with ProcessPoolExecutor(max_workers=3) as pool:region_results=list(pool.map(regions,('original','english','german')))
 partial['region_comparisons']=region_results;partial['region_comparisons_status']='complete';partial['comparison_source_sha256']=sha(SOURCE.read_bytes())
 target.write_text(json.dumps(partial,ensure_ascii=False,indent=2)+'\n')
 print('Saved',target,flush=True)

if __name__=='__main__':main()
