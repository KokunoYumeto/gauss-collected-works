#!/usr/bin/env python3
"""Root's independent comparison of the seven recorded IV math-node pairs."""
import hashlib
import json
import re
from c3_records import ROOT, OUT, active_path, event

case = OUT / 'knowledge/CHEATSHEET/cases/G028'
receipt = json.loads((case / 'prime_morphism_receipt.json').read_text())
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
log = (case / 'prime_morphism.log').read_text()
blocks = re.split(r'^C3NODES ([\w-]+) (OLD|NEW)\n', log, flags=re.M)
nodes = {}
for i in range(1, len(blocks), 3):
    key, side, body = blocks[i:i+3]
    lines = body.splitlines()
    starts = [j for j, line in enumerate(lines) if line.endswith('\\mathon')]
    ends = [j for j, line in enumerate(lines) if line.endswith('\\mathoff')]
    assert len(starts) == len(ends) == 1, (key, side)
    nodes[key, side] = lines[starts[0]+1:ends[0]]
dimensions = {(key, side): value for key, side, value in
              re.findall(r'^C3BOX ([\w-]+) (OLD|NEW) (.*)$', log, re.M)}
pairs = []
for item in receipt['pairs']:
    key = item['id']
    assert nodes[key, 'OLD'] == nodes[key, 'NEW']
    assert dimensions[key, 'OLD'] == dimensions[key, 'NEW'] == item['dimensions']
    assert len(nodes[key, 'OLD']) == item['node lines']
    if key.startswith('phantom'):
        assert len(nodes[key, 'OLD']) == 1 and '\\hbox(' in nodes[key, 'OLD'][0]
    pairs.append({'id': key, 'old': item['old'], 'new': item['new'],
                  'identical actual inner node lines': nodes[key, 'OLD'],
                  'identical dimensions': dimensions[key, 'OLD']})
assert len(pairs) == 7
bindings = {}
for edition, row in receipt['live current preambles'].items():
    name = 'prime_morphism.log' if edition == 'original' else 'prime_bindings_' + edition + '.log'
    actual = re.findall(r'^C3BIND (.*)$', (case / name).read_text(), re.M)
    assert actual == row['bindings']
    for name, value in row['artifacts'].items():
        assert digest(case / name) == value
    bindings[edition] = actual
assert bindings['original'] == bindings['english'] == bindings['german']
kernel = __import__('pathlib').Path(receipt['kernel']['path'])
assert digest(kernel) == receipt['kernel']['SHA-256']
data = {'worker': 'root', 'volume': 'IV', 'pairs': pairs,
        'common live bindings from the three actual logs': bindings,
        'proof receipt SHA-256': digest(case / 'prime_morphism_receipt.json'),
        'proof log SHA-256': digest(case / 'prime_morphism.log'),
        'kernel SHA-256': digest(kernel),
        'argument mapping': 'The actual active apostrophe opens one superscript group. prim@s emits one prime atom per apostrophe; pr@@@t appends the immediately following explicit superscript argument to that group. The seven exact old/new inputs above produce identical internal node lines and dimensions.',
        'phantom mapping': 'The actual finph@nt definition outputs a null box with the measured width, height and depth. The three recorded wrapper pairs each contain exactly one empty inner hbox of identical dimensions. Their argument glyphs receive no native printed-glyph reading credit.',
        'scope': 'Independent parsing of existing actual logs and direct kernel reading. This check creates no native-glyph or whole-page reading credit and does not rerun an edition build.'}
(case / 'root_node_morphism_check.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
event('C3-IV-NODE-MORPHISM-ROOT', 'root', 'Independently parsed all seven actual IV old/new box pairs: four combined-power contexts and three phantom wrappers. Every internal math-node line and width/height/depth agrees. Reparsed live meanings, apostrophe codes and math-font bindings agree across the three actual logs. Exact pairs, log hashes and the directly read kernel association are in G028/root_node_morphism_check.json. No native-glyph reading credit.', 'independent re-proof')
print('Independent IV node proof: seven exact pairs and three actual live-binding traces agree.')
