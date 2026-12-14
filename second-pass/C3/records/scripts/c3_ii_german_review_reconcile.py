"""Reconcile the 62 actually reviewed bands after the two-glyph leaf353 repair.

The one changed PDF band and the named native crop were actually opened before
this script was written. Identical bands receive hash continuity, not new views.
"""
import json
from pathlib import Path
from c3_records import OUT, event
from c3_ii_german_review_receipt import ASSIGNED, sha, render

D = OUT/'reviews/II/german'
H = OUT/'reviews/II/before_353_fix/german'
COMPARISON = OUT/'reviews/II/post_353_image_comparison.json'
CHANGED = 'reviews/II/german/s0353_pdf0344_band01.png'
NATIVE = 'knowledge/CHEATSHEET/cases/G021/II353-top-left-second.png'

state = json.loads((H/'ii_notation_review.json').read_text())
old = json.loads((H/'render_manifest.json').read_text())
current = json.loads((D/'render_manifest.json').read_text())
comparison = json.loads(COMPARISON.read_text())['german']
assert sha(H/'II_german.pdf') == old['PDF SHA-256'] == comparison['old PDF SHA-256']
assert sha(OUT/current['PDF']) == current['PDF SHA-256'] == comparison['current PDF SHA-256']
assert not comparison['added'] and not comparison['removed']
assert [r['image'] for r in comparison['changed']] == [CHANGED]
assert set(map(int,state)) == set(ASSIGNED)
new_by_path = {r['image']:r for r in current['regions']}

# Only typesetting is repaired in these existing prose findings. The actual
# view scope and the historical hash evidence remain unchanged.
formatting = {
 '360^{0}/n':r'\(360^{0}/n\)',
 '1+alpha+beta+gamma=0':r'\(1+\alpha+\varbeta+\gamma=0\)',
 '(1/n)360^{0}':r'\(\frac1n360^{0}\)',
 '(P,rho^{0})':r'\((P,\rho^{0})\)',
 'beta^{mu-1}':r'\(\varbeta^{\mu-1}\)',
 '284^{0}2-prime-10':r'\(284^{0}2^{\prime}10\)',
 'b=p^{beta}':r'\(b=p^{\varbeta}\)',
 'p^{alpha+beta}':r'\(p^{\alpha+\varbeta}\)',
 'b^{beta}':r'\(b^{\varbeta}\)',
 '2B^{0}':r'\(2B^{0}\)',
}
unchanged = []
reopened = []
for leaf,row in state.items():
    assert row['PDF SHA-256 at reading'] == old['PDF SHA-256']
    for before,after in formatting.items():
        row['finding'] = row['finding'].replace(before,after)
    updated = []
    for prior in row['PDF bands actually opened']:
        now = new_by_path[prior['image']]
        assert sha(H/Path(prior['image']).name) == prior['SHA-256']
        assert sha(OUT/now['image']) == now['SHA-256']
        if prior['image'] == CHANGED:
            assert prior['SHA-256'] != now['SHA-256']
            reopened.append({'image':CHANGED,'prior SHA-256':prior['SHA-256'],
                             'current SHA-256':now['SHA-256']})
            status = 'changed band actually reopened with the native crop'
        else:
            assert prior['SHA-256'] == now['SHA-256']
            unchanged.append(now['image'])
            status = 'byte-identical to the actually opened historical band; no new view claimed'
        updated.append(dict(now, **{'current review basis':status}))
    row['current PDF SHA-256'] = current['PDF SHA-256']
    row['current PDF bands'] = updated

assert len(unchanged) == 61 and len(reopened) == 1
finding = (r'The rebuilt band now shows the two curled-head, closed-bowl glyphs '
           r'in \(\varbeta\xi\) and \(\varbeta\eta\), matching the two complete '
           r'leading signs in the actually reopened native crop. The right-hand '
           r'expressions and the following two \(\alpha\) identities remain legible. '
           r'The adjacent \(\pi\) prime sequence and raised digit zeros retain their '
           r'previously read forms; no collision is visible in the rebuilt band.')
state['353']['post-repair actual visual check'] = {
    'PDF band':reopened[0],
    'native crop actually reopened':{'image':NATIVE,'SHA-256':sha(OUT/NATIVE)},
    'finding':finding,
}
(D/'ii_notation_review.json').write_text(json.dumps(state,indent=2,ensure_ascii=False)+'\n')
render(state)
with (D/'ii_notation_receipt.md').open('a') as f:
    f.write('\n## Final PDF reconciliation after the leaf353 repair\n\n'
            'The historical review is preserved under `../before_353_fix/german/`. '
            'Exactly 61 of the 62 assigned bands are byte-identical to those already '
            'opened. The one changed band was actually reopened together with its '
            'native witness. No second view is claimed for the identical bands.\n\n'
            f'Historical PDF SHA-256: `{old["PDF SHA-256"]}`.\n\n'
            f'Current PDF SHA-256: `{current["PDF SHA-256"]}`.\n\n'
            +finding+'\n\n'
            f'Changed PDF band: `{CHANGED}`. Native crop: `{NATIVE}`. '
            'The historical/current hashes and the exact comparison receipt are '
            'recorded in `ii_notation_final_certificate.json`.\n')
certificate = {
    'reviewer':'ii_notation',
    'scope':'Twenty assigned notation leaves; bounded source comparisons only',
    'source leaves':ASSIGNED,
    'PDF':current['PDF'],
    'historical PDF SHA-256':old['PDF SHA-256'],
    'current PDF SHA-256':current['PDF SHA-256'],
    'historical actual band views':62,
    'current byte-identical bands carried by exact hash':len(unchanged),
    'changed bands actually reopened':reopened,
    'native crop actually reopened':{'image':NATIVE,'SHA-256':sha(OUT/NATIVE)},
    'current unique bands covered':62,
    'unresolved discrepancies in the assigned scope':0,
    'historical review snapshot':'reviews/II/before_353_fix/german',
    'comparison receipt':'reviews/II/post_353_image_comparison.json',
    'comparison receipt SHA-256':sha(COMPARISON),
    'current review JSON SHA-256':sha(D/'ii_notation_review.json'),
}
(D/'ii_notation_final_certificate.json').write_text(json.dumps(certificate,indent=2)+'\n')
event('C3-II-DE-NOTATION-REVIEW-AFTER353','ii_notation',
      'Actually reopened '+CHANGED+' and '+NATIVE+'. '+finding
      +' Exact historical/current hash comparison carries the other 61 assigned bands '
      +'without a new view claim. Current PDF SHA-256 '+current['PDF SHA-256']
      +'; twenty assigned leaves and 62 unique current bands are covered. '
      +'The historical review remains in before_353_fix/german. No whole-leaf source '
      +'reading credit or other worker regions are claimed.', 'targeted proof check')
print(json.dumps(certificate,indent=2))
