#!/usr/bin/env python3
"""Reconcile only iii_notation's actual III image scopes after the beta333 fix."""
import copy
import hashlib
import json
from pathlib import Path

from c3_records import OUT, event, read_tsv


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


BASE = OUT / 'reviews/III'
HISTORICAL = BASE / 'before_333_fix'
COMPARISON = BASE / 'post_333_render_comparison.json'
comparison = json.loads(COMPARISON.read_text())
comparisons = {}
for manifest in comparison['manifests']:
    for row in manifest['comparisons']:
        if row['image'] in comparisons:
            assert comparisons[row['image']] == row
        comparisons[row['image']] = row

REOPENED = {
    'reviews/III/german/s0333_pdf0365_band01.png':
        'Actually reopened after the final rebuild. The three Article40 coefficient '
        'rows each display five looped beta bases. The delta and beta labels retain '
        'one, two and three primes, and the powers retain their printed exponents. '
        'The later four looped beta powers m, 3m, 5m and 7m and the raised zero '
        'in the numerator 180 agree with the reopened native scope.',
    'reviews/III/german/s0333_pdf0365_band02.png':
        'Actually reopened after the final rebuild. The continuing X double-prime '
        'forms and the four q/g series retain their one- and two-prime labels. '
        'This band contains the continuation below the corrected coefficient display.',
}
REOPENED_NATIVE = [
    'reviews/III/original/detail_iii_figures_s0333_prime_context_left.png',
    'reviews/III/original/detail_iii_figures_s0333_prime_context_right.png',
    'knowledge/CHEATSHEET/cases/G025/III333-middle-left-iii-pages.png',
]
FINAL_FINDING = (
    r'The two changed final PDF365 bands were actually reopened. Article40 now '
    r'displays 15 looped beta bases, five in each coefficient row, matching the '
    r'two reopened native halves. The one-, two- and three-prime marks on '
    r'\(\delta\) and \(\varbeta\), the powers \(\mu-j,\mu+j,2\mu-j,2\mu+j\) '
    r'for the three printed rows, and their operators agree. The later four '
    r'looped beta powers \(m,3m,5m,7m\) and the raised zero in '
    r'\(180^{0}/\mu\) agree with the reopened native middle crop. The '
    r'continuing four q/g series retain their one- and two-prime labels. '
    r'The other two previously opened source333 bands are byte-identical to '
    r'their historical images; together these preserve the previously reviewed '
    r'five-zero scope. The historical 15-beta discrepancy is resolved in this '
    r'final PDF; its original finding remains in the retained historical receipt.'
)

certificate = {
    'worker': 'iii_notation',
    'scope': 'Only the 71 German and 25 original unique image identities actually '
             'opened by this worker in the earlier bounded review. Two changed '
             'German images were actually reopened; unchanged images are '
             'carried by exact SHA-256 identity, without a new visual-reading claim.',
    'comparison file': str(COMPARISON.relative_to(OUT)),
    'comparison SHA-256': sha(COMPARISON),
    'newly reopened native images': [
        {'file': name, 'SHA-256': sha(OUT / name)} for name in REOPENED_NATIVE
    ],
    'editions': [],
}

