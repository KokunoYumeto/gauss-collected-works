"""Run only after vi_notation signals stable applied bytes. No edition writes."""
import collections
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).parent))
import c3_vi_notation as N
from c3_records import read_tsv, event

def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()

def assemble(text, edits):
    chunks, end = [], 0
    for a, b, old, new in sorted(edits):
        assert end <= a <= b <= len(text)
        assert text[a:b] == old
        chunks.extend((text[end:a], new))
        end = b
    chunks.append(text[end:])
    return ''.join(chunks)

def inverse(edits):
    delta, result = 0, []
    for a, b, old, new in sorted(edits):
        c = a + delta
        result.append((c, c + len(new), new, old))
        delta += len(new) - len(old)
    return result

case = N.CASE
preview = json.loads((case/'notation_preview_second_check_vi_pages.json').read_text())
applied = json.loads((case/'notation_applied_receipt.json').read_text())
assert applied['status'].startswith('applied;')
current = {}
for edition in N.EDITIONS:
    files, _, _ = N.inventory(edition)
    assert not set(current).intersection(files)
    current.update(files)
hashrows = {r['file']: r for r in preview['all reached file hashes']}
assert set(current) == set(hashrows)
for rel, text in current.items():
    assert sha(text) == hashrows[rel]['projected final SHA-256'], rel

phase_checks = {(r['phase'], r['file']): r for r in preview['phase certificates']}
assert len(phase_checks) == len(applied['phases'])
reverse = dict(current)
allmaps = collections.defaultdict(list)
for p in reversed(applied['phases']):
    rel = p['file']
    check = phase_checks[p['family'], rel]
    assert p['before sha256'] == check['before SHA-256']
    assert p['after sha256'] == check['after SHA-256']
    assert sha(reverse[rel]) == p['after sha256']
    edits = [(m['phase range'][0], m['phase range'][1], m['before'], m['after'])
             for m in p['selected token maps']]
    reverse[rel] = assemble(reverse[rel], inverse(edits))
    assert sha(reverse[rel]) == p['before sha256']
    allmaps[rel].extend(p['selected token maps'])
for rel, text in reverse.items():
    assert sha(text) == hashrows[rel]['actual preimage SHA-256'], rel

ledgers = collections.defaultdict(list)
for edition, (_, _, name) in N.EDITIONS.items():
    for row in read_tsv(name):
        basis = row.get('what the scan shows') or row.get('why', '')
        if row.get('volume') != 'VI' or not basis.startswith('C3 VI notation phase '):
            continue
        family = basis.split('C3 VI notation phase ',1)[1].split('.',1)[0]
        ledgers[family, row['file']].append(row)
assert set(ledgers) == set(phase_checks)
forward = dict(reverse)
ledger_total = 0
for p in applied['phases']:
    rel = p['file']
    before = forward[rel]
    assert sha(before) == p['before sha256']
    edits = [(m['phase range'][0], m['phase range'][1], m['before'], m['after'])
             for m in p['selected token maps']]
    after = assemble(before, edits)
    assert sha(after) == p['after sha256']
    line_starts = [0] + [m.end() for m in re.finditer('\n', before)]
    used = set()
    blocks = []
    coverage = collections.Counter()
    rows = ledgers[p['family'], rel]
    assert len(rows) == phase_checks[p['family'], rel]['exact ledger fragments']
    for row in rows:
        line = int(row['line'])
        low = line_starts[line-1]
        high = line_starts[line] if line < len(line_starts) else len(before)
        a = before.find(row['before'], low)
        options = []
        while 0 <= a < high:
            b = a + len(row['before'])
            inside = [e for e in edits if a <= e[0] and e[1] <= b]
            crossing = [e for e in edits if e[0] < b and a < e[1] and e not in inside]
            if inside and not crossing and (a,b) not in used:
                local = [(x-a,y-a,old,new) for x,y,old,new in inside]
                if assemble(row['before'],local) == row['after']:
                    options.append((a,b,inside))
            a = before.find(row['before'],a+1)
        assert options, (p['family'],rel,line,row['before'])
        a,b,inside = options[0]
        used.add((a,b));blocks.append((a,b,row['before'],row['after']))
        for e in inside:coverage[e[:2]] += 1
    assert set(coverage) == {e[:2] for e in edits}
    assert set(coverage.values()) == {1}
    assert assemble(before,blocks) == after
    assert assemble(after,inverse(blocks)) == before
    forward[rel] = after
    ledger_total += len(rows)
assert forward == current

representatives = []
for old in preview['projected settle representatives']:
    r = dict(old)
    rel = r['file']
    start = r['initial token range'][0]
    offset = start + sum(len(m['after'])-len(m['before'])
                         for m in allmaps[rel] if m['original range'][1] <= start)
    form = r['projected form']
    text = current[rel]
    assert text[offset:offset+len(form)] == form, r['place']
    line = text.count('\n',0,offset)+1
    assert line == r['actual representative line']
    r.update({'actual final token range':[offset,offset+len(form)],
              'actual final line':text.splitlines()[line-1],
              'actual final file SHA-256':sha(text),
              'own current token verified':True})
    representatives.append(r)
    print(json.dumps({'place':r['place'],'edition':r['edition'],'source leaf':r['source leaf'],
                      'line':line,'form':form,'current context':text[max(0,offset-65):offset+len(form)+65]},ensure_ascii=False))
assert len(representatives) == 39

result = {'volume':'VI','worker':'vi_pages','status':'Actual applied bytes match the independently verified preview.',
    'all reached paths':len(current),'changed paths':sum(r['changed by notation'] for r in hashrows.values()),
    'exact physical replacements':sum(len(v) for v in allmaps.values()),
    'actual exact ledger fragments':ledger_total,'actual representative count':len(representatives),
    'proof':'All reached current hashes equal projected final hashes. Independent reverse selected-token assembly recovers every saved actual preimage; forward selected-token and actual-ledger assembly recovers current bytes. Each changed token is covered exactly once. Every representative is checked at its own final transported offset and exact line.',
    'limits':'No new native reading credit or edition mutation. Checker fields are left for the coordinated release record.',
    'current file hashes':[{'file':p,'SHA-256':sha(t)} for p,t in sorted(current.items())],
    'actual current representatives':representatives}
(case/'notation_post_application_second_check_vi_pages.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
event('C3-VI-NOTATION-ACTUAL-SECOND','vi_pages',
      f"All {len(current)} reached paths, including 756 changed paths, match the independently proved preview. Actual selected-token and ledger inverse/forward checks pass; all 39 current representatives verified at their own offsets. No edition or checker writes.",
      'computation or formal certificate')
print('ACTUAL CHECK PASSED',len(current),ledger_total)
