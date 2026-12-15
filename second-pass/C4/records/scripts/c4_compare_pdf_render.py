#!/usr/bin/env python3
"""Compare before/after PDF page PNG bytes at an actual review's rendering settings.

This records computational carry only; changed pages require an actual new view.
"""
import argparse,datetime,hashlib,json,pathlib
import fitz

def digest(data):return hashlib.sha256(data).hexdigest()
def compare(before,after,review,output,dpi=130):
 old=fitz.open(before);new=fitz.open(after);previous=json.loads(review.read_text());oldsha=digest(before.read_bytes());newsha=digest(after.read_bytes())
 if previous['PDF_sha256']!=oldsha:raise ValueError('Actual-review record does not bind the before PDF')
 if len(old)!=len(new):raise ValueError('Page count changed; index-only carry is not valid')
 matrix=fitz.Matrix(dpi/72,dpi/72);views={x['PDF_page']:x for x in previous['views']};same=[];changed=[];verified=[];geometry=[]
 for i,(a,b) in enumerate(zip(old,new),1):
  ga=[list(a.rect),list(a.mediabox),list(a.cropbox),a.rotation];gb=[list(b.rect),list(b.mediabox),list(b.cropbox),b.rotation]
  if ga!=gb:geometry.append({'PDF_page':i,'before':ga,'after':gb})
  ha=digest(a.get_pixmap(matrix=matrix,alpha=False).tobytes('png'));hb=digest(b.get_pixmap(matrix=matrix,alpha=False).tobytes('png'))
  if i in views:
   if ha!=views[i]['render_sha256']:raise ValueError(f'Prior actual render identity fails on page{i}')
   verified.append(i)
  if ha==hb and ga==gb:same.append(i)
  else:changed.append({'PDF_page':i,'before_PNG_sha256':ha,'after_PNG_sha256':hb,'page_rect':list(b.rect),'prior_actual_view':i in views})
 changed_pages={x['PDF_page'] for x in changed}
 result={'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'before_PDF':str(before),'before_PDF_sha256':oldsha,'after_PDF':str(after),'after_PDF_sha256':newsha,'actual_review':str(review),'actual_review_sha256':digest(review.read_bytes()),'pages':len(new),'render':{'dpi':dpi,'matrix':[dpi/72,dpi/72],'colorspace':'RGB','alpha':False,'clip':'whole page'},'exact_unchanged_pages':same,'exact_unchanged_count':len(same),'changed_pages':changed,'geometry_changes':geometry,'prior_actual_render_identities_verified':verified,'prior_actual_views_carried':[n for n in verified if n not in changed_pages],'prior_actual_views_requiring_new_opening':[n for n in verified if n in changed_pages],'scope':'Computational render carry only; no new actual viewing credit.'}
 output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'pages':len(new),'same':len(same),'changed':[x['PDF_page'] for x in changed],'actual_carried':len(result['prior_actual_views_carried']),'actual_reopen':result['prior_actual_views_requiring_new_opening'],'after_sha256':newsha}))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('before',type=pathlib.Path);p.add_argument('after',type=pathlib.Path);p.add_argument('review',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--dpi',type=int,default=130);a=p.parse_args();compare(a.before,a.after,a.review,a.output,a.dpi)
