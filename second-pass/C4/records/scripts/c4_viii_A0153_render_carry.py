"""Exact A0153 page/region carry; historical actual receipts remain unchanged."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json
import fitz

ROOT=Path(__file__).resolve().parents[2]
BEFORE=ROOT/'_hexagon_review/VIII.6/before_A0153'
SCRATCH=ROOT/'_hexagon_review/VIII.6/A0153_changed'
def sha(b): return hashlib.sha256(b).hexdigest()
def geom(p): return [list(p.rect),list(p.mediabox),list(p.cropbox),p.rotation]
def render(d,n,dpi,clip=None,gray=False):
    return d[n-1].get_pixmap(matrix=fitz.Matrix(dpi/72,dpi/72),clip=fitz.Rect(clip) if clip else None,colorspace=fitz.csGRAY if gray else fitz.csRGB,alpha=False).tobytes('png')
def pages(label,before,after):
    a=fitz.open(before);b=fitz.open(after);assert len(a)==len(b)
    same=[];changed=[];geometry=[]
    for n in range(1,len(a)+1):
        ga=geom(a[n-1]);gb=geom(b[n-1]);pa=render(a,n,130);pb=render(b,n,130)
        if ga!=gb:geometry.append(n)
        if pa==pb and ga==gb:same.append(n)
        else:
            path=SCRATCH/f'{label}_p{n:04}.png';path.write_bytes(pb)
            changed.append({'PDF_page':n,'before_PNG_sha256':sha(pa),'after_PNG_sha256':sha(pb),'page_rect':list(b[n-1].rect),'current_image':str(path.relative_to(ROOT))})
    return {'label':label,'before_PDF':str(before.relative_to(ROOT)),'before_PDF_sha256':sha(before.read_bytes()),'after_PDF':str(after.relative_to(ROOT)),'after_PDF_sha256':sha(after.read_bytes()),'pages':len(b),'render':{'dpi':130,'colorspace':'RGB','alpha':False,'clip':'whole page'},'exact_unchanged_pages':same,'changed_pages':changed,'geometry_changes':geometry,'destinations_unchanged':a.resolve_names()==b.resolve_names()}
def regions():
    before=BEFORE/'VIII_english.pdf';after=ROOT/'out/builds/VIII/english/VIII_english.pdf'
    a=fitz.open(before);b=fitz.open(after);rows=[];sources=[]
    for path in sorted((ROOT/'out/reviews/VIII').rglob('*manifest*.json')):
        j=json.loads(path.read_text())
        if j.get('PDF')!='builds/VIII/english/VIII_english.pdf':continue
        assert j['PDF SHA-256']==sha(before.read_bytes()),str(path)
        sources.append({'path':str(path.relative_to(ROOT)),'sha256':sha(path.read_bytes()),'regions':len(j['regions'])})
        for r in j['regions']:rows.append((str(path.relative_to(ROOT)),r.get('dpi',j['dpi']),True,r))
    # These are actually opened supplemental regions outside the main manifests.
    path=ROOT/'out/reviews/VIII/parts06_08_actual_vi_german.json';j=json.loads(path.read_text())
    extra=[r for r in j.get('supplemental_actual_regions',[]) if r.get('edition')=='english']
    sources.append({'path':str(path.relative_to(ROOT)),'sha256':sha(path.read_bytes()),'supplemental_english_regions':len(extra)})
    for r in extra:
        matches=[gray for gray in (True,False) if sha(render(a,r['PDF page'],r['dpi'],r['clip points'],gray))==r['SHA-256']]
        assert len(matches)==1,('supplemental prior identity',r)
        rows.append((str(path.relative_to(ROOT)),r['dpi'],matches[0],r))
    changed=[];same=0;contexts={}
    for origin,dpi,gray,r in rows:
        n=r['PDF page'];pa=render(a,n,dpi,r['clip points'],gray);pb=render(b,n,dpi,r['clip points'],gray)
        assert sha(pa)==r['SHA-256'],('prior manifest identity',origin,r['image'])
        equal=pa==pb and geom(a[n-1])==geom(b[n-1]);contexts.setdefault(str(r['source leaf']),[]).append(equal)
        if equal:same+=1
        else:changed.append({'source_leaf':r['source leaf'],'PDF_page':n,'clip_points':r['clip points'],'dpi':dpi,'colorspace':'GRAY' if gray else 'RGB','alpha':False,'image':r['image'],'before_PNG_sha256':sha(pa),'after_PNG_sha256':sha(pb)})
    return {'input_records':sources,'prior_region_identities_verified':len(rows),'exact_unchanged_regions':same,'changed_regions':changed,'all_regions_unchanged_source_leaves':[int(k) for k,v in contexts.items() if all(v)],'source_leaves_requiring_fresh_view':[int(k) for k,v in contexts.items() if not all(v)]}
def main():
    SCRATCH.mkdir(parents=True,exist_ok=True)
    result={'UTC':datetime.now(timezone.utc).isoformat(),'decision':'A0153','scope':'Computational exact-render carry only. Historical actual receipts are immutable; changed contexts require a fresh actual opening.'}
    result['page_comparisons']=[pages('VIII6',BEFORE/'VIII.6.pdf',ROOT/'out/hexagon/VIII.6/VIII.6.pdf'),pages('whole_english',BEFORE/'VIII_english.pdf',ROOT/'out/builds/VIII/english/VIII_english.pdf')]
    actual=ROOT/'_hexagon_review/VIII.6/actual_findings_vi_english_before_A0153.json';j=json.loads(actual.read_text());a=fitz.open(BEFORE/'VIII.6.pdf');assert j['PDF_SHA256']==sha((BEFORE/'VIII.6.pdf').read_bytes())
    prepared={}
    for name in ('prepared_vi_german.json','prepared_supplement_vi_english.json'):
        z=json.loads((ROOT/'_hexagon_review/VIII.6'/name).read_text())
        for v in z['prepared_views']:prepared[v['PDF_page']]=v
    verified=[]
    for n in j['actual_pages']:
        v=prepared[n];assert sha(render(a,n,v['dpi'],v['clip']))==v['PNG_SHA256'];verified.append(n)
    result['part6_prior_actual']={'record':str(actual.relative_to(ROOT)),'record_sha256':sha(actual.read_bytes()),'verified_pages':verified,'exactly_carried':[n for n in verified if n in result['page_comparisons'][0]['exact_unchanged_pages']],'requires_fresh_view':[n for n in verified if n not in result['page_comparisons'][0]['exact_unchanged_pages']]}
    path=ROOT/'out/reviews/VIII/A0153_RENDER_CARRY.json'
    result['status']='page carry complete; prior-region identity comparison running'
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    result['whole_english_regions']=regions()
    result['status']='complete'
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'record':str(path.relative_to(ROOT)),'sha256':sha(path.read_bytes()),'changed_pages':{x['label']:[r['PDF_page'] for r in x['changed_pages']] for x in result['page_comparisons']},'prior_regions':result['whole_english_regions']['prior_region_identities_verified'],'changed_regions':len(result['whole_english_regions']['changed_regions'])}))
if __name__=='__main__':main()
