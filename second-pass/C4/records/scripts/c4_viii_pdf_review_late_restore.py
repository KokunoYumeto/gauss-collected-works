"""Record explicit late-VIII actual paired-image views supplied by the worker."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'out';REVIEW=OUT/'reviews/VIII'
FILE=REVIEW/'late440_457_actual_restore.json'
EDITIONS=('original','english','german');LEAVES=tuple(range(440,450))+(455,456,457)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pairs(ed,leaf):return [x for x in json.loads((REVIEW/f'root_{ed}_view_pairs.json').read_text())['pairs'] if x['native leaf']==leaf]
def load():
 if FILE.exists():return json.loads(FILE.read_text())
 wl=REVIEW/'notation_review_worklist.json';g=OUT/'knowledge/CHEATSHEET/cases/G081/group_D'
 d={'worker':'GPT-6 Astra (OpenAI), ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker restore','scope':'Actually opened final VIII changed contexts on native440–449 and455–457 in all three editions. Exact-pixel paired images retain every member region; no whole-page PAGE_RECORD or blanket mathematical claim.','worklist':{'path':str(wl.relative_to(ROOT)),'sha256':sha(wl)},'prior_native_evidence':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for p in (g/'native_review.json',g/'independent_root.json')],'manifests':{},'actual_leaf_findings':{},'status':'in progress'}
 for e in EDITIONS:
  p=REVIEW/f'root_{e}_render_manifest.json';m=json.loads(p.read_text());pp=REVIEW/f'root_{e}_view_pairs.json';assert sha(OUT/m['PDF'])==m['PDF SHA-256']
  rr=[x for x in m['regions'] if x['source leaf'] in LEAVES]
  d['manifests'][e]={'path':str(p.relative_to(ROOT)),'sha256':sha(p),'pairs path':str(pp.relative_to(ROOT)),'pairs sha256':sha(pp),'PDF':m['PDF'],'PDF SHA-256':m['PDF SHA-256'],'dpi':m['dpi'],'planned regions':len(rr)}
 return d
def save(d):FILE.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def record(ed,leaf,findings,native_paths=()):
 d=load();key=f'{ed}:{leaf}';assert leaf in LEAVES and key not in d['actual_leaf_findings'];rr=pairs(ed,leaf);assert len(rr)==len(findings),(ed,leaf,len(rr),len(findings));actual=[]
 for p,f in zip(rr,findings):
  assert f
  for m in p['members']:assert sha(m['image'])==m['SHA-256']
  actual.append({**p,'pair SHA-256':sha(p['image']),'actually opened by':'restore','finding':f})
 wl=json.loads((REVIEW/'notation_review_worklist.json').read_text());page=next(x for x in wl['editions'][ed]['pages'] if x['native leaf']==leaf)
 native=[{'path':str(Path(p).relative_to(ROOT) if Path(p).is_absolute() else p),'sha256':sha(p),'actually reopened by':'restore'} for p in native_paths]
 d['actual_leaf_findings'][key]={'edition':ed,'native source leaf locator':leaf,'review targets':page['review targets'],'current source contexts':[{'file':c['file'],'sha256':c['current sha256'],'line range':c['line range'],'places':c['places']} for c in page['current source contexts']],'actual paired views':actual,'native crops actually reopened':native,'recorded UTC':datetime.now(timezone.utc).isoformat(timespec='seconds')};save(d)
def progress():
 d=load();return {'leaves by edition':{e:sum(v['edition']==e for v in d['actual_leaf_findings'].values()) for e in EDITIONS},'actual pairs':sum(len(v['actual paired views']) for v in d['actual_leaf_findings'].values()),'actual regions':sum(len(p['members']) for v in d['actual_leaf_findings'].values() for p in v['actual paired views'])}
