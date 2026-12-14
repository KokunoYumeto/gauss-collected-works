"""Append iv_pages' actual independent native readings of IV raised signs.

Each call supplies an explicitly viewed image list and per-leaf findings. The
primary receipt supplies lexical locations, never the independent glyph choice.
"""
from pathlib import Path
import hashlib
import json
from c3_records import ROOT, OUT, event

D = OUT/'knowledge/CHEATSHEET/cases/G028'
R = D/'IV_LATE_RAISED_SECOND_iv_pages.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record_batch(batch_id, findings, opened_names, ordinal_overrides=None):
    """findings maps leaf to (count, native reading, observation).

    The glyph reading is chosen by actual independent image inspection before
    this function is called. No generated image is credited automatically.
    """
    ordinal_overrides = ordinal_overrides or {}
    p = json.loads((D/'IV_LATE_RAISED_PRIMARY_iv_figures.json').read_text())
    manifest = json.loads((D/'iv_figures_crop_manifest.json').read_text())
    prior = json.loads(R.read_text()) if R.exists() else {
        'worker':'iv_pages', 'volume':'IV',
        'scope':'Independent second native readings of the assigned late raised-sign positions; no edition writes or whole-page credit.',
        'readings':[], 'actually opened images':[], 'leaf findings':[], 'batches':[]}
    assert batch_id not in {b['id'] for b in prior['batches']}
    assert not set(findings).intersection({r['leaf'] for r in prior['readings']})
    assert len(set(opened_names)) == len(opened_names)
    images = []
    for name in opened_names:
        matches = [r for r in manifest if Path(r['image']).name == name]
        assert len(matches) == 1, (name,len(matches))
        r = matches[0]
        assert r['leaf'] in findings
        path = ROOT/r['image']
        assert sha(path) == r['sha256']
        assert sha(ROOT/r['source']) == r['source sha256']
        images.append({k:v for k,v in r.items() if k != 'opened'})
        images[-1]['independent status'] = 'actually opened by iv_pages'
    opened = {r['image'] for r in images}
    new = []
    for leaf,(count,reading,observation) in findings.items():
        rows = [r for r in p['readings'] if r['leaf']==leaf]
        assert len(rows)==count
        assert reading in ('raised zero','ring','unresolved')
        assert sorted(r['ordinal'] for r in rows)==list(range(1,count+1))
        for r in rows:
            source_crops = r.get('native crops actually opened', r.get('native crop group actually opened'))
            assert source_crops and set(source_crops)<=opened
            row_reading, row_observation = ordinal_overrides.get((leaf,r['ordinal']),(reading,observation))
            assert row_reading in ('raised zero','ring','unresolved','no raised sign')
            new.append({'leaf':leaf,'ordinal':r['ordinal'],'file':r['file'],
                        'range':r['range'],'math span':r['math span'],
                        'independent native reading':row_reading,
                        'selected atom':{'raised zero':r'^{0}','ring':r'^{\circ}','unresolved':'unresolved','no raised sign':''}[row_reading],
                        'evidence':row_observation,
                        'native crops actually opened by iv_pages':source_crops,
                        'edition edit':False})
        leaf_readings={r['independent native reading'] for r in new if r['leaf']==leaf}
        prior['leaf findings'].append({'leaf':leaf,'count':count,'reading':reading if len(leaf_readings)==1 else 'mixed: '+', '.join(sorted(leaf_readings)),'evidence':observation})
    prior['readings'] += new
    prior['actually opened images'] += images
    prior['batches'].append({'id':batch_id,'leaves':list(findings),'positions':len(new),'actual images':opened_names})
    prior['completed leaves'] = sorted({r['leaf'] for r in prior['readings']})
    prior['completed positions'] = len(prior['readings'])
    prior['actual image count'] = len(prior['actually opened images'])
    R.write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n')
    lines=['# Volume IV — independent late raised-sign readings\n\n',
           f"Worker iv_pages has actually opened {prior['actual image count']} witness crops for {len(prior['completed leaves'])} leaves and {prior['completed positions']} ordered positions. No edition mutation or whole-page reading credit is made.\n\n"]
    for r in sorted(prior['leaf findings'],key=lambda x:x['leaf']):
        lines += [f"## Scan {r['leaf']} — {r['count']} positions\n\n",r['evidence']+'\n\n',
                  'Actually opened images:\n\n']
        for im in prior['actually opened images']:
            if im['leaf']==r['leaf']:
                lines.append(f"- `{im['image']}`, SHA-256 `{im['sha256']}`, ordinals {im['ordinals']}.\n")
        lines.append('\n')
    (D/'IV_LATE_RAISED_SECOND_iv_pages.md').write_text(''.join(lines))
    event('C3-IV-RAISED-SECOND-'+batch_id,'iv_pages',
          'Actually opened '+str(len(images))+' named native crops for scans '+', '.join(map(str,findings))+'. Independently read '+str(len(new))+' ordered raised signs. Leaf-specific contours, exact source ranges, candidate math spans, selected atoms and image/source hashes are recorded in G028/IV_LATE_RAISED_SECOND_iv_pages.json. No generated-only images counted; no edition writes or whole-page credit.',
          kind='targeted proof check')
    return len(prior['completed leaves']),prior['completed positions'],prior['actual image count']
