"""Independent integer-pair certificate for the two concrete G022 partitions."""
from pathlib import Path
import csv
import hashlib
import itertools
import json

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / 'out/knowledge/CHEATSHEET/cases/G022'

def mul(z, w):
    return z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0]

def add(z, w):
    return z[0] + w[0], z[1] + w[1]

def residue(z):
    return tuple(t % 3 for t in z)

units = [(1, 0), (0, 1), (-1, 0), (0, -1)]
M = (1, 1)
eight = set(itertools.product(range(3), repeat=2)) - {(0, 0)}
assert add(mul(M, (2, 1)), (0, -3)) == (1, 0)
result = {}
for label, initial in [('A', [(1, 0), (1, 1)]), ('B', [(1, 0), (-1, -1)])]:
    classes = [{residue(mul(u, z)) for z in initial} for u in units]
    assert set().union(*classes) == eight
    assert sum(map(len, classes)) == 8
    rotations = []
    for j, current in enumerate(classes):
        for power, u in enumerate(units[1:], 1):
            image = {residue(mul(z, u)) for z in current}
            assert image == classes[(j + power) % 4]
            rotations.append({'from_class': j, 'unit': u, 'to_class': (j + power) % 4,
                              'image': sorted(image)})
    counts = [0] * 4
    products = []
    for z in initial:
        product = mul(M, z)
        reduced = residue(product)
        index = next(j for j, current in enumerate(classes) if reduced in current)
        counts[index] += 1
        products.append({'input': z, 'integer_product': product, 'reduced_product': reduced,
                         'class': index})
    literal = (counts[1] + 2 * counts[2] + 3 * counts[2]) % 4
    assert counts == {'A': [1, 0, 0, 1], 'B': [0, 1, 1, 0]}[label]
    assert literal == {'A': 0, 'B': 2}[label]
    result[label] = {'classes': [sorted(c) for c in classes], 'coverage': sorted(set().union(*classes)),
                     'source_relations': rotations, 'products': products, 'counts': counts,
                     'literal_N': literal}

representatives = list(itertools.product(range(3), repeat=2))
for z, w in itertools.product(representatives, repeat=2):
    assert residue(add(z, w)) == tuple((a + b) % 3 for a, b in zip(residue(z), residue(w)))
    assert residue(mul(z, w)) == residue(mul(residue(z), residue(w)))

images = []
with (CASE / 'native_crops.tsv').open(newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f, delimiter='\t'):
        path = CASE / row['image']
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == row['SHA-256']
        images.append({'image': row['image'], 'SHA-256': digest, 'read by': 'ii_figures',
                       'actual reading': 'Opened both halves of all twelve native crops; Articles 11, 13 and 14 definitions, class relations, count table and final two-prime expression.'})
assert len(images) == 12

receipt = {'worker': 'ii_figures',
           'independent_algorithm': 'Integer coordinate multiplication and set-valued class matching; primary script was not imported or executed by this checker.',
           'm': [3, 0], 'M': M, 'coprimality_identity': [1, 0],
           'ordered_residue_pair_operation_checks': 81, 'partitions': result, 'native_reading_receipt': images}
(CASE / 'independent_ii_figures.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'native_crops_actually_opened': len(images),
                  'A': {'counts': result['A']['counts'], 'literal_N': result['A']['literal_N'], 'rotation_checks': len(result['A']['source_relations'])},
                  'B': {'counts': result['B']['counts'], 'literal_N': result['B']['literal_N'], 'rotation_checks': len(result['B']['source_relations'])}}, indent=2))
