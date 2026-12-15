"""Explicit actual-render findings for VIII parts06–08; no automatic view credit."""
from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'out'
REVIEW=OUT/'reviews/VIII'
FILE=REVIEW/'parts06_08_actual_vi_german.json'
EDITIONS=('original','english','german')

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def load():
    if FILE.exists():return json.loads(FILE.read_text())
    worklist=REVIEW/'notation_review_worklist.json'
    d={'worker':'GPT-6 Astra (OpenAI), ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker vi_german',
       'scope':'Final VIII parts06–08 rendered changed contexts in all three readers; no new native reading and no whole-page PAGE_RECORD credit.',
       'worklist':{'path':str(worklist.relative_to(ROOT)),'sha256':sha(worklist)},'manifests':{},'actual_leaf_findings':{},'status':'in progress'}
    for ed in EDITIONS:
        p=REVIEW/f'parts06_08_{ed}_render_manifest.json';m=json.loads(p.read_text())
        d['manifests'][ed]={'path':str(p.relative_to(ROOT)),'sha256':sha(p),'PDF':m['PDF'],'PDF SHA-256':m['PDF SHA-256'],'dpi':m['dpi'],'planned_regions':len(m['regions'])}
    return d

def save(d):FILE.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

def regions(ed,leaf):
    m=json.loads((REVIEW/f'parts06_08_{ed}_render_manifest.json').read_text())
    return [r for r in m['regions'] if r['source leaf']==leaf]

def record(ed,leaf,findings):
    """Caller has actually opened every supplied region; each finding is manual."""
    d=load(); key=f'{ed}:{leaf}';assert key not in d['actual_leaf_findings']
    rr=regions(ed,leaf);assert len(rr)==len(findings),(ed,leaf,len(rr),len(findings))
    result=[]
    for r,f in zip(rr,findings):
        assert f and sha(r['image'])==r['SHA-256']
        result.append({**r,'actually opened by':'vi_german','finding':f})
    w=json.loads((REVIEW/'notation_review_worklist.json').read_text())
    p=next(x for x in w['editions'][ed]['pages'] if x['native leaf']==leaf)
    contexts=[{'file':c['file'],'sha256':c['current sha256'],'line range':c['line range'],'places':c['places']} for c in p['current source contexts']]
    d['actual_leaf_findings'][key]={'edition':ed,'native source leaf locator':leaf,'review targets':p['review targets'],'current source contexts':contexts,'actual regions':result}
    save(d)

def record_all(leaf,findings):
    for ed in EDITIONS:record(ed,leaf,findings)

def progress():
    d=load();return {'leaves_by_edition':{e:sum(v['edition']==e for v in d['actual_leaf_findings'].values()) for e in EDITIONS},'actual_regions':sum(len(v['actual regions']) for v in d['actual_leaf_findings'].values())}
