#!/usr/bin/env python3
"""Prepare only the changed VIII bibliography contexts; actual opening is separate.

The baseline consists of existing genuine review records plus their PDF geometry
and named destinations. Images remain in scratch; this program claims no view.
"""
import argparse,hashlib,json
from pathlib import Path
import fitz
WORK=Path(__file__).resolve().parents[2]
BASE=WORK/'_bibliography_001/vi_english_review_baseline.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def prepare(n):
    baseline=json.loads(BASE.read_text())['parts'][str(n)]
    part=WORK/f'out/hexagon/VIII.{n}'
    build=json.loads((part/'BUILD.json').read_text())
    pdf_path=part/f'VIII.{n}.pdf';final_hash=sha(pdf_path)
    assert final_hash==build['PDF_sha256']
    assert not any(build['problems'].values()),build['problems']
    assert final_hash!=baseline['actual_record']['PDF_sha256'],'Final bibliography rebuild not ready'
    old_ranges=baseline['BUILD']['language_PDF_pages'];new_ranges=build['language_PDF_pages']
    dest=WORK/f'_bibliography_001/VIII.{n}';dest.mkdir(parents=True,exist_ok=True)
    result={'part':f'VIII.{n}','PDF':str(pdf_path.relative_to(WORK)),'PDF_sha256':final_hash,'baseline_actual_record_SHA256':baseline['record_SHA256'],'prior_PDF_sha256':baseline['actual_record']['PDF_sha256'],'dpi':130,'colorspace':'RGB','alpha':False,'carried_views':[],'fresh_candidates':[],'historical_destination_changes':[],'actual_credit':'None from preparation; fresh candidates must actually be opened.'}
    with fitz.open(pdf_path) as pdf:
        # Compare the same JSON representation as the saved baseline; PyMuPDF
        # returns coordinate tuples, while JSON restores coordinate lists.
        names=json.loads(json.dumps(pdf.resolve_names()))
        for name,old in baseline['destinations'].items():
            if not name.startswith(('orig-','en-','de-','body-','part-')):continue
            now=names.get(name)
            language='original' if name.startswith(('orig-','body-orig','part-orig')) else 'english' if name.startswith(('en-','body-en','part-en')) else 'german'
            shift=new_ranges[language][0]-old_ranges[language][0]
            expected=dict(old);expected['page']+=shift
            if now!=expected:result['historical_destination_changes'].append({'name':name,'before':old,'expected':expected,'after':now})
        def render(page):
            p=pdf[page-1];data=p.get_pixmap(matrix=fitz.Matrix(130/72,130/72),colorspace=fitz.csRGB,alpha=False).tobytes('png')
            return data,hashlib.sha256(data).hexdigest(),list(p.rect)
        candidates={}
        for view in baseline['actual_record']['views']:
            old_page=view['page'];language=next((k for k,(lo,hi) in old_ranges.items() if lo<=old_page<=hi),None)
            if language:page=old_page+new_ranges[language][0]-old_ranges[language][0]
            elif old_page>=min(old_ranges.values(),key=lambda x:x[0])[0]:
                # Old References pages are regenerated as a complete final range below.
                continue
            else:page=old_page
            assert sha(WORK/view['image'])==view['image_sha256'],view['image']
            data,h,rect=render(page)
            if h==view['image_sha256'] and rect==baseline['page_rects'][old_page-1]:
                result['carried_views'].append({'before_page':old_page,'page':page,'image_sha256':h,'clip':rect,'prior_actual_view':view})
            else:candidates[page]={'reason':'changed previously reviewed context','prior_actual_view':view,'data':data,'hash':h,'clip':rect}
        toc=pdf.get_toc();refs=next(p for level,title,p in toc if level==1 and title=='References');orig=new_ranges['original'][0]
        required=set(range(1,orig))|set(range(refs,len(pdf)+1))
        # The inherited EN/DE edition notice is a selected body input in VIII.1.
        if n==1:
            for i,page in enumerate(pdf):
                t=page.get_text()
                if 'title vignette' in t or 'Titelvignette' in t:required.add(i+1)
        already_carried={x['page'] for x in result['carried_views']}
        for page in sorted(required-already_carried):
            if page not in candidates:
                data,h,rect=render(page);candidates[page]={'reason':'final complete paratext or inherited edition notice','data':data,'hash':h,'clip':rect}
        for page,item in sorted(candidates.items()):
            image=dest/f'p{page:04d}_130dpi.png';image.write_bytes(item.pop('data'))
            result['fresh_candidates'].append({'page':page,'image':str(image.relative_to(WORK)),'image_sha256':item.pop('hash'),'clip':item.pop('clip'),**item})
        result['final_pages']=len(pdf);result['final_language_ranges']=new_ranges
    target=dest/'prepared.json';target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(f'VIII.{n}: {len(result["carried_views"])} exact carries; fresh pages {[x["page"] for x in result["fresh_candidates"]]}; anchor changes {len(result["historical_destination_changes"])}; {target}')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--part',type=int,choices=[1,2,6],required=True);args=ap.parse_args();prepare(args.part)
