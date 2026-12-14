"""Receipt only for native images iv_pages has explicitly opened.

No source or PDF reading is inferred from this helper. The caller supplies
the actual opened filenames and the visual finding for each bounded scope.
"""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
BASE = OUT / 'knowledge/CHEATSHEET/cases/G028'
DEST = OUT / 'reviews/IV/german/native_preparation_iv_pages.json'

def record(leaf, names, finding):
    assert names and finding.strip()
    data = json.loads(DEST.read_text()) if DEST.exists() else {
        'volume': 'IV', 'worker': 'iv_pages',
        'scope': 'Only explicitly opened native image scopes; no PDF comparison or whole-page reading credit.',
        'readings': []}
    assert not any(r['source leaf'] == leaf for r in data['readings'])
    images = []
    for name in names:
        p = BASE / name
        images.append({'image': p.relative_to(OUT).as_posix(),
                       'SHA-256': hashlib.sha256(p.read_bytes()).hexdigest()})
    data['readings'].append({'source leaf': leaf, 'actual native images': images,
                             'finding': finding})
    data['actual native image count'] = len({v['image'] for r in data['readings'] for v in r['actual native images']})
    data['source leaves'] = sorted(r['source leaf'] for r in data['readings'])
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    DEST.with_suffix('.md').write_text('# IV native preparation for German PDF comparison\n\n'
        + data['scope'] + '\n\n' + '\n\n'.join('## Scan ' + str(r['source leaf']) + '\n\n'
        + r['finding'] + '\n\n' + '\n'.join('- `' + v['image'] + '`; SHA-256 `' + v['SHA-256'] + '`.' for v in r['actual native images']) for r in data['readings']) + '\n')
    return {'leaf': leaf, 'images': len(images)}
