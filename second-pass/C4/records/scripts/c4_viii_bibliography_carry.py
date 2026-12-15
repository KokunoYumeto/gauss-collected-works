"""Carry actual VIII review regions through the C4-001 bibliography amendment.

This compares recorded image identities and geometry; it does not claim a fresh
visual reading. New or changed pages are emitted only to scratch for readers.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse, concurrent.futures, hashlib, json
import fitz

ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'_C4_001_VIII_before'
SCRATCH=ROOT/'_C4_001_VIII_changed'
OUT=ROOT/'out/reviews/VIII/C4_001_RENDER_CARRY.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_text())
def geom(p):return [list(p.rect),list(p.mediabox),list(p.cropbox),p.rotation]
def png(d,n,dpi,clip=None,gray=False):
    return d[n-1].get_pixmap(matrix=fitz.Matrix(dpi/72,dpi/72),clip=fitz.Rect(clip) if clip else None,colorspace=fitz.csGRAY if gray else fitz.csRGB,alpha=False).tobytes('png')
def pin(p):return {'path':str(p.relative_to(ROOT)),'sha256':sha(p.read_bytes())}
def whole(ed):
    before=OLD/'builds/VIII'/ed/f'VIII_{ed}.pdf';after=ROOT/'out/builds/VIII'/ed/f'VIII_{ed}.pdf'
    a=fitz.open(before);b=fitz.open(after);oldsha=sha(before.read_bytes())
    prior=read(ROOT/'out/reviews/VIII/A0153_RENDER_CARRY.json')
    overrides={(r['PDF_page'],tuple(r['clip_points']),r['dpi']):r for r in prior['whole_english_regions']['changed_regions']}
    rows=[];records=[]
    for path in sorted((ROOT/'out/reviews/VIII').rglob('*manifest*.json')):
        d=read(path)
        if d.get('PDF')!=f'builds/VIII/{ed}/VIII_{ed}.pdf':continue
        if ed!='english':assert d['PDF SHA-256']==oldsha,(path,'PDF identity')
        else:assert oldsha==prior['page_comparisons'][1]['after_PDF_sha256']
        records.append(dict(pin(path),regions=len(d['regions'])))
        for r in d['regions']:
            expected=r['SHA-256'];key=(r['PDF page'],tuple(r['clip points']),r.get('dpi',d['dpi']))
            if ed=='english' and key in overrides:
                z=overrides[key];assert expected==z['before_PNG_sha256'];expected=z['after_PNG_sha256']
            rows.append((path,r,r.get('dpi',d['dpi']),True,expected))
    sp=ROOT/'out/reviews/VIII/parts06_08_actual_vi_german.json'
    supplements=[r for r in read(sp).get('supplemental_actual_regions',[]) if r['edition']==ed]
    records.append(dict(pin(sp),supplemental_regions=len(supplements)))
    for r in supplements:
        matches=[g for g in (True,False) if sha(png(a,r['PDF page'],r['dpi'],r['clip points'],g))==r['SHA-256']]
        assert len(matches)==1,('supplemental baseline',r)
        rows.append((sp,r,r['dpi'],matches[0],r['SHA-256']))
    changed=[];same=0;leaves={}
    for path,r,dpi,gray,expected in rows:
        n=r['PDF page'];current=png(b,n,dpi,r['clip points'],gray)
        equal=sha(current)==expected and geom(a[n-1])==geom(b[n-1])
        leaves.setdefault(str(r['source leaf']),[]).append(equal)
        if equal:same+=1
        else:changed.append({'source_leaf':r['source leaf'],'PDF_page':n,'clip_points':r['clip points'],'dpi':dpi,'colorspace':'GRAY' if gray else 'RGB','alpha':False,'before_PNG_sha256':expected,'after_PNG_sha256':sha(current),'record':str(path.relative_to(ROOT))})
    text_changes=[];prepared=[]
    for n in range(1,len(a)+1):
        assert geom(a[n-1])==geom(b[n-1]),('whole geometry',ed,n)
        if a[n-1].get_text()!=b[n-1].get_text():text_changes.append(n)
    for n in text_changes+list(range(len(a)+1,len(b)+1)):
        body=png(b,n,130);path=SCRATCH/f'whole_{ed}_p{n:04}.png';path.write_bytes(body)
        prepared.append({'PDF_page':n,'PNG':str(path.relative_to(ROOT)),'PNG_sha256':sha(body),'dpi':130,'colorspace':'RGB','alpha':False,'clip':list(b[n-1].rect),'actual_opened':False})
    names=a.resolve_names();newnames=b.resolve_names()
    assert all(newnames.get(k)==v for k,v in names.items()),('prior destination changed',ed)
    toc=a.get_toc();assert b.get_toc()[:len(toc)]==toc
    result={'before':pin(before),'after':pin(after),'historical_pages':len(a),'new_appendix_pages':list(range(len(a)+1,len(b)+1)),'prior_destinations_preserved':len(names),'prior_bookmarks_preserved':len(toc),'source_records':records,'recorded_regions':len(rows),'exact_unchanged_regions':same,'changed_regions':changed,'exact_unchanged_native_leaves':sorted(int(k) for k,v in leaves.items() if all(v)),'historical_text_changed_pages':text_changes,'fresh_view_preparation':prepared}
    if ed=='english':result['A0153_prior_carry']=pin(ROOT/'out/reviews/VIII/A0153_RENDER_CARRY.json');result['A0153_final_source280_override']=list(overrides.values())
    return ed,result
def part(n):
    name=f'VIII.{n}';before=OLD/'hexagon'/name/(name+'.pdf');after=ROOT/'out/hexagon'/name/(name+'.pdf')
    receipt=ROOT/'out/hexagon'/name/'ACTUAL_REVIEW_RESTORE.json';j=read(receipt)
    assert j['PDF_sha256']==sha(before.read_bytes()),('actual receipt baseline',n)
    a=fitz.open(before);b=fitz.open(after);assert len(a)==len(b)
    same=[];changed=[];prepared=[]
    for v in j['views']:
        k=v['PDF_page'];old=png(a,k,130);assert sha(old)==v['render_sha256'],('actual old image identity',n,k)
        new=png(b,k,130)
        if old==new and geom(a[k-1])==geom(b[k-1]):same.append(k)
        else:changed.append(k)
    # Inspect every generated front/Reference page, including pages not sampled
    # in the earlier actual review, without claiming their images were opened.
    oldbuild=read(OLD/'hexagon'/name/'BUILD.json');newbuild=read(ROOT/'out/hexagon'/name/'BUILD.json')
    assert oldbuild['review_locators']==newbuild['review_locators']
    first=newbuild['review_locators']['original']['language_opening'];last=newbuild['review_locators']['german']['last_body_page']
    to_prepare=sorted(set(changed)|set(range(1,first))|set(range(last+1,len(b)+1)))
    for k in to_prepare:
        body=png(b,k,130);path=SCRATCH/f'{name}_p{k:04}.png';path.write_bytes(body)
        prepared.append({'PDF_page':k,'PNG':str(path.relative_to(ROOT)),'PNG_sha256':sha(body),'dpi':130,'colorspace':'RGB','alpha':False,'clip':list(b[k-1].rect),'actual_opened':False})
    return name,{'before':pin(before),'after':pin(after),'prior_actual_receipt':pin(receipt),'prior_actual_pages':len(j['views']),'exact_carried_actual_pages':same,'changed_actual_pages':changed,'fresh_view_preparation':prepared,'ranges_unchanged':True}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--whole',action='store_true');ap.add_argument('--parts',nargs='*',type=int,default=[]);args=ap.parse_args()
    SCRATCH.mkdir(exist_ok=True)
    result=read(OUT) if OUT.exists() else {'purpose':'Exact image/geometry carry for C4-001; preparation is not actual visual review. Immutable earlier actual receipts remain historical.','whole':{},'parts':{}}
    if args.whole:
        with concurrent.futures.ProcessPoolExecutor(max_workers=3) as ex:
            for ed,r in ex.map(whole,['original','english','german']):result['whole'][ed]=r
    for n in args.parts:
        name,r=part(n);result['parts'][name]=r
    result['UTC']=datetime.now(timezone.utc).isoformat();OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'record':str(OUT.relative_to(ROOT)),'sha256':sha(OUT.read_bytes()),'whole':{k:{z:v[z] for z in ('recorded_regions','exact_unchanged_regions','historical_text_changed_pages','new_appendix_pages')} for k,v in result['whole'].items()},'parts':{k:{z:v[z] for z in ('prior_actual_pages','changed_actual_pages')} for k,v in result['parts'].items()}}))
if __name__=='__main__':main()
