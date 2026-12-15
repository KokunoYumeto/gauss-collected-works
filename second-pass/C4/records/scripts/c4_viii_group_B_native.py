"""Retain group B native bands and explicit human-in-the-loop AI reading decisions.
This helper never infers an actual view or printed glyph from the source tokens.
"""
from pathlib import Path
import hashlib,json
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
CASE=ROOT/'out/knowledge/CHEATSHEET/cases/G081/group_B'
REVIEW=CASE/'native_review.json'
PLAN=CASE/'scope_plan.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load():
 if REVIEW.exists():return json.loads(REVIEW.read_text())
 p=json.loads(PLAN.read_text())
 return {'group':'B','worker':'GPT-6 Astra (OpenAI), ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker vi_german','scope_plan_sha256':sha(PLAN),'whole_page_credit':False,'sources':{},'views':{},'zero_decisions':{},'prime_witnesses':[],'triple_decisions':{}}
def save(d):REVIEW.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def crop(page,label,box,scale=1):
 src=ROOT/f'scans/VIII/VIII_s{page:04d}.png'
 im=Image.open(src);sz=im.size;im=im.crop(box)
 if scale!=1:im=im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST)
 assert im.width<=1800,(label,im.size)
 p=CASE/(label+'.png');im.save(p)
 d=load();assert label not in d['views']
 d['sources'][str(page)]={'path':str(src.relative_to(ROOT)),'sha256':sha(src),'dimensions':sz}
 d['views'][label]={'file':p.name,'page':page,'box_xyxy':list(box),'scale':scale,'resampling':'native pixels' if scale==1 else 'nearest-neighbor','size':list(im.size),'sha256':sha(p),'actual_opened_by':None,'finding':None}
 save(d);return str(p)
def viewed(labels,finding):
 d=load()
 for label in labels:
  x=d['views'][label];assert sha(CASE/x['file'])==x['sha256'];x['actual_opened_by']='vi_german';x['finding']=finding
 save(d)
def zero(keys,views,shape,role,latex,policy,finding):
 d=load();p=json.loads(PLAN.read_text());pool={x['key']:x for x in p['zero_positions']}
 for v in views:assert d['views'][v]['actual_opened_by']=='vi_german'
 for k in keys:
  assert k in pool and k not in d['zero_decisions'],k
  d['zero_decisions'][k]={'section_id':pool[k]['section_id'],'page':pool[k]['page'],'views':views,'printed_shape':shape,'contextual_role':role,'one_LaTeX_form':latex,'NOTATION_row':policy,'finding':finding}
 save(d)
def primes(section,families,views,finding,keys=None):
 d=load()
 for v in views:assert d['views'][v]['actual_opened_by']=='vi_german'
 d['prime_witnesses'].append({'section_id':section,'families':families,'views':views,'finding':finding,'exact_keys':keys or []})
 save(d)
def triples(keys,views,finding):
 d=load();pool={x['key']:x for x in json.loads(PLAN.read_text())['all_situs_triple_positions']}
 for v in views:assert d['views'][v]['actual_opened_by']=='vi_german'
 for k in keys:
  assert k in pool and k not in d['triple_decisions']
  d['triple_decisions'][k]={'section_id':pool[k]['section_id'],'page':pool[k]['page'],'views':views,'printed_prime_count':3,'one_LaTeX_form':r'^{\prime\prime\prime}','NOTATION_row':'N006','finding':finding}
 save(d)
def keys(page,family='zero'):
 p=json.loads(PLAN.read_text());rows=p['zero_positions'] if family=='zero' else p['prime_positions']
 return [x['key'] for x in rows if x['page']==page and (family=='zero' or x['family']==family)]
def external(page,label,source,box,scale,source_id,url,mapping,locator):
 src=Path(source);im=Image.open(src);sz=im.size;im=im.crop(box)
 if scale!=1:im=im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST)
 assert im.width<=1800
 p=CASE/(label+'.png');im.save(p)
 d=load();assert label not in d['views']
 d['sources'][source_id]={'path':str(src),'sha256':sha(src),'dimensions':sz,'observed_manifest_url':url,'mapping_actual_observation':mapping,'locator_scratch_only':locator,'physical_copy_independence':'unestablished'}
 d['views'][label]={'file':p.name,'page':page,'source_id':source_id,'box_xyxy':list(box),'scale':scale,'resampling':'native pixels' if scale==1 else 'nearest-neighbor','size':list(im.size),'sha256':sha(p),'actual_opened_by':None,'finding':None}
 save(d);return str(p)
