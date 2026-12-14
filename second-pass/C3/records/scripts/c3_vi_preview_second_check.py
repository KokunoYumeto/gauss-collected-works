"""Independent exact replay of the current VI notation preview; no source writes.

The verification uses linear unchanged-gap assembly, transported token ranges,
and exact row locations. It does not call the transaction's replay functions.
"""
import collections
import hashlib
import json
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import c3_vi_apply_notation as A
from c3_records import active_path, event

def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()

def assemble(text, edits):
    out, end = [], 0
    for a, b, old, new in sorted(edits):
        assert end <= a <= b <= len(text)
        assert text[a:b] == old
        out.extend((text[end:a], new))
        end = b
    out.append(text[end:])
    return ''.join(out)

def inverse_edits(edits):
    delta, result = 0, []
    for a, b, old, new in sorted(edits):
        c = a + delta
        result.append((c, c + len(new), new, old))
        delta += len(new) - len(old)
    return result

def shifted(pos, prior):
    assert not any(a < pos < b for a, b, old, new in prior)
    return pos + sum(len(new) - len(old) for a, b, old, new in prior if b <= pos)

def starts(text):
    return [0] + [m.end() for m in re.finditer('\n', text)]

plan = A.compile_plan(False)
case = A.D
initial, final = plan['initial'], plan['final']
assigned = collections.defaultdict(list)
for entry in plan['all assigned']:
    assigned[entry['item']['file']].append(entry)

tracked = dict(initial)
prior = collections.defaultdict(list)
phase_receipts, macro_receipts = [], []
total_fragments = total_changes = 0
for phase in plan['phases']:
    for fileplan in phase['files']:
        rel = fileplan['file']
        before, after = fileplan['before'], fileplan['after']
        assert tracked[rel] == before
        edits = [(m['phase range'][0], m['phase range'][1], m['before'], m['after'])
                 for m in fileplan['selected token maps']]
        assert len(edits) == fileplan['changed occurrences']
        assert assemble(before, edits) == after
        assert assemble(after, inverse_edits(edits)) == before
        assert sha(before) == fileplan['before sha256']
        assert sha(after) == fileplan['after sha256']
        row_ranges = []
        used_ranges = set()
        line_starts = starts(before)
        coverage = collections.Counter()
        for row in fileplan['rows']:
            line = int(row['line'])
            low = line_starts[line - 1]
            high = line_starts[line] if line < len(line_starts) else len(before)
            options = []
            a = before.find(row['before'], low)
            while 0 <= a < high:
                b = a + len(row['before'])
                inside = [e for e in edits if a <= e[0] and e[1] <= b]
                crossing = [e for e in edits if e[0] < b and a < e[1] and e not in inside]
                local = [(x-a, y-a, old, new) for x, y, old, new in inside]
                if inside and not crossing and (a, b) not in used_ranges:
                    if assemble(row['before'], local) == row['after']:
                        options.append((a, b, inside))
                a = before.find(row['before'], a+1)
            assert options, (phase['family'], rel, line, row['before'])
            a, b, inside = options[0]
            used_ranges.add((a, b))
            row_ranges.append((a, b, row['before'], row['after']))
            for e in inside:
                coverage[e[:2]] += 1
        assert set(coverage) == {e[:2] for e in edits}
        assert set(coverage.values()) == {1}
        assert assemble(before, row_ranges) == after
        assert assemble(after, inverse_edits(row_ranges)) == before
        # An argument that emits mathematics has a complete invocation row.
        seen_calls = set()
        for entry in assigned[rel]:
            x = entry['item']
            call = x.get('math-emitting call')
            if entry['phase'] != phase['family'] or not call or x['old'] == entry['decision']['desired']:
                continue
            old_start, old_end = call['call start'], call['call end']
            if (old_start, old_end) in seen_calls:
                continue
            seen_calls.add((old_start, old_end))
            assert initial[rel][old_start:old_end] == call['exact invocation']
            a, b = shifted(old_start, prior[rel]), shifted(old_end, prior[rel])
            matching = [r for r in row_ranges if r[:2] == (a, b)]
            assert len(matching) == 1, (phase['family'], rel, call['macro'], a, b)
            r = matching[0]
            assert r[2].startswith('\\' + call['macro'] + '{')
            macro_receipts.append({'edition': fileplan['edition'], 'phase': phase['family'],
                'file': rel, 'macro': call['macro'], 'initial range': [old_start, old_end],
                'phase range': [a, b], 'complete before invocation': r[2],
                'complete after invocation': r[3], 'whole invocation ledger verified': True})
        for m in fileplan['selected token maps']:
            a, b = m['original range']
            assert initial[rel][a:b] == m['before']
            expected = (shifted(a, prior[rel]), shifted(b, prior[rel]))
            assert tuple(m['phase range']) == expected
        prior[rel].extend((m['original range'][0], m['original range'][1], m['before'], m['after'])
                          for m in fileplan['selected token maps'])
        tracked[rel] = after
        phase_receipts.append({'edition': fileplan['edition'], 'phase': phase['family'],
            'file': rel, 'before SHA-256': sha(before), 'after SHA-256': sha(after),
            'exact selected token replacements': len(edits), 'exact ledger fragments': len(row_ranges),
            'independent token forward and inverse': True,
            'independent ledger forward and inverse': True,
            'each changed token belongs to exactly one ledger fragment': True})
        total_fragments += len(row_ranges)
        total_changes += len(edits)

