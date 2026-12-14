#!/usr/bin/env python3
"""Describe the already recorded actual IV original-ring image views."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
source = OUT / 'reviews/IV/original/iv_notation_actual_review.json'
r = json.loads(source.read_text())
expected = list(range(298, 306)) + [342,343,344,345,451,452] + list(range(454,475))
assert r['source leaves'] == expected and len(r['readings']) == 35
lines = [
    '# Volume IV original: actual ring-region review by iv_notation',
    '',
    'This receipt covers the thirty-five retained source leaves listed below. '
    'The 104 PDF images and 66 native image files were actually opened and compared. '
    'The scope consists of selected ring-bearing table rows, their adjacent prime groups, '
    'and the explicitly described local follow-ups; it confers no whole-page reading credit.',
    '',
    f"Original PDF SHA-256: `{r['PDF SHA-256']}`.",
    f"Exact actual-view JSON SHA-256: `{hashlib.sha256(source.read_bytes()).hexdigest()}`.",
    '',
    'The linked [actual-view JSON](iv_notation_actual_review.json) supplies every PDF '
    'page, clip rectangle, image dimension and image SHA-256, every native file hash, '
    'and the precise findings below. The native contact sheets preserve all component '
    'pixels at 1:1 scale; their positions and reconstruction checks are in '
    '`knowledge/CHEATSHEET/cases/G028/original_review_native_contacts.json`.',
    '',
    'Root separately owns the transferred thirteen source leaves '
    '475–485, 487 and 494, in addition to the earlier forty-six original contexts. '
    'Those fifty-nine leaves receive no reading credit from this receipt. '
    'The explicit transfer is recorded in `analysis/IV_pdf_review_plan.json`.',
    '',
    'The actual views recorded here predate the bounded A0006 correction on source485. '
    'That leaf belongs to root. These historical PDF/image identities are retained for '
    'the subsequent build comparison; this receipt alone does not release the rebuilt PDF.',
    '',
    '## Local follow-ups',
    '',
    'The apparent Strohhausen numerical omission on465 was resolved by opening the '
    'tight PDF crop `s0465_strohhausen_tight.png`: the entries25,50,38.2 are present. '
    'Its exact page, rectangle and PDF hash are in `strohhausen_tight_manifest.json`. '
    'No source change followed that observation.',
    '',
    'The first Aurich seconds mark on474 was inspected at sixfold nearest-neighbour '
    'enlargement of native rectangle[240,25,400,115] from '
    '`IV474-left-ordinal1-iv-figures.png`. The two detached strokes after19 agree with '
    'the PDF double prime. That actual tight image is included in the JSON file list.',
    '',
    '## Actual source-leaf comparisons',
]
for x in r['readings']:
    lines += ['', f"### Source leaf {x['source leaf']}", '', x['finding'], '',
              '**PDF images actually opened:** ' + ', '.join('`'+Path(p['image']).name+'`' for p in x['actual PDF images']) + '.', '',
              '**Native images actually opened:** ' + ', '.join('`'+Path(p['image']).name+'`' for p in x['actual native images']) + '.']
(source.parent / 'iv_notation_receipt.md').write_text('\n'.join(lines)+'\n')
print('35 leaves;104 PDF images;66 native files; historical exact-view receipt written')