for edition, expected_leaves, expected_images in [('german', 35, 71), ('original', 12, 25)]:
    filename = edition + '_iii_notation_review.json'
    old_path = HISTORICAL / 'reviews' / edition / filename
    old = json.loads(old_path.read_text())
    assert len(old['leaves']) == expected_leaves
    manifest_path = BASE / edition / 'render_manifest.json'
    manifest = json.loads(manifest_path.read_text())
    assert manifest['PDF SHA-256'] == comparison['editions'][edition]['new PDF SHA-256']
    assert sha(OUT / manifest['PDF']) == manifest['PDF SHA-256']
    assert old['PDF SHA-256'] == comparison['editions'][edition]['old PDF SHA-256']
    old_pdf = HISTORICAL / 'builds' / edition / ('III_' + edition + '.pdf')
    assert sha(old_pdf) == old['PDF SHA-256']
    regions = list(manifest['regions'])
    manifests = [{'file': str(manifest_path.relative_to(OUT)), 'SHA-256': sha(manifest_path)}]
    supplement = BASE / edition / 'notation_supplemental_manifest.json'
    if supplement.exists():
        extra = json.loads(supplement.read_text())
        assert extra['PDF SHA-256'] == manifest['PDF SHA-256']
        regions += extra['regions']
        manifests.append({'file': str(supplement.relative_to(OUT)), 'SHA-256': sha(supplement)})
    by_name = {row['image']: row for row in regions}
    current = copy.deepcopy(old)
    current['PDF SHA-256'] = manifest['PDF SHA-256']
    unique = {}
    history_finding = None
    for leaf in current['leaves']:
        updated = []
        for previous in leaf['actually opened PDF bands']:
            name = previous['image']
            new = by_name[name]
            check = comparisons[name]
            old_image = HISTORICAL / 'reviews' / edition / Path(name).name
            assert sha(old_image) == previous['SHA-256'] == check['old SHA-256']
            assert sha(OUT / name) == new['SHA-256'] == check['new SHA-256']
            for key in ('PDF page', 'clip points', 'width', 'height'):
                assert previous[key] == new[key], (name, key)
            same = previous['SHA-256'] == new['SHA-256']
            assert same == check['identical']
            assert same or name in REOPENED, name
            if name in unique:
                assert unique[name]['old SHA-256'] == previous['SHA-256']
                unique[name]['receipt source-leaf associations'].append(leaf['source leaf'])
            else:
                unique[name] = {
                    'image': name,
                    'historical image': str(old_image.relative_to(OUT)),
                    'receipt source-leaf associations': [leaf['source leaf']],
                    'PDF page': new['PDF page'],
                    'clip points': new['clip points'],
                    'old SHA-256': previous['SHA-256'],
                    'new SHA-256': new['SHA-256'],
                    'identical': same,
                    'review basis': ('Historical actual visual review, carried by exact '
                                     'image-byte identity; no new opening claimed.'
                                     if same else REOPENED[name]),
                }
            updated.append(copy.deepcopy(new))
        leaf['actually opened PDF bands'] = updated
        if edition == 'german' and leaf['source leaf'] == 333:
            history_finding = leaf['finding']
            leaf['finding'] = FINAL_FINDING
            for witness in leaf['native witnesses']:
                if witness['file'] in REOPENED_NATIVE:
                    assert sha(OUT / witness['file']) == witness['SHA-256']
                    witness['scope'] = (
                        'Previously actually opened; actually reopened for the final '
                        'German333 comparison after the bounded beta repair. '
                        'Five looped beta bases per Article40 row in the two display '
                        'halves; four later looped beta powers and the numerator zero '
                        'in the middle crop.'
                    )
    assert len(unique) == expected_images
    changed = [row for row in unique.values() if not row['identical']]
    assert len(changed) == (2 if edition == 'german' else 0)
    current['current review reconciliation'] = {
        'historical receipt': str(old_path.relative_to(OUT)),
        'historical receipt SHA-256': sha(old_path),
        'historical PDF SHA-256': old['PDF SHA-256'],
        'final PDF SHA-256': current['PDF SHA-256'],
        'certificate': 'reviews/III/iii_notation_final_review_certificate.json',
        'byte-identical unique images': expected_images - len(changed),
        'changed images actually reopened': [row['image'] for row in changed],
        'scope': certificate['scope'],
    }
    dest = BASE / edition / filename
    dest.write_text(json.dumps(current, indent=2, ensure_ascii=False) + '\n')
    title = '# Volume III ' + edition + ' — notation worker bounded PDF review'
    md = [title, '', 'PDF: `' + current['PDF'] + '`; SHA-256 `' + current['PDF SHA-256'] + '`.', '',
          current['scope'], '',
          str(expected_leaves) + ' source-leaf scopes, ' + str(expected_images) +
          ' distinct image identities in the actual review. The JSON names each image, '
          'current hash and clip coordinates.', '',
          'The historical receipt is retained at `' + str(old_path.relative_to(OUT)) +
          '`. Exact old-to-final hashes are recorded in '
          '`reviews/III/iii_notation_final_review_certificate.json`. '
          + str(expected_images - len(changed)) + ' images are byte-identical; '
          + str(len(changed)) + ' changed images were actually reopened. '
          'Image-byte identity carries the earlier bounded reading without a claim '
          'that unchanged bands were opened again.', '',
          '| Source leaf | Bands in actual review | Finding |',
          '|---|---:|---|']
    for leaf in current['leaves']:
        md.append('| ' + str(leaf['source leaf']) + ' | ' +
                  str(len(leaf['actually opened PDF bands'])) + ' | ' +
                  leaf['finding'].replace('|', r'\|') + ' |')
    md_path = BASE / edition / (edition + '_iii_notation_receipt.md')
    md_path.write_text('\n'.join(md) + '\n')
    entry = {
        'edition': edition,
        'historical receipt': str(old_path.relative_to(OUT)),
        'historical receipt SHA-256': sha(old_path),
        'current receipt': str(dest.relative_to(OUT)),
        'current receipt SHA-256': sha(dest),
        'current Markdown receipt': str(md_path.relative_to(OUT)),
        'current Markdown receipt SHA-256': sha(md_path),
        'old PDF': str(old_pdf.relative_to(OUT)),
        'old PDF SHA-256': old['PDF SHA-256'],
        'new PDF': current['PDF'],
        'new PDF SHA-256': current['PDF SHA-256'],
        'current manifests': manifests,
        'source-leaf scopes': expected_leaves,
        'unique image identities': len(unique),
        'unchanged unique images': len(unique) - len(changed),
        'changed images actually reopened': len(changed),
        'images': list(unique.values()),
    }
    if history_finding is not None:
        entry['historical source333 finding'] = history_finding
        entry['final source333 finding'] = FINAL_FINDING
    certificate['editions'].append(entry)

dest = BASE / 'iii_notation_final_review_certificate.json'
dest.write_text(json.dumps(certificate, indent=2, ensure_ascii=False) + '\n')
statement = 'C3-III-NOTATION-PDF-FINAL-RECONCILIATION'
if not any(row['statement id'] == statement for row in read_tsv('CHECK_EVENTS.tsv')):
    event(statement, 'iii_notation',
          'Final bounded PDF reconciliation: 35 German leaves / 71 unique images, '
          '69 byte-identical and two changed III333 bands actually reopened; '
          '12 original leaves / 25 unique images all byte-identical. The reopened '
          'German display has 15 looped beta bases, retains the exact 1/2/3-prime '
          'labels and exponents, and agrees with the actually reopened native '
          'display halves; the later four looped beta powers and numerator zero '
          'also agree. Current receipts carry the final PDF hashes and exact '
          'old-to-new identities; historical receipts are retained under '
          'before_333_fix. Certificate: reviews/III/' + dest.name +
          ', SHA-256 ' + sha(dest) + '. No edition source or prime proof changed.',
          'targeted proof check')
print(json.dumps({row['edition']: {
    'leaves': row['source-leaf scopes'], 'images': row['unique image identities'],
    'identical': row['unchanged unique images'],
    'actually reopened': row['changed images actually reopened'],
    'PDF SHA-256': row['new PDF SHA-256'],
} for row in certificate['editions']}, indent=2))
