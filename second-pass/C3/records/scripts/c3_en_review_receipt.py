"""Record supplied findings only after the named native and PDF images were opened."""
from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import event
OUT=Path(__file__).resolve().parents[1]
DIR=OUT/'reviews/I/english'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def add(leaf,finding,native):
    manifest=json.loads((DIR/'render_manifest.json').read_text())
    rows=[r for r in manifest['regions'] if r['source leaf']==leaf]
    assert rows
    for r in rows:assert sha(OUT/r['image'])==r['SHA-256']
    statepath=DIR/'review_findings.json'
    state=json.loads(statepath.read_text()) if statepath.exists() else {}
    key=str(leaf);assert key not in state,'Already recorded'
    source=[{'image':p,'SHA-256':sha(OUT/p)} for p in native]
    state[key]={'source leaf':leaf,'finding':finding,'PDF SHA-256 at reading':manifest['PDF SHA-256'],'PDF bands viewed':rows,'native crops viewed':source}
    statepath.write_text(json.dumps(state,indent=2,ensure_ascii=False)+'\n')
    render(state)
    event(f'C3-I-EN-REVIEW-{leaf:03d}','i_flags_late',f'English PDF SHA-256 {manifest["PDF SHA-256"]}; actual visual comparison of '+', '.join(r['image'] for r in rows)+' with '+', '.join(native)+'. '+finding,'rendered PDF comparison')
def render(state):
    lines=['# Volume I English rendered review','',
      'Reviewer: `i_flags_late`. Each entry records actual opened PDF bands and native scan crops, with a concrete finding restricted to the changed forms and their surrounding lines. This receipt supplies no whole-page scan-reading credit. The image hashes and PDF hash at each reading are preserved in `review_findings.json`; the current full render manifest is `render_manifest.json`.','',
      f'Completed leaf entries: {len(state)}. Opened PDF bands recorded: {sum(len(r["PDF bands viewed"]) for r in state.values())}.','']
    for key in sorted(state,key=int):
      r=state[key];lines += [f'## Source leaf {key}','',r['finding'],'',f'PDF SHA-256 at reading: `{r["PDF SHA-256 at reading"]}`.','', 'PDF images actually opened:','']
      lines += ['- `'+p['image']+'`' for p in r['PDF bands viewed']]
      lines += ['', 'Native crops actually opened:','']+['- `'+p['image']+'`' for p in r['native crops viewed']]+['']
    (DIR/'receipt.md').write_text('\n'.join(lines))
