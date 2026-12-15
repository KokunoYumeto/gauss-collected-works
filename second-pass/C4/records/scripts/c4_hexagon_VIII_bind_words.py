#!/usr/bin/env python3
"""Bind only completed actual reviews to the exact VIII word residuals."""
import json,csv,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'_hexagon_VIII_words';res=json.loads((D/'resolutions_working.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files={1:'ACTUAL_REVIEW_VI_ENGLISH.json',2:'ACTUAL_REVIEW_VI_ENGLISH.json',4:'ACTUAL_REVIEW_VI_GERMAN.json',6:'ACTUAL_REVIEW_VI_ENGLISH.json',8:'ACTUAL_REVIEW_RESTORE.json',9:'ACTUAL_REVIEW_RESTORE.json'}
prosepath=R/'out/hexagon/VIII_evidence/part_prose_findings.json';prose=json.loads(prosepath.read_text())['findings'];pending=[]
for n in range(1,10):
 diag=json.loads((D/f'VIII.{n}/part_diagnostic.json').read_text());rootpart=R/f'out/hexagon/VIII.{n}';build=json.loads((rootpart/'BUILD.json').read_text());pdf=rootpart/f'VIII.{n}.pdf';p_sha=sha(pdf);assert build['PDF_sha256']==p_sha
 if n in files:
  rp=rootpart/files[n]
  if not rp.exists():pending.append(n);continue
  rr=json.loads(rp.read_text());assert rr.get('status','').startswith('complete');assert rr.get('PDF_SHA256',rr.get('PDF_sha256'))==p_sha
  views=rr['views'];reader=rr.get('worker',rr.get('reviewer'));bind={'record':str(rp.relative_to(R)),'SHA256':sha(rp),'reader':reader,'PDF_SHA256':p_sha,'scope':'Other workers are credited exactly as recorded; this binding creates no new view or native-source reading credit.'}
 else:
  rp=rootpart/'RENDERED.tsv'
  if not rp.exists():pending.append(n);continue
  views=list(csv.DictReader(rp.open(),delimiter='\t'));reader='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker root';events=list(csv.DictReader((R/'out/CHECK_EVENTS.tsv').open(),delimiter='\t'));ev=next((x for x in events if x['statement id']==f'C4-HEXAGON-VIII.{n}-ACTUAL-root' and p_sha in x['outcome']),None)
  if ev is None:pending.append(n);continue
  bind={'record':str(rp.relative_to(R)),'SHA256':sha(rp),'reader':reader,'PDF_SHA256':p_sha,'statement_id':ev['statement id'],'actual_review_event':ev,'scope':'Root actual page-table observations and final PDF identity are bound directly; no additional image registry or reading credit is created.'}
 for l,row in diag.items():
  a,b=row['body_PDF_pages'];find=[]
  for v in views:
   pg=int(v.get('page',v.get('PDF_page',v.get('pdf_page'))))
   if a<=pg<=b:
    rv={'PDF_page':pg,'reading':v.get('actual_finding',v.get('what_was_seen'))}
    image=v.get('image',v.get('render_png'));h=v.get('PNG_SHA256',v.get('image_sha256',v.get('render_sha256')))
    if image:
     assert sha(R/image)==h;rv.update({'image':image,'image_SHA256':h})
    if 'clip' in v:rv['clip']=v['clip']
    if 'actually_viewed_PDF_sha256' in v or 'actually_viewed_PDF_SHA256' in v:rv['actually_viewed_PDF_SHA256']=v.get('actually_viewed_PDF_SHA256',v.get('actually_viewed_PDF_sha256'))
    if 'actual_reading' in v:rv['actual_reading']=v['actual_reading']
    if 'carry' in v:rv['carry']=v['carry']
    find.append(rv)
  assert find,(n,l)
  res[f'VIII.{n}'][l]['findings']=[{**bind,'actual_language_body_observations':find}]
  for v in prose:
   if v['part']==f'VIII.{n}' and v['language']==l:
    res[f'VIII.{n}'][l]['findings'].append({'record':str(prosepath.relative_to(R)),'SHA256':sha(prosepath),'word':v['word'],'reader':v['actual_reader'],'actual_reading':v['actual_reading'],'actual_views':v['views'],'signed_counter':v['exact_signed_counter']})
  res[f'VIII.{n}'][l]['review_pending']=False
(D/'resolutions.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print('Bound current actual reviews; pending part reviews:',pending)
print('Largest part resolution bytes',max((len(json.dumps(res[f'VIII.{n}'][l],ensure_ascii=False,separators=(',',':')).encode()),n,l) for n in range(1,10) for l in ['original','english','german']))
