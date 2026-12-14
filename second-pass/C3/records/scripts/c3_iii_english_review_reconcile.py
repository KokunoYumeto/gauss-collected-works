"""Reconcile actual English views across the bounded III333 rebuild.

This consumes historical view receipts and exact rendered-image comparisons.
It does not replace visual reading. The four final III333 bands and nine
native witnesses listed below were actually opened by iii_pages before this
script was written and executed.
"""
from pathlib import Path
import hashlib
import json
from c3_records import OUT, event
from c3_iii_english_review_record import record


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


base = OUT / 'reviews/III'
dest = base / 'english'
historical = base / 'before_333_fix/reviews/english/iii_pages_review.json'
current = dest / 'iii_pages_review.json'
comparison_path = base / 'post_333_render_comparison.json'
comparison = json.loads(comparison_path.read_text())
manifest_path = dest / 'render_manifest.json'
manifest = json.loads(manifest_path.read_text())
supplement_path = dest / 'iii_pages_render_supplements.json'
supplement = json.loads(supplement_path.read_text())
old = json.loads(historical.read_text())
receipt = json.loads(current.read_text())
assert receipt == old, 'Current receipt must still be the preserved pre333 receipt.'
assert old['reviewed leaf count'] == 30
assert old['viewed PDF band count'] == 52
ed = comparison['editions']['english']
assert old['PDF SHA-256'] == ed['old PDF SHA-256']
assert manifest['PDF SHA-256'] == ed['new PDF SHA-256']
assert supplement['PDF SHA-256'] == manifest['PDF SHA-256']
assert sha(OUT / manifest['PDF']) == manifest['PDF SHA-256']
old_pdf = base / 'before_333_fix/builds/english/III_english.pdf'
assert sha(old_pdf) == old['PDF SHA-256']

comparison_rows = {}
for m in comparison['manifests']:
    if m['edition'] == 'english':
        for r in m['comparisons']:
            assert r['image'] not in comparison_rows
            comparison_rows[r['image']] = r
regions = {r['image']: r for r in manifest['regions'] + supplement['regions']}
carried = []
for leaf in receipt['leaves']:
    for r in leaf['viewed PDF images']:
        c = comparison_rows[r['image']]
        now = regions[r['image']]
        assert c['identical']
        assert r['SHA-256'] == c['old SHA-256'] == c['new SHA-256'] == now['SHA-256']
        assert sha(OUT / r['image']) == r['SHA-256']
        assert now['source leaf'] == leaf['source leaf']
        assert now['PDF page'] == r['PDF page']
        assert now['clip points'] == r['clip points']
        carried.append(dict(c, **{'prior actual review leaf': leaf['source leaf']}))
    for r in leaf['viewed native images']:
        assert sha(OUT / r['image']) == r['SHA-256']
assert len(carried) == 52

certificate = {
    'worker': 'iii_pages',
    'volume': 'III',
    'edition': 'english',
    'historical receipt': historical.relative_to(OUT).as_posix(),
    'historical receipt SHA-256': sha(historical),
    'old PDF SHA-256': old['PDF SHA-256'],
    'new PDF SHA-256': manifest['PDF SHA-256'],
    'shared comparison': comparison_path.relative_to(OUT).as_posix(),
    'shared comparison SHA-256': sha(comparison_path),
    'prior actual leaf count': 30,
    'prior actual PDF images carried by exact byte equality': carried,
    'scope': 'Every carried entry is an already recorded actual view. All 52 images, including both emitted-note supplements, have identical historical and current PNG bytes and unchanged clip/page coordinates. No new reading is inferred from rendering.',
}
certificate_path = dest / 'iii_pages_post333_reconciliation.json'
assert not certificate_path.exists()
certificate_path.write_text(json.dumps(certificate, ensure_ascii=False, indent=2) + '\n')
receipt['PDF SHA-256'] = manifest['PDF SHA-256']
receipt['render manifest SHA-256'] = sha(manifest_path)
receipt['supplement render manifest SHA-256'] = sha(supplement_path)
receipt['post333 reconciliation'] = {
    'certificate': certificate_path.relative_to(OUT).as_posix(),
    'certificate SHA-256': sha(certificate_path),
    'old PDF SHA-256': old['PDF SHA-256'],
    'new PDF SHA-256': manifest['PDF SHA-256'],
    'previous actual images retained': 52,
}
current.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')

