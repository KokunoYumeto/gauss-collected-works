"""Bounded native zero/ring observations by iii_pages; no edition mutation."""
from pathlib import Path
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import OUT, event

D = OUT / 'knowledge/CHEATSHEET/cases/G025'
RECORD = D / 'SECOND_READ_iii_pages.json'
RECEIPT = D / 'SECOND_READ_iii_pages.md'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def record(leaf, mapping, evidence, names, witness_ambiguities=None):
    inventory = json.loads((D / 'iii_pages_initial_subset.json').read_text())
    occurrences = [a for a in inventory if a['page'] == leaf]
    assert occurrences and evidence.strip() and names
    signs = [mapping] * len(occurrences) if isinstance(mapping, str) else mapping
    assert len(signs) == len(occurrences) and set(signs) <= {'zero', 'ring'}
    data = json.loads(RECORD.read_text()) if RECORD.exists() else {'worker': 'iii_pages', 'volume': 'III', 'leaves': []}
    assert all(r['leaf'] != leaf for r in data['leaves']), 'Duplicate leaf record'
    assets = json.loads((D / 'iii_pages_crop_manifest.json').read_text())
    viewed = []
    for name in names:
        asset = next(a for a in assets if Path(a['image']).name == name)
        assert asset['leaf'] == leaf and sha(OUT / asset['image']) == asset['SHA-256']
        viewed.append({**asset, 'status': 'actually opened by iii_pages'})
    row = {'leaf': leaf, 'count': len(occurrences), 'readings': [], 'evidence': evidence, 'actually opened images': viewed}
    for index, (a, sign) in enumerate(zip(occurrences, signs)):
        reading = {'file': a['file'], 'initial inventory start': a['start'], 'line': a['line'],
                                'initial form': a['old'], 'inventory family': a['family'],
                                'native sign': sign, 'selected atom name': sign,
                                'selected atom': '^{0}' if sign == 'zero' else '^{\\circ}'}
        if witness_ambiguities and index in witness_ambiguities:
            reading['native sign'] = 'witness-qualified; current encoding retained'
            reading['witness contours'] = witness_ambiguities[index]
        row['readings'].append(reading)
    data['leaves'].append(row)
    data['leaves'].sort(key=lambda r:r['leaf'])
    data['status'] = f"{len(data['leaves'])} of 37 assigned leaves recorded"
    data['signs recorded'] = sum(r['count'] for r in data['leaves'])
    data['expected assigned inventory signs'] = len(inventory)
    data['reading scope'] = 'Only the named zero/ring positions and surrounding lines in images actually opened; no whole-leaf reading credit.'
    RECORD.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    text = ['# Volume III — independent later zero/ring readings by iii_pages\n\n',
            data['status'] + f"; {data['signs recorded']} marked signs.\n\n",
            data['reading scope'] + ' The initial inventory supplies locators, not readings. '
            'The machine record supplies the per-occurrence map and every image hash.\n\n']
    for r in data['leaves']:
        counts = {s:sum(a.get('selected atom name',a['native sign'])==s for a in r['readings']) for s in ['zero','ring']}
        ambiguous = sum('witness contours' in a for a in r['readings'])
        qualification = f" {ambiguous} selected encoding(s) are retained with the witness contours qualified below." if ambiguous else ''
        text.extend([f"## Scan {r['leaf']}\n\n", f"{r['count']} positions: {counts['zero']} selected zero atoms; {counts['ring']} selected ring atoms.{qualification}\n\n",r['evidence'] + '\n\n'])
        for a in r['actually opened images']:
            n=Path(a['image']).name;text.append(f"- [{n}]({n}), SHA-256 `{a['SHA-256']}`.\n")
        text.append('\n')
    RECEIPT.write_text(''.join(text))
    event('C3-III-ZERO-RING-LATE-' + str(leaf), 'iii_pages',
          'Actually opened ' + ', '.join(names) + '. ' + evidence +
          ' Exact per-occurrence map and image hashes: G025/SECOND_READ_iii_pages.json. '
          'No edition mutation and no whole-leaf reading credit.', kind='targeted proof check')
    return leaf, row['count']
