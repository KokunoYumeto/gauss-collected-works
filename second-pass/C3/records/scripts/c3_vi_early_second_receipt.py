"""Collect completed, actual independent native readings for VI 252--311.

This verifies the recorded token/image associations; it adds no visual credit.
"""
import collections
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import event

OUT = Path(__file__).resolve().parents[1]
CASE = OUT / 'knowledge/CHEATSHEET/cases/G030'
data = json.loads((CASE / 'native_readings.json').read_text())['readings']
primary = [r for r in data if r.get('worker') == 'root' and 252 <= r['source leaf'] <= 311]
secondary = [r for r in data if r.get('scope id', '').startswith('vi_pages-second-root') and 252 <= r['source leaf'] <= 311]
assert len(primary) == len(secondary) == 40
by_id = {r['scope id']: r for r in secondary}
assert len(by_id) == 40
tokens = {}
images = {}
bindings = []

def key(c):
    return (c['file'], c['start'], c['end'])

for p in sorted(primary, key=lambda r: (r['source leaf'], r['scope id'])):
    s = by_id['vi_pages-second-' + p['scope id']]
    assert s['worker'] == 'vi_pages' and s['source leaf'] == p['source leaf']
    pc, sc = p['selected physical candidates'], s['selected physical candidates']
    assert [key(c) for c in pc] == [key(c) for c in sc]
    for a, b in zip(pc, sc):
        for field in ('old', 'family', 'candidate kind', 'leaf kind ordinal', 'math span'):
            assert a[field] == b[field], (p['scope id'], field)
        if b['candidate kind'] == 'raised':
            assert b['selected atom'] == 'ring'
            # The secondary receipt uses the helper's contour label. Bind its
            # complete TeX atom explicitly to the primary receipt's spelling.
            contour_to_tex = {'ring': r'^{\circ}'}
            assert a['selected atom'] == contour_to_tex[b['selected atom']]
        k = key(b)
        assert k not in tokens, ('duplicate physical credit', k)
        tokens[k] = b
    assert p['images'] == s['images']
    for im in s['images']:
        actual = hashlib.sha256((OUT / im['file']).read_bytes()).hexdigest()
        assert actual == im['SHA-256']
        assert im['file'] not in images or images[im['file']] == actual
        images[im['file']] = actual
    bindings.append({'primary scope': p['scope id'], 'secondary scope': s['scope id'],
                     'source leaf': s['source leaf'], 'exact candidates': len(sc),
                     'finding': s['finding'], 'images': s['images']})

counts = collections.Counter(c['family'] for c in tokens.values())
receipt = {
    'volume': 'VI', 'worker': 'vi_pages', 'purpose': 'Independent second native reading of the exact root-selected scopes 252–311',
    'primary worker': 'root', 'scope count': len(bindings),
    'native leaves': sorted({s['source leaf'] for s in secondary}),
    'unique actual images': len(images), 'unique selected physical positions': len(tokens),
    'families': dict(sorted(counts.items())),
    'exact contour label to TeX atom': {'ring': r'^{\circ}'},
    'result': 'All selected rings and one/two-prime groups agree with the independent primary readings.',
    'limits': 'Only the explicitly selected positions and actually opened images receive reading credit. No whole-page credit, no edition mutation, and no new decision for A0008 or A0018.',
    'association checks': 'Each second-reader row is bound one-to-one to the primary file/start/end, exact old token, family, source ordinal and mathematical span; every named image hash matches its current file. These computations add no visual reading credit.',
    'bindings': bindings,
    'selected physical candidates': list(tokens.values()),
    'actual images': [{'file': k, 'SHA-256': v} for k, v in sorted(images.items())],
}
base = CASE / 'VI_EARLY_252_311_SECOND_vi_pages'
base.with_suffix('.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
lines = [
    '# Volume VI: independent native readings, scans 252–311', '',
    f"Worker **vi_pages** independently opened the native images for all **{len(bindings)} root-selected scopes**, covering **{len(receipt['native leaves'])} leaves**, **{len(images)} distinct images**, and **{len(tokens)} distinct selected physical positions**.", '',
    'The selected raised outlines are circular rings. Each selected prime group has the recorded one or two distinct strokes. No disagreement remains in this bounded selection.', '',
    'The exact per-position receipt stores file offsets, source ordinal, current historical token and mathematical span. The association check proves a one-to-one match to the root primary selection and verifies each image hash. It supplies no additional visual credit.', '',
    'No edition files were changed. The separately recorded doubts A0008 and A0018 retain their own scopes and outcomes. No whole-page credit is claimed.', '',
    '## Counts', '',
    '| Family | Selected positions |', '|---|---:|',
]
lines.extend(f'| {k} | {v} |' for k, v in sorted(counts.items()))
lines += ['', '## Actual bounded readings', '']
for b in bindings:
    lines += [f"### Scan {b['source leaf']}: {b['primary scope']}", '', b['finding'], '',
              '**Actually opened images:** ' + ', '.join('`' + i['file'] + '`' for i in b['images']) + '.', '']
base.with_suffix('.md').write_text('\n'.join(lines))
event('C3-VI-EARLY-252-311-SECOND: vi_pages completed all 40 independent root-selected native scopes, with exact candidate/image associations in knowledge/CHEATSHEET/cases/G030/VI_EARLY_252_311_SECOND_vi_pages.json.',
      'vi_pages', f"{len(tokens)} unique selected physical positions and {len(images)} actually opened native images; all ring and prime readings agree; no edition writes.")
print(json.dumps({k: receipt[k] for k in ('scope count', 'unique actual images', 'unique selected physical positions', 'families')}, ensure_ascii=False))