record(333,
    ['s0333_pdf0350_band01.png', 's0333_pdf0351_band01.png',
     's0333_pdf0351_band02.png', 's0333_pdf0352_band01.png'],
    ['knowledge/CHEATSHEET/cases/G025/III333-top-left-iii-pages.png',
     'knowledge/CHEATSHEET/cases/G025/III333-top-right-iii-pages.png',
     'knowledge/CHEATSHEET/cases/G025/III333-middle-left-iii-pages.png',
     'knowledge/CHEATSHEET/cases/G025/III333-middle-right-iii-pages.png',
     'knowledge/CHEATSHEET/cases/G025/III333-middle-grey-iii-pages.png',
     'knowledge/CHEATSHEET/cases/G025/III333-bottom-left-iii-pages.png',
     'knowledge/CHEATSHEET/cases/G025/III333-bottom-right-iii-pages.png',
     'reviews/III/original/detail_iii_figures_s0333_prime_context_left.png',
     'reviews/III/original/detail_iii_figures_s0333_prime_context_right.png'],
    r'The three raised zeros after \(180,360,540\) in the upper display, both later \(180^{0}/\mu\) numerators, the fifteen looped betas in the three-row display of Article 40, and the four looped betas in the later \(\delta^m\) polynomial. The two changed English bands were actually opened at the final PDF hash.',
    r'The PDF displays five upright zero atoms at the five native positions; the small middle numerator also agrees with the opened grey witness. All nineteen beta positions display the looped form: five in each Article 40 row and four in the subsequent polynomial. The first pairs in the three rows retain respectively one, two and three separated prime strokes; every selected exponent, paired sign and term order agrees with the opened native halves. The additional changed continuation band was opened to check the rendered line layout. No source mutation was made during this review.')

receipt = json.loads(current.read_text())
root_path = dest / 'english_root_review.json'
root = json.loads(root_path.read_text())
assert root['PDF SHA-256'] == manifest['PDF SHA-256']
assert sorted(root['source leaves']) == [383, 388, 432, 494]
assert receipt['reviewed leaf count'] == 31
assert receipt['viewed PDF band count'] == 56
assert receipt['viewed native image count'] == 88
receipt['status'] = 'complete for the 31 assigned bounded leaf scopes'
receipt['complementary English review'] = {
    'worker': 'root', 'source leaves': [383, 388, 432, 494],
    'receipt': root_path.relative_to(OUT).as_posix(),
    'receipt SHA-256': sha(root_path),
    'PDF SHA-256': root['PDF SHA-256'],
    'scope': 'The four complementary leaf comparisons are root actual views and are not credited to iii_pages.',
}
current.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
md = dest / 'iii_pages_review.md'
with md.open('a') as f:
    f.write('\n## Final build reconciliation and scope completion\n\n')
    f.write('All 31 assigned bounded leaf comparisons are complete: 56 actual PDF-image openings and 88 native-image openings, with exact identities above. The 52 prior PDF images were carried only after exact historical/current PNG byte equality, unchanged page/clip coordinates, and current-file hash verification. The four final scan 333 bands were actually opened at the rebuilt PDF hash.\n\n')
    f.write(f"Historical PDF SHA-256: `{old['PDF SHA-256']}`. Current PDF SHA-256: `{manifest['PDF SHA-256']}`. The explicit per-image correspondence is in `reviews/III/english/iii_pages_post333_reconciliation.json`; historical receipts and images remain in `reviews/III/before_333_fix/`.\n\n")
    f.write('Root separately completed the complementary scans 383, 388, 432 and 494 in `reviews/III/english/english_root_review.json` and `english_root_receipt.md`. Together these receipts cover the 35 selected nonfigure leaves. The six figure comparisons have their separate worker receipt. No whole-leaf reading credit is claimed.\n')
event('C3-III-EN-POST333-RECONCILIATION', 'iii_pages',
      'Verified all 52 prior actual English PDF-image hashes, including two emitted-note supplements, against the historical receipt, current files and the shared old-to-new rendered comparison. All are byte-identical with unchanged page/clip coordinates. Actually opened four final scan 333 PDF bands and nine native witnesses, confirming five raised zero atoms and nineteen looped betas, including the fifteen-glyph supplement. The current receipt covers 31 bounded leaves and explicitly refers to root\'s four complementary English leaf reviews. Exact per-image proof is reviews/III/english/iii_pages_post333_reconciliation.json. No whole-leaf reading credit and no source mutation.',
      kind='targeted proof check')
print(json.dumps({'status': receipt['status'],
                  'PDF SHA-256': receipt['PDF SHA-256'],
                  'actual PDF image count': receipt['viewed PDF band count'],
                  'native image opening count': receipt['viewed native image count']}, indent=2))
