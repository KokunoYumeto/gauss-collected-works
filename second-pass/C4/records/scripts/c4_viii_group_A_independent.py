"""Independent actual image and candidate readings for VIII notation group A.
This records explicit observations only after view_image has returned the image.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]
CASE=ROOT/'out/knowledge/CHEATSHEET/cases/G081/group_A'
FILE=CASE/'independent_vi_german.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load():
 if FILE.exists():return json.loads(FILE.read_text())
 return {'reader':'GPT-6 Astra (OpenAI), ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker vi_german','scope':'Independent group A actual bounded notation readings; no whole-page credit and no source application','candidate_pins_sha256':sha(CASE/'candidate_pins.json'),'views':{},'zero_decisions':{},'prime_decisions':{},'prime_scope_findings':{},'pending':[]}
def save(d):FILE.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def viewed(names,reading,origin='root'):
 d=load()
 if origin=='root':
  pool={x['file'].removesuffix('.png'):x for x in json.loads((CASE/'crop_inventory.json').read_text())}
  for n in names:
   m=pool[n];p=CASE/m['file'];assert sha(p)==m['sha256'];d['views'][n]={'path':str(p.relative_to(ROOT)),'image_sha256':m['sha256'],'source_path':m['source'],'source_sha256':m['source_sha256'],'box':m['box'],'scale':m['scale'],'resampling':'native pixels' if m['scale']==1 else 'nearest-neighbor','actual_opened_by':'vi_german','reading':reading}
 else:
  pool=json.loads((CASE/'prime_primary_restore.json').read_text())['views']
  for n in names:
   m=pool[n];p=ROOT/m['path'];assert sha(p)==m['image_sha256'];d['views'][n]={k:m[k] for k in ['path','image_sha256','native_page','source_path','source_sha256','source_dimensions','box','factor','resampling','image_size']};d['views'][n].update(actual_opened_by='vi_german',reading=reading)
 save(d)
def zero(keys,views,reading,form=r'^{0}',row='N001'):
 d=load();pool={x['key']:x for x in json.loads((CASE/'native_readings.json').read_text())['zero_decisions']}
 for v in views:assert v in d['views']
 for key in keys:
  assert key not in d['zero_decisions'];m=pool[key];d['zero_decisions'][key]={k:m[k] for k in ['file','offset','line','native_page','token','family']};d['zero_decisions'][key].update(evidence=views,reading=reading,desired=form,notation_row=row)
 save(d)
def zkeys(page):return [x['key'] for x in json.loads((CASE/'native_readings.json').read_text())['zero_decisions'] if x['native_page']==page]
def targets(keys,views,count,reading):
 d=load();pool=json.loads((CASE/'prime_primary_restore.json').read_text())['individual_decisions']
 for v in views:assert v in d['views']
 for key in keys:
  assert key not in d['prime_decisions'];m=pool[key];d['prime_decisions'][key]={k:m[k] for k in ['file','offset','line','source_raw_sha256','source_token','native_page','section_id','target_reason']};d['prime_decisions'][key].update(evidence=views,printed_prime_count=count,reading=reading)
 save(d)
def root_primes(keys,views,count,reading):
 d=load();pool={x['key']:x for x in json.loads((CASE/'native_readings.json').read_text())['prime_decisions']}
 for v in views:assert v in d['views']
 for key in keys:
  assert key not in d['prime_decisions'];m=pool[key];d['prime_decisions'][key]={k:m[k] for k in ['file','offset','line','native_page','token','family']};d['prime_decisions'][key].update(evidence=views,printed_prime_count=count,reading=reading)
 save(d)
def scopes(ids,views,families,reading):
 d=load();pool=json.loads((CASE/'prime_primary_restore.json').read_text())['prime_scope_findings']
 for v in views:assert v in d['views']
 for sid in ids:
  assert sid not in d['prime_scope_findings'];d['prime_scope_findings'][sid]={'unit':pool[sid]['unit'],'evidence':views,'families_actually_seen':families,'reading':reading,'scope_limit':'Actual local form witness; no claim to opening every ordinary single/double occurrence.'}
 save(d)
def target_counts(view,counts,reading):
 pool=json.loads((CASE/'prime_primary_restore.json').read_text())['individual_decisions']
 rows={k:v for k,v in pool.items() if view in v['view_ids']}
 assert rows
 for key,v in rows.items():
  count=counts if isinstance(counts,int) else counts[v['offset']]
  targets([key],[view],count,reading)
