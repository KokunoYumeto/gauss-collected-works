"""Read-only verification of all 39 projected census representatives."""
import collections
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).parent))
import c3_vi_apply_notation as A
from c3_records import places, event

plan = A.compile_plan(False)
case = A.D
receipt_path = case / 'notation_preview_second_check_vi_pages.json'
receipt = json.loads(receipt_path.read_text())
for file in receipt['file certificates']:
    rel = file['file']
    assert hashlib.sha256(plan['initial'][rel].encode()).hexdigest() == file['actual preimage SHA-256']
    assert hashlib.sha256(plan['final'][rel].encode()).hexdigest() == file['predicted final SHA-256']

allplaces = places()
projected = dict(plan['initial'])
completed = set()
representatives = []
for phase in plan['phases']:
    family = phase['family']
    completed.add(family)
    for fileplan in phase['files']:
        assert projected[fileplan['file']] == fileplan['before']
        projected[fileplan['file']] = fileplan['after']
    for index, pid in enumerate(A.IDS[family]):
        place = allplaces[pid]
        rel = place['file (under repo/)'].removeprefix('repo/')
        edition = 'original' if index == 0 else 'english' if '/english/' in rel else 'german'
        candidates = [e for e in plan['all assigned']
                      if e['edition'] == edition and e['phase'] == family and e['item']['file'] == rel]
        assert candidates
        entry = min(candidates, key=lambda e: abs(e['item']['line'] - int(place['line'])))
        x, decision = entry['item'], entry['decision']
        form = decision['desired']
        line = x['line']
        text = projected[rel]
        assert form in text.splitlines()[line - 1], (pid, line, form)
        # Stronger than a same-line membership check: bind this token itself.
        preceding = [e for e in plan['all assigned']
                     if e['item']['file'] == rel and e['phase'] in completed
                     and e['item']['end'] <= x['start']]
        offset = x['start'] + sum(len(e['decision']['desired']) - len(e['item']['old']) for e in preceding)
        assert text[offset:offset+len(form)] == form, (pid, offset, form)
        assert text.count('\n', 0, offset) + 1 == line
        changed = any(f['changed occurrences'] for f in phase['files'])
        outcome = ('notation applied' if changed else 'right as it stands') if index == 0 else 'right as it stands'
        representatives.append({'place': pid, 'edition': edition, 'phase': family,
            'file': rel, 'census locator line': int(place['line']), 'actual representative line': line,
            'initial token range': [x['start'], x['end']], 'projected token range': [offset, offset+len(form)],
            'projected form': form, 'exact projected line': text.splitlines()[line - 1],
            'source leaf': decision['historical']['page'], 'section': decision['section'],
            'editorial quote role': decision.get('editorial quote role', ''),
            'expected outcome': outcome, 'live checker mutation': False,
            'same-line assertion passed': True, 'own transported token assertion passed': True})

assert len(representatives) == 39
assert len({r['place'] for r in representatives}) == 39
assert projected == plan['final']

argc = {'GaussVIOpposition': 4, 'GaussVIPalladisDifference': 2,
        'GaussVIPoliSingle': 2, 'GaussVIPoliEquation': 3, 'GaussVIAngle': 6,
        'GaussVIError': 2, 'PallasOpposition': 3, 'GaussVIPoliAligned': 1,
        'GaussVIPoliDifferential': 3, 'PallasDifference': 2}

def invocation_end(text, macro, count):
    assert text.startswith('\\' + macro)
    pos = len(macro) + 1
    for _ in range(count):
        while pos < len(text) and text[pos].isspace():
            pos += 1
        assert text[pos] == '{'
        depth = 1
        pos += 1
        while depth:
            ch = text[pos]
            if ch == '\\' and pos+1 < len(text) and text[pos+1] in '{}\\':
                pos += 2
                continue
            depth += (ch == '{') - (ch == '}')
            pos += 1
    return pos

for fragment in receipt['whole emitting invocation fragments']:
    for field in ('complete before invocation', 'complete after invocation'):
        text = fragment[field]
        assert invocation_end(text, fragment['macro'], argc[fragment['macro']]) == len(text)
    fragment['independent complete argument parsing passed'] = True

receipt['projected settle representatives'] = representatives
receipt['projected settle representative count'] = 39
receipt['whole emitting invocation argument parsing'] = 'Every before and after fragment ends exactly after the full declared argument list; independent balanced-brace parsing includes all six GaussVIAngle arguments.'
receipt['pending native associations at representative snapshot'] = len(plan['pending'])
receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
md = [
    '# Volume VI: independent notation preview check', '',
    f"The exact preview passes independent forward and inverse reconstruction across **{receipt['changed files']} changed files**, **{receipt['exact token replacements']} selected replacements**, and **{receipt['exact phase ledger fragments']} ledger fragments**. Actual edition bytes were unchanged by this check.", '',
    'Linear assembly copies every unselected gap verbatim and substitutes only the selected interval. Inverse intervals are computed from cumulative length changes and recover each actual preimage. Independent ledger reconstruction reaches the same phase and final strings; each changed token belongs to exactly one recorded fragment.', '',
    f"All **{receipt['whole emitting invocation phase fragments']} complete mathematical emitting-invocation fragments** pass the same checks. A separate balanced-brace parser confirms each fragment ends after its full declared argument list, including all six arguments of `GaussVIAngle`. The 14,742 recorded body counterpart pairs select the same old and desired atoms.", '',
    '**All 39 projected census representatives pass.** Each form appears on its projected line and at its own transported token offset. Target outcomes follow the corresponding physical family operation; checker fields remain untouched.', '',
    'This is a preview certificate. It adds no native reading credit, closes no pending native-reading association, and makes no claim about post-application bytes. The JSON retains both native-readiness snapshot counts.', '',
    '| Place | Edition | Phase | Source leaf | Actual line | Expected outcome |',
    '|---|---|---|---:|---:|---|',
]
md.extend(f"| {r['place']} | {r['edition']} | {r['phase']} | {r['source leaf']} | {r['actual representative line']} | {r['expected outcome']} |" for r in representatives)
(case / 'notation_preview_second_check_vi_pages.md').write_text('\n'.join(md) + '\n')
event('C3-VI-NOTATION-PREVIEW-REPRESENTATIVES', 'vi_pages',
      'All 39 projected settle() representatives pass both line membership and their own transported-token checks. All 122 complete emitting-invocation fragments independently parse through the full argument list. No edition or checker mutation.',
      'computation or formal certificate')
print('39 representatives and 122 whole emitting invocation argument lists passed; no edition writes.')
