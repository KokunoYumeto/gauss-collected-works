"""Reconcile completed actual English review after the bounded scan353 repair.

Run only after opening the new s0353_pdf0336_band01.png and the native
II353-top-left-second.png. Hash equality retains prior viewing evidence;
this script does not itself constitute visual reading.
"""
from pathlib import Path
import csv
import json
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import OUT, active_path, event
from c3_ii_english_review import RECORD, RECEIPT, MANIFEST, save, sha

HISTORY = OUT / 'reviews/II/before_353_fix/english'
COMPARISON = OUT / 'reviews/II/post_353_image_comparison.json'
CHANGED = 'reviews/II/english/s0353_pdf0336_band01.png'
NATIVE = 'knowledge/CHEATSHEET/cases/G021/II353-top-left-second.png'


def reconcile():
    current = json.loads(RECORD.read_text())
    historical = json.loads((HISTORY / 'ii_pages_review.json').read_text())
    assert current == historical, 'Receipt already changed; do not repeat reconciliation'
    old_manifest = json.loads((HISTORY / 'render_manifest.json').read_text())
    manifest = json.loads(MANIFEST.read_text())
    comparison = json.loads(COMPARISON.read_text())['english']
    assert sha(HISTORY / 'II_english.pdf') == historical['PDF SHA-256'] == comparison['old PDF SHA-256']
    assert sha(OUT / manifest['PDF']) == manifest['PDF SHA-256'] == comparison['current PDF SHA-256']
    assert sha(HISTORY / 'render_manifest.json') == historical['render manifest SHA-256']
    old = {a['image']: a for a in old_manifest['regions']}
    new = {a['image']: a for a in manifest['regions']}
    assert set(old) == set(new) and len(new) == 87
    assert comparison['added'] == [] and comparison['removed'] == []
    changed = {a['image'] for a in comparison['changed']}
    same = {a['image'] for a in comparison['identical']}
    assert changed == {CHANGED} and len(same) == 86
    for path in new:
        assert sha(OUT / path) == new[path]['SHA-256']
        assert sha(HISTORY / Path(path).name) == old[path]['SHA-256']
        assert (new[path]['SHA-256'] == old[path]['SHA-256']) == (path in same)

    inherited, reopened = [], []
    for row in current['leaves']:
        assert row['status'] == 'reviewed'
        row['PDF bands to open'] = [a for a in manifest['regions'] if a['source leaf'] == row['source leaf']]
        for asset in row['viewed PDF images']:
            path = asset['image']
            assert asset['SHA-256'] == old[path]['SHA-256']
            asset['prior SHA-256'] = asset['SHA-256']
            asset['SHA-256'] = new[path]['SHA-256']
            if path in same:
                asset['view evidence'] = 'Prior actual view retained by exact image-byte equality; no repeat view claimed.'
                inherited.append(path)
            else:
                asset['view evidence'] = 'Actually reopened after the bounded scan353 two-beta repair.'
                reopened.append(path)
        row['source file hashes at current build'] = {
            path: sha(active_path(path)) for path in row.get('source file hashes after notation', {})
        }
    assert len(inherited) == 60 and reopened == [CHANGED]
    row = next(a for a in current['leaves'] if a['source leaf'] == 353)
    native = next(a for a in row['viewed native images'] if a['image'] == NATIVE)
    assert sha(OUT / NATIVE) == native['SHA-256']
    row['historical finding before 353 fix'] = row['finding']
    row['finding'] = (
        'The 24 raised digit zeros preserve their printed bases across the definitions, collection and parity '
        'statements, decision formula and endpoint table. The pi ladder preserves one, two, three and four '
        'separate strokes, and the final left endpoint retains the printed denominator 2B with raised zero. '
        'The prior finding identified two beta-shape discrepancies before xi and eta. I actually reopened '
        'the single changed PDF band and the native top-left crop after the bounded repair: both rendered '
        'coefficients now have the looped upper head and closed lower bowl visible in those two native '
        'positions. The adjacent xi/eta bases, equality signs and displayed terms retain their placement. '
        'The two remaining bands for this leaf have exact historical image hashes; their prior actual '
        'comparison evidence is retained without claiming new views.'
    )
    with (OUT / 'CHANGES_EN.tsv').open(newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    row['correction rows after 353 review'] = [
        r for r in rows if r['volume'] == 'II' and r['scan page'] == '353'
        and r['file'] == 'translations/volume_II/english/sections/postbiquad_IV_1_5.tex'
        and '\\varbeta' in r['after']
    ]
    assert len(row['correction rows after 353 review']) == 1
    current['PDF'] = manifest['PDF']
    current['PDF SHA-256'] = manifest['PDF SHA-256']
    current['render manifest SHA-256'] = sha(MANIFEST)
    current['status'] = 'all twenty assigned comparisons recorded; scan353 repair visually confirmed and current build reconciled'
    current['build reconciliation'] = {
        'historical receipt': 'reviews/II/before_353_fix/english/ii_pages_review.json',
        'historical receipt SHA-256': sha(HISTORY / 'ii_pages_review.json'),
        'historical PDF': 'reviews/II/before_353_fix/english/II_english.pdf',
        'historical PDF SHA-256': historical['PDF SHA-256'],
        'current PDF SHA-256': current['PDF SHA-256'],
        'comparison': 'reviews/II/post_353_image_comparison.json',
        'comparison SHA-256': sha(COMPARISON),
        'manifest scope': {'identical bands': 86, 'changed bands': 1, 'added bands': 0, 'removed bands': 0},
        'assigned scope': {'retained actual views by exact byte equality': 60, 'new actual PDF views': 1},
        'reopened PDF images': [{'image': CHANGED, 'old SHA-256': old[CHANGED]['SHA-256'], 'current SHA-256': new[CHANGED]['SHA-256']}],
        'reopened native images': [dict(native)],
        'retained prior actual views': inherited,
        'method': 'Checked historical and current PDF/image hashes, then carried exact-equal image evidence forward. Only the changed band and the named native crop were reopened.',
    }
    save(current)
    text = RECEIPT.read_text()
    section = (
        '## Historical-to-current build reconciliation\n\n'
        'The prior completed review is retained in '
        '[before_353_fix/english/ii_pages_review.json](../before_353_fix/english/ii_pages_review.json). '
        f"Its PDF SHA-256 is `{historical['PDF SHA-256']}`. "
        'The exact comparison in [post_353_image_comparison.json](../post_353_image_comparison.json) '
        'has 86 identical English bands and one changed band, with no added or removed band. '
        'Within this worker’s 61-band scope, 60 prior actual-view results carry forward by verified '
        'image-byte equality. They were not reread.\n\n'
        'I actually reopened **s0353_pdf0336_band01.png** and **II353-top-left-second.png**. '
        'Both beta coefficients before xi and eta now render the looped upper head and closed lower bowl '
        'seen in those exact native positions. The previous finding and all historical hashes remain '
        'in the preserved receipt; the current machine record includes the old-to-current hash mapping '
        'and the single exact English correction row. No discrepancy remains in the reviewed scope.\n\n'
        f"- Changed band, historical SHA-256: `{old[CHANGED]['SHA-256']}`.\n"
        f"- Changed band, current SHA-256: `{new[CHANGED]['SHA-256']}`.\n"
        f"- Reopened native crop SHA-256: `{native['SHA-256']}`.\n\n"
    )
    assert text.count('## Leaf findings') == 1
    RECEIPT.write_text(text.replace('## Leaf findings', section + '## Leaf findings'))
    event('C3-II-EN-PDF-353-RECONCILED', 'ii_pages',
          'Actually reopened the changed English band s0353_pdf0336_band01.png and native '
          'II353-top-left-second.png. Both beta coefficients before xi and eta now show the looped '
          'upper head and closed lower bowl observed in the native crop. Current PDF SHA-256 '
          + current['PDF SHA-256'] + '. Historical PDF SHA-256 ' + historical['PDF SHA-256']
          + '. Explicit verified mapping in reviews/II/english/ii_pages_review.json carries 60 '
          'assigned band views forward by exact image-byte equality and records one new PDF view; '
          'the shared comparison has 86 identical bands, one changed band, no additions/removals. '
          'Historical review, PDF and images remain in reviews/II/before_353_fix/english. '
          'No whole-source-page reading credit is asserted.', kind='targeted proof check')
    return current['PDF SHA-256'], len(inherited), len(reopened)


if __name__ == '__main__':
    print(reconcile())
