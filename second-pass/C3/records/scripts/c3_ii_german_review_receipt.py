"""Record explicit, actually completed II German notation-band views."""
from pathlib import Path
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import event

OUT = Path(__file__).resolve().parents[1]
DIR = OUT / 'reviews/II/german'
ASSIGNED = [21, 72, 86, 91, 129, 165, 216, 237, 255, 256, 265, 272, 276, 277, 303, 315, 353, 364, 365, 404]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def add(leaf, finding, native):
    assert leaf in ASSIGNED
    manifest = json.loads((DIR / 'render_manifest.json').read_text())
    assert sha(OUT / manifest['PDF']) == manifest['PDF SHA-256']
    rows = [r for r in manifest['regions'] if r['source leaf'] == leaf]
    assert rows
    for row in rows:
        assert sha(OUT / row['image']) == row['SHA-256']
    statepath = DIR / 'ii_notation_review.json'
    state = json.loads(statepath.read_text()) if statepath.exists() else {}
    assert str(leaf) not in state
    source = [{'image': p, 'SHA-256': sha(OUT / p)} for p in native]
    state[str(leaf)] = {
        'source leaf': leaf,
        'finding': finding,
        'PDF SHA-256 at reading': manifest['PDF SHA-256'],
        'PDF bands actually opened': rows,
        'native witnesses actually opened earlier in this run': source,
    }
    statepath.write_text(json.dumps(state, indent=2, ensure_ascii=False) + '\n')
    render(state)
    event(f'C3-II-DE-NOTATION-REVIEW-{leaf:03d}', 'ii_notation',
          f'German PDF {manifest["PDF SHA-256"]}; actual opened bands: '
          + ', '.join(r['image'] for r in rows)
          + '. Compared with the cited native witnesses already read in this run. '
          + finding, 'targeted proof check')

def render(state):
    lines = [
        '# Volume II German notation review', '',
        'Reviewer: `ii_notation`. Scope: the notation and surrounding lines in the 20 assigned source leaves. Every listed PDF band was actually opened. The native witnesses were actually opened during the preceding source reading in this run; their prior evidence receipts remain in G021. These bounded comparisons supply no whole-page reading credit and do not include the seven figure leaves reviewed by another worker.', '',
        f'Completed leaves: {len(state)} / {len(ASSIGNED)}. Actual opened PDF bands: {sum(len(r["PDF bands actually opened"]) for r in state.values())}.', '',
        'Exact image/PDF hashes and the render-manifest locators are retained in `ii_notation_review.json`.', '',
    ]
    for leaf in sorted(state, key=int):
        row = state[leaf]
        lines += [f'## Source leaf {leaf}', '', row['finding'], '',
                  f'PDF SHA-256: `{row["PDF SHA-256 at reading"]}`.', '',
                  'PDF bands actually opened:', '']
        lines += ['- `' + p['image'] + '`' for p in row['PDF bands actually opened']]
        lines += ['', 'Native witnesses actually opened earlier in this run:', '']
        lines += ['- `' + p['image'] + '`' for p in row['native witnesses actually opened earlier in this run']]
        lines += ['']
    (DIR / 'ii_notation_receipt.md').write_text('\n'.join(lines))

if __name__ == '__main__':
    item = json.loads(sys.argv[1])
    add(item['leaf'], item['finding'], item['native'])