assert tracked == final
file_receipts = []
for rel, before in initial.items():
    assert active_path(rel).read_bytes() == before.encode()
    edits = []
    for entry in assigned[rel]:
        x, desired = entry['item'], entry['decision']['desired']
        if x['old'] != desired:
            edits.append((x['start'], x['end'], x['old'], desired))
    predicted = assemble(before, edits)
    assert predicted == final[rel]
    assert assemble(predicted, inverse_edits(edits)) == before
    assert re.findall(r'\\SourceLeaf\{\d+\}', before) == re.findall(r'\\SourceLeaf\{\d+\}', predicted)
    assert before.count('\r\n') == predicted.count('\r\n')
    assert before.count('\n') == predicted.count('\n')
    if edits:
        file_receipts.append({'file': rel, 'actual preimage SHA-256': sha(before),
            'predicted final SHA-256': sha(predicted), 'replacements': len(edits),
            'raw unchanged gaps retained': True, 'inverse recovers actual bytes': True,
            'SourceLeaf sequence unchanged': True, 'newlines unchanged': True})

dry = json.loads((case / 'notation_dry_run.json').read_text())
dryfiles = {r['file']: r for r in dry['files']}
assert set(dryfiles) == {r['file'] for r in file_receipts}
for r in file_receipts:
    assert dryfiles[r['file']]['before sha256'] == r['actual preimage SHA-256']
    assert dryfiles[r['file']]['after sha256'] == r['predicted final SHA-256']

# The already supplied counterpart map transports the same selected atom.
decisions = {(e['edition'], e['item']['file'], e['item']['start']): e['decision']['desired']
             for e in plan['all assigned']}
for p in plan['paired map']['pairs']:
    a, b = p['original'], p['target']
    assert a['old'] == b['old'] and a['family'] == b['family']
    assert decisions['original', a['file'], a['start']] == decisions[p['edition'], b['file'], b['start']]

receipt = {'volume': 'VI', 'worker': 'vi_pages',
    'status': 'Independent preview replay passed; edition bytes were not mutated.',
    'current files inspected': len(initial), 'changed files': len(file_receipts),
    'exact token replacements': total_changes, 'exact phase ledger fragments': total_fragments,
    'source-target selected-atom pairs': len(plan['paired map']['pairs']),
    'whole emitting invocation phase fragments': len(macro_receipts),
    'macro phase fragment counts': dict(sorted(collections.Counter(r['macro'] for r in macro_receipts).items())),
    'pending native associations at this snapshot': len(plan['pending']),
    'limits': 'This certificate verifies only the exact proposed transaction and its current preimages. It adds no native reading credit and supplies no post-application approval. Pending native associations must be closed before mutation.',
    'proof construction': 'Independent linear unchanged-gap assembly from selected token intervals equals every phase and final output. Inverse intervals are obtained by cumulative length differences and recover the actual input. Exact ledger-row locations cover each selected interval once, and their independent assembly produces the same result. Whole emitting invocations, including all six GaussVIAngle arguments, remain intact ledger fragments.',
    'dry-run projected hashes agree': True, 'file certificates': file_receipts,
    'phase certificates': phase_receipts, 'whole emitting invocation fragments': macro_receipts}
out = case / 'notation_preview_second_check_vi_pages.json'
out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
event('C3-VI-NOTATION-PREVIEW-SECOND', 'vi_pages',
      f"Independent unchanged-gap/token and ledger replay passed for {len(file_receipts)} current files, {total_changes} exact replacements and {total_fragments} fragments; {len(macro_receipts)} complete math-emitting invocation fragments verified. No edition mutation; pending native associations remain separately gated.",
      'computation or formal certificate')
print(json.dumps({k: receipt[k] for k in ('changed files', 'exact token replacements', 'exact phase ledger fragments', 'source-target selected-atom pairs', 'whole emitting invocation phase fragments', 'macro phase fragment counts', 'pending native associations at this snapshot')}, ensure_ascii=False))
