"""Record explicit independent image readings of root's early IV scopes."""
from pathlib import Path
import hashlib
import json
from c3_records import ROOT, OUT, event

D=OUT/'knowledge/CHEATSHEET/cases/G028'
R=D/'IV_EARLY_RAISED_SECOND_iv_pages.json'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def record(batch, findings, opened_names):
    """findings: explicit leaf -> (candidate count, contour, unique finding)."""
    primary=json.loads((D/'root_early_zero_readings.json').read_text())
    inventory=json.loads((D/'raised_sign_candidates.json').read_text())['leaves']
    manifests={}
    for r in json.loads((D/'root_crop_manifest.json').read_text()):
        manifests[r['image']]={'leaf':r['leaf'],'image':r['image'],'box':r['box'],
            'image SHA-256':r['image SHA-256'],'native SHA-256':r['native SHA-256']}
    for r in json.loads((D/'early_zero_crop_locators.json').read_text())['leaves']:
        for im in r['images']:
            name=Path(im['file']).name
            manifests[name]={'leaf':r['source leaf'],'image':name,'box':im['box'],
                'image SHA-256':im['SHA-256'],'native SHA-256':r['source SHA-256']}
    prior=json.loads(R.read_text()) if R.exists() else {
        'worker':'iv_pages','volume':'IV',
        'scope':'Independent second reading of the assigned 36 early leaves from scan 73 through scan 262. Every credited sign was viewed in a native crop; the non-emitting phantom candidate is separately excluded. No edition writes or whole-page credit.',
        'leaves':[],'readings':[],'actually opened images':[],'batches':[]}
    assert batch not in {b['id'] for b in prior['batches']}
    assert not set(findings)&{r['leaf'] for r in prior['leaves']}
    assert len(opened_names)==len(set(opened_names))
    images=[]
    for name in opened_names:
        m=manifests[name];assert m['leaf'] in findings
        assert sha(D/name)==m['image SHA-256']
        assert sha(ROOT/f"scans/IV/IV_s{m['leaf']:04d}.png")==m['native SHA-256']
        images.append({**m,'actual status':'actually opened independently by iv_pages'})
    for leaf,(count,contour,finding) in findings.items():
        assert contour in ('raised zero','ring')
        rows=inventory[str(leaf)];assert len(rows)==count
        p=next(x for x in primary['leaves'] if x['leaf']==leaf)
        assert set(p['actual images'])<=set(opened_names)
        decisions=[]
        for r in rows:
            emits=r['emits its glyphs'];ordinal=r['leaf kind ordinal']
            decision=contour if emits else 'non-emitting phantom token; no printed sign credited'
            atom={'raised zero':r'^{0}','ring':r'^{\circ}'}[contour] if emits else r['same atoms']
            row={'leaf':leaf,'ordinal':ordinal,'file':r['file'],'range':[r['start'],r['end']],
                 'line':r['line'],'math span':r['math span'],'emits its glyphs':emits,
                 'independent reading':decision,'selected atom':atom,'evidence':finding,
                 'actual native images':p['actual images'] if emits else [],
                 'phantom wrappers':r['phantom wrappers'],'edition edit':False}
            prior['readings'].append(row)
            decisions.append({'ordinal':ordinal,'independent reading':decision,'selected atom':atom})
        prior['leaves'].append({'leaf':leaf,'candidate count':count,
             'emitting signs actually read':sum(r['emits its glyphs'] for r in rows),
             'actual images':p['actual images'],'decisions':decisions,'finding':finding})
    prior['actually opened images']+=images
    prior['batches'].append({'id':batch,'leaves':list(findings),'actual images':opened_names})
    prior['completed candidate positions']=len(prior['readings'])
    prior['emitting positions actually read']=sum(r['emits its glyphs'] for r in prior['readings'])
    prior['completed leaves']=len(prior['leaves'])
    prior['actual image count']=len(prior['actually opened images'])
    R.write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n')
    md=['# Volume IV — independent early raised-sign reading\n\n',
        f"Worker iv_pages has read {prior['emitting positions actually read']} emitting positions on {prior['completed leaves']} leaves, within {prior['completed candidate positions']} lexical candidates, using {prior['actual image count']} actual native crop views. No edition writes or whole-page credit.\n\n"]
    for r in sorted(prior['leaves'],key=lambda x:x['leaf']):
        md += [f"## Scan {r['leaf']}\n\n",r['finding']+'\n\n','Actually opened images:\n\n']
        for im in prior['actually opened images']:
            if im['leaf']==r['leaf']:
                md.append(f"- `{im['image']}`, SHA-256 `{im['image SHA-256']}`.\n")
        md.append('\n')
    R.with_suffix('.md').write_text(''.join(md))
    event('C3-IV-EARLY-SECOND-'+batch,'iv_pages',
          'Independently opened '+str(len(images))+' native crops for scans '+', '.join(map(str,findings))+'. Exact ordinal decisions, lexical locations, actual image hashes and native source hashes are in G028/IV_EARLY_RAISED_SECOND_iv_pages.json. No edition writes or whole-page credit.',kind='targeted proof check')
    return prior['completed leaves'],prior['completed candidate positions'],prior['emitting positions actually read'],prior['actual image count']
