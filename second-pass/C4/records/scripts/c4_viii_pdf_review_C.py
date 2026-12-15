"""Record explicit, actually opened VIII part09 PDF regions; no inferred view credit."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'out'
REVIEW = OUT / 'reviews/VIII'
FILE = REVIEW / 'part09_actual_restore.json'
NATIVE = OUT / 'knowledge/CHEATSHEET/cases/G081/group_C/native_readings.json'
EDITIONS = ('original', 'english', 'german')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def regions(edition, leaf):
    manifest = json.loads((REVIEW / edition / 'part09_render_manifest.json').read_text())
    return [r for r in manifest['regions'] if r['source leaf'] == leaf]

def load():
    if FILE.exists():
        return json.loads(FILE.read_text())
    worklist = REVIEW / 'notation_review_worklist.json'
    data = {'worker': 'GPT-6 Astra (OpenAI), ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker restore',
            'scope': 'Actually opened final VIII part09 changed PDF contexts, with separately identified native comparison crops. No whole-page PAGE_RECORD credit and no new mathematical proof claim.',
            'worklist': {'path': str(worklist.relative_to(ROOT)), 'sha256': sha(worklist)},
            'prior native primary': {'path': str(NATIVE.relative_to(ROOT)), 'sha256': sha(NATIVE)},
            'manifests': {}, 'actual_leaf_findings': {}, 'status': 'in progress'}
    for ed in EDITIONS:
        path = REVIEW / ed / 'part09_render_manifest.json'
        m = json.loads(path.read_text())
        assert sha(OUT / m['PDF']) == m['PDF SHA-256']
        data['manifests'][ed] = {'path': str(path.relative_to(ROOT)), 'sha256': sha(path),
                                'PDF': m['PDF'], 'PDF SHA-256': m['PDF SHA-256'],
                                'dpi': m['dpi'], 'planned regions': len(m['regions'])}
    return data

def record(edition, leaf, findings, native_keys=()):
    """The caller supplies findings only after opening every credited region."""
    data = load()
    key = f'{edition}:{leaf}'
    assert key not in data['actual_leaf_findings']
    rr = regions(edition, leaf)
    assert len(rr) == len(findings), (edition, leaf, len(rr), len(findings))
    actual = []
    for region, finding in zip(rr, findings):
        assert finding and sha(region['image']) == region['SHA-256']
        actual.append({**region, 'actually opened by': 'restore', 'finding': finding})
    native = json.loads(NATIVE.read_text())['views']
    native_views = []
    for name in native_keys:
        view = native[name]
        assert sha(ROOT / view['path']) == view['image_sha256']
        native_views.append({'key': name, **view, 'reopened for final PDF comparison': True})
    worklist = json.loads((REVIEW / 'notation_review_worklist.json').read_text())
    page = next(p for p in worklist['editions'][edition]['pages'] if p['native leaf'] == leaf)
    contexts = [{'file': c['file'], 'sha256': c['current sha256'], 'line range': c['line range'],
                 'places': c['places']} for c in page['current source contexts']]
    data['actual_leaf_findings'][key] = {'edition': edition, 'native source leaf locator': leaf,
        'review targets': page['review targets'], 'current source contexts': contexts,
        'actual regions': actual, 'native crops actually reopened': native_views,
        'recorded UTC': datetime.now(timezone.utc).isoformat(timespec='seconds')}
    FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

def progress():
    d = load()
    return {'leaves by edition': {e: sum(v['edition'] == e for v in d['actual_leaf_findings'].values()) for e in EDITIONS},
            'actual regions': sum(len(v['actual regions']) for v in d['actual_leaf_findings'].values())}
