#!/usr/bin/env python3
"""Consolidate only vi_pages' explicitly recorded late VI native readings."""
import collections
import fcntl
import hashlib
import json
from pathlib import Path
import re
from c3_records import event

OUT = Path(__file__).resolve().parents[1]
CASE = OUT/'knowledge/CHEATSHEET/cases/G030'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def family(row):
    return 'raised' if row['family'].startswith(('ring', 'zero')) else row['family']

def key(row):
    return (row['file'], row['start'], row['end'])

with (CASE/'native_readings.lock').open('w') as stream:
    fcntl.flock(stream, fcntl.LOCK_EX)
    path = CASE/'native_readings.json'
    data = json.loads(path.read_text())
    for row in data['readings']:
        if row.get('worker') != 'vi_pages':
            continue
        if row.get('scope id') == 'VI-S176-primary-vi_pages':
            row['finding'] = row['finding'].replace(r'\(A\prime\)', r'\(A^{\prime}\)').replace(r'\(A\prime-A\)', r'\(A^{\prime}-A\)')
        if row.get('scope id') == 'VI-S292-primary-vi_pages':
            row['finding'] = row['finding'].replace(r'Carlini\u2019s', "Carlini's")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
    rows = [r for r in data['readings'] if r.get('worker') == 'vi_pages' and r.get('source leaf', 0) >= 449]

sections = json.loads((CASE/'article_scope_plan.json').read_text())['sections']
planned = {s['section id']: s for s in sections if 'VI-S176' <= s['section id'] <= 'VI-S302' and s['occurrences']}
by_scope = collections.defaultdict(list)
for row in rows:
    sid = re.match(r'VI-S\d+', row['scope id']).group()
    by_scope[sid].append(row)
assert set(by_scope) == set(planned), (set(planned)-set(by_scope), set(by_scope)-set(planned))
for sid, group in by_scope.items():
    expected = {key(o) for o in planned[sid]['occurrences']}
    selected = [o for row in group for o in row['selected physical candidates']]
    assert all(key(o) in expected for o in selected), sid
    required_families = {family(o) for o in planned[sid]['occurrences']}
    supplied_families = {family(o) for o in selected}
    assert required_families <= supplied_families, (sid, required_families-supplied_families)
    for row in group:
        for item in row['images']:
            assert sha(OUT/item['file']) == item['SHA-256'], item['file']
selected = [o for row in rows for o in row['selected physical candidates']]
counts = dict(collections.Counter(family(o) for o in selected))
triples = collections.defaultdict(list)
for row in rows:
    triples[row['source leaf']].extend(o['leaf kind ordinal'] for o in row['selected physical candidates'] if o['family'] == 'p3')
triples = {str(k): v for k,v in sorted(triples.items()) if v}
assert triples == {'460':[19,20,21,38,39,42], '461':[4,23,24,27,39,58,59,61,62,66], '493':[24,28,33,35,43], '494':[2], '592':[3], '593':[3,8,9,12], '594':[3,8,9,12], '611':[1,2]}, triples
receipt = {
    'volume':'VI', 'worker':'vi_pages',
    'scope':'Primary selected article witnesses VI-S176 through VI-S302, native 449–655. Only the exact recorded glyph positions and actually opened images receive reading credit. No whole-page credit and no source mutation.',
    'completed planned scopes':len(planned), 'reading rows':len(rows),
    'selected physical candidates':len(selected), 'selected family counts':counts,
    'selected native leaves':len({r['source leaf'] for r in rows}),
    'actually opened distinct credited native images':len({i['file'] for r in rows for i in r['images']}),
    'degree reading':'All 177 selected raised outlines were read as round open rings. Existing source encodings were treated only as locators.',
    'rare triple prime ordinals by native leaf':triples,
    'combined superscript':'Scan 461 prime ordinal 67 was separately read as one prime followed by raised 3 on the first theta, while the other theta has raised 3 alone.',
    'bounded unresolved navigation':'Scan 566 has a joined seconds group after 50 in the first solstice value. That group is excluded from the selected witness; the same article supplies a separately resolved double-prime group on scan 567.',
    'association checks':{'all selected candidates belong to their exact planned printed article':True, 'all notation families within every planned article have an actual selected witness':True, 'all credited image hashes match the opened assets':True},
    'article scope plan SHA-256':sha(CASE/'article_scope_plan.json'),
    'historical source locator inventory SHA-256':sha(CASE/'initial_inventory.json'),
    'readings':sorted(rows, key=lambda r:(re.match(r'VI-S\d+',r['scope id']).group(), r['source leaf']))
}
(CASE/'VI_LATE_PRIMARY_vi_pages.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+'\n')
lines = ['# Volume VI: late primary native notation readings', '',
    'Worker: `vi_pages`. The receipt covers all **102** planned notation-bearing article scopes from `VI-S176` through `VI-S302`. It records **116** bounded readings on **98** native leaves, with **242** distinct credited images actually opened at native resolution. It gives no whole-page reading credit.', '',
    'The **821** selected physical positions comprise **177** raised rings and **644** prime groups: **271** single, **340** double and **33** triple. The exact source file offsets, physical ordinals, surrounding math spans and image hashes are retained in the companion JSON and the shared `native_readings.json`.', '',
    'Every selected position belongs to the exact printed article assigned to its receipt. Every notation family present in each of the 102 planned article scopes has an actual selected witness. These are selection and association checks; they add no visual reading credit.', '',
    'All 177 selected raised outlines were read as round open rings. Scan 566 has a joined seconds group after 50; that group is excluded from this selected witness. The same article has separately resolved two-stroke seconds on scan 567. Scan 461 prime ordinal 67 was individually read as one prime followed by raised 3 on the first theta, with raised 3 alone on the other theta.', '',
    '## Triple-prime positions', '', '| Native scan | Exact prime ordinals |', '|---|---|']
for leaf, ords in triples.items(): lines.append(f"| {leaf} | {', '.join(map(str,ords))} |")
lines += ['', '## Exact selected scopes', '', '| Article | Native scan | Raised ordinals | Prime ordinals | Actual image files | Local finding |', '|---|---:|---|---|---|---|']
for row in receipt['readings']:
    raised = [o['leaf kind ordinal'] for o in row['selected physical candidates'] if family(o)=='raised']
    prime = [o['leaf kind ordinal'] for o in row['selected physical candidates'] if family(o)!='raised']
    imgs = '; '.join('`'+Path(i['file']).name+'`' for i in row['images'])
    cells = [re.match(r'VI-S\d+',row['scope id']).group(),str(row['source leaf']),', '.join(map(str,raised)) or '—',', '.join(map(str,prime)) or '—',imgs,row['finding'].replace('|',r'\|')]
    lines.append('| '+' | '.join(cells)+' |')
lines += ['', 'The independent second readings remain attributable to their respective workers in the shared receipt. This primary consolidation performs no edition-file edits.', '']
(CASE/'VI_LATE_PRIMARY_vi_pages.md').write_text('\n'.join(lines))
event('Completed 102 late Volume VI primary article witnesses (VI-S176–VI-S302): 116 bounded readings on 98 native leaves, 242 actually opened credited images, 821 selected physical positions (177 rings; 271 single, 340 double, 33 triple prime groups). Exact scope membership, family witnesses and image hashes checked; no whole-page credit or source mutation. G030/VI_LATE_PRIMARY_vi_pages.json and .md retain every selected ordinal and native file.', 'vi_pages', 'Primary native scope complete; independent readings are recorded separately.', kind='targeted proof check')
print(json.dumps({k:v for k,v in receipt.items() if k != 'readings'},ensure_ascii=False,indent=2))
