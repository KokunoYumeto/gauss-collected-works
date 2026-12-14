"""Record the German bands and native crops actually opened by i_flags_early.

This script records supplied visual observations. Its hash checks supply the
exact carry-forward relation across the final rebuild; they do not read images.
"""
from pathlib import Path
import csv
import datetime
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import event

OUT = Path(__file__).resolve().parents[1]
DEST = OUT / 'reviews/I/german'
OLD = OUT / 'reviews/I/before_457_fix/german'
CASE = 'knowledge/CHEATSHEET/cases/'
FINDINGS = {}


def note(leaf, finding, group, files, extra=()):
    assert leaf not in FINDINGS
    native = [CASE + group + '/' + p for p in files.split()]
    native += list(extra)
    FINDINGS[leaf] = {'finding': finding, 'native paths': native}


note(87, r'The full root list \(2,5,4,12,6,9,23,11,27,34,22\) is present before the repaired source-leaf boundary. The German continuation through “usw. ergibt;” contains neither an omitted item nor a repeated item. The adjacent line and next-leaf continuation were compared with the four native boundary crops.', 'C3_I_early', 's0087_b0.png s0087_b1.png s0088_b0.png s0088_b1.png')
note(88, r'The continuation after “usw.” is intact, and the later nonresidue list \(3,7,11,19,23,31,43,47,59,67,71,79,83\) retains every item in order. The invisible source marker is accounted for by the recorded source edit; the visible German boundary text has no loss or duplication.', 'C3_I_early', 's0087_b0.png s0087_b1.png s0088_b0.png s0088_b1.png')
note(127, r'The four recorded radicals in the heading and following three counterparts render with a root sign and parenthesized \(bb-ac\), without a horizontal bar. Their \(\bmod M\) clauses are retained. The adjoining single primes on the variables remain legible.', 'C3_I_early', 's0127_b0.png s0127_b1.png s0127_b2.png s0127_b3.png')
note(131, r'The successive forms \(F,F^{\prime},F^{\prime\prime}\), the primed variables, and the two-prime substitutions retain the observed prime counts. The two strokes of each selected double prime are separate and do not touch the base letter. The blank portion caused by the section break supplies no additional reading claim.', 'C3-I-NOTATION', 'I131-double.png')
note(132, r'The form sequence through \(F^{\prime\prime\prime}\) displays three separate strokes in the selected triple-prime form. The one-prime coefficients and the successive variable substitutions retain their positions and counts.', 'C3-I-NOTATION', 'I132-triple.png')
note(139, r'The translated reference “oben Punkt” carries the raised elongated zero in \(3^{0}\), corresponding to the native “supra” reference. The primed variables in the two substitution columns remain complete and legible.', 'C3-I-NOTATION', 'I139-supra.png')
note(151, r'The selected recurrence has four prime strokes on \(a^{\prime\prime\prime\prime}\) and three on both occurrences of \(b^{\prime\prime\prime}\) and the denominator \(a^{\prime\prime\prime}\). The adjoining sequence of forms retains its one-, two-, three-, and four-prime counts without a missing stroke.', 'C3-I-NOTATION', 'I151-four.png')
note(152, r'The four recorded barless radical counterparts containing \(\frac{4}{3}D\) render without a horizontal bar. All four repaired curly beta forms render in the substitution, the two middle identities, and the determinant expression. The comma in \(\alpha=1,\delta=1\) is visible and agrees with the settled grey-witness reading. The printed inequality passage containing \(aa^{\prime}\) is retained as recorded.', 'C3_I_early', 's0152_b0.png s0152_b1.png s0152_b2.png s0152_b3.png s0152_b4.png s0152_b5.png s0152_b6.png s0152_b7.png s0152_b8.png s0152_b9.png grey_s0152_alpha_delta.png')
note(156, r'The two repaired curly beta forms render in the substitution for \(x\) and the squared expression \((a\alpha+b\varbeta)^2\). The associated primes and coefficient placement remain legible in the German counterparts.', 'C3_I_early', 's0156_b0.png s0156_b1.png')
note(160, r'The displayed sequence \(h^{\prime}=1,h^{\prime\prime}=3,h^{\prime\prime\prime}=2,h^{\prime\prime\prime\prime}=-3,h^{\prime\prime\prime\prime\prime}=-1,h^{\prime\prime\prime\prime\prime\prime}=0\) preserves all six prime counts. The five- and six-stroke groups remain individually legible, with no collision with the equality sign.', 'C3-I-NOTATION', 'I160-five-six.png I160-six.png')
note(179, r'The selected table has seven primes on the top-left \(f(-10,7,3)\), followed by the six-, five-, four-, three-, two-, one-, and zero-prime entries in the native order. The principal and grey crops resolve the top seven-stroke group. The German table retains those counts and the corresponding entries without joined or missing strokes.', 'C3-I-NOTATION', 'I179-seven-left.png I179-grey-navigation.png')
note(185, r'The selected enumerators \(1^{\circ},2^{\circ},3^{\circ}\) render as compact raised rings. The left-prime and right-prime sequence around \(\alpha\) retains its side and one- or two-stroke count in the corresponding expressions.', 'C3-I-NOTATION', 'I185-enumerator.png I185-left-primes.png I185-cases-two-three.png')
note(273, r'The selected \(1^{\circ}\) and \(2^{\circ}\) enumerators and the later reference to \(1^{\circ}\) retain compact raised rings. The adjoining single-prime variables remain legible across the displayed expressions.', 'C3-I-NOTATION', 'I273-enumerator.png I273-case-two.png')
note(362, r'The twelve corrected curly beta forms in the three-square identity, six beta-square terms, and three cross products are visible. Their zero-, one-, and two-prime positions agree with the native expressions; the prime strokes remain separate from the beta glyphs.', 'C3-I-NOTATION', 'I362-one-two.png I362-gathered-beta.png')
note(363, r'The three corrected curly beta forms in the opening coefficient list retain their zero-, one-, and two-prime positions. The continuation and the subsequent selected prime expressions render clearly, without a collision at the displayed formulas.', 'C3-I-NOTATION', 'I363-beta-continuation.png I363-beta-list.png')
note(375, r'The selected Roman \(C^{\prime\prime\prime}\) retains three separate prime strokes. The adjoining Roman and fraktur forms with one and two primes retain their respective base letters and prime counts.', 'C3-I-NOTATION', 'I375-triple.png')
note(383, r'The selected \(V\) expressions retain the four-, five-, and six-prime groups, as well as the surrounding zero-, one-, two-, and three-prime forms. Each group is complete in the German displays and table; no stroke is lost at the adjacent letters or punctuation.', 'C3-I-NOTATION', 'I383-four-five-six.png')
note(390, r'The five recorded curly beta forms render in \(i=\alpha f+\varbeta\), the coefficient list, \(\varbeta<f\), \(r^{\varbeta}\), and \(\varbeta=0\). The selected power list preserves \(1,r,rr,\ldots,r^{f-1}\) in order. This visual finding covers the changed beta forms and list entries; it makes no additional punctuation decision beyond the existing record.', 'C3_I_late', 's0390_list_left.png s0390_list_right.png s0390_top_left.png s0390_top_right.png')
note(421, r'The displayed \(r^{0}\) has the raised elongated zero in the entry beginning \(1(=r^{0})\). The coefficient sequence with \(A^{\prime},A^{\prime\prime},A^{\prime\prime\prime}\) retains its one-, two-, and three-stroke groups.', 'C3-I-NOTATION', 'I421-zero.png I421-type-powerzero.png')
note(424, r'The six recorded curly beta forms render in the first factor list, the subdivision count, the denominator \(\alpha\varbeta\), the individual-degree clause, the second factor list, and the final degree list. The corresponding German degree wording retains the same values. The fraction and adjoining prime expressions remain legible.', 'C3_I_late', 's0424_beta_upper_left.png s0424_beta_upper_right.png s0424_degrees_left.png s0424_degrees_right.png')
note(435, r'The two curly beta forms immediately before article 351 and the fifteen recorded forms in its opening paragraph render as read. The coefficient displays, period arguments, root counts, and degree clauses retain their beta positions; the adjoining single- and double-prime expressions remain separated. Overlap from the preceding source leaf supplies no additional count.', 'C3_I_late', 's0435_a_left.png s0435_a_right.png s0435_article_start_left.png s0435_article_start_right.png s0435_b_left.png s0435_b_right.png s0435_article_end_left.png s0435_article_end_right.png')
note(437, r'The six repaired curly beta forms render in the factor list, two positions of the displayed fraction, the period count, and the concluding degree and root-count clauses. The denominator signs and prime groups remain legible. The next-leaf overlap is accounted for with leaf 438.', 'C3_I_late', 's0437_a_left.png s0437_a_right.png s0437_last_left.png s0437_last_right.png')
note(438, r'The seven repaired curly beta forms render in \(a=\varbeta b\), the degree and root-count clauses, \(\varbeta=2\), and the three later products containing \(\alpha\varbeta\). The German degree phrases preserve their values in sequence; no changed sign is clipped at a line or page break.', 'C3_I_late', 's0438_a_left.png s0438_a_right.png s0438_b_left.png s0438_b_right.png s0438_c_left.png s0438_c_right.png')
note(455, r'The eight curly beta forms of article 360 render in the factor declaration, aggregate term count, four period labels, degree clause, and terminal exponent \(\alpha\varbeta-\alpha\). The exponent is complete at its smaller size. The native “fit” counterpart and German degree wording are retained. The following-leaf overlap is not counted again.', 'C3_I_late', 's0455_beta_left.png s0455_beta_right.png s0455_ordinal_left.png s0455_ordinal_right.png s0455_fit_left.png s0455_fit_right.png')
note(456, r'The sixteen curly beta forms render in the five setup positions, the three positions of point I(a), the five positions of I(b), and the three positions of I(c). The selected powers of \(x\), \(t\), and \(R\) retain their exponent placement, and the one- and two-prime coefficients are complete. The last PDF band was opened again after the leaf 457 rebuild; its changed overlap is included in the later review.', 'C3_I_late', 's0456_setup_left.png s0456_setup_right.png s0456_i_a_left.png s0456_i_a_right.png s0456_i_b_left.png s0456_i_b_right.png s0456_i_c_left.png s0456_i_c_right.png')
note(457, r'The final two bands render all twenty-nine repaired curly beta positions. The previously checked sixteen positions of point II are joined by six positions in the opening period-and-power lines and seven positions in point III. The latter include the term count \(\varbeta-1\), the final \(R^{\varbeta}\), exponents \(2\varbeta-2\) and \(3\varbeta-3\), the period \((\varbeta\gamma,1)\), and powers \(t^{\varbeta}\) and \(t^{\varbeta-2}t^{\prime}\). Both added native crop pairs and the final PDF bands were actually opened. All changed exponents and adjacent prime groups are legible.', 'C3_I_late', 's0457_ii_a_left.png s0457_ii_a_right.png s0457_ii_b_left.png s0457_ii_b_right.png s0457_top_left.png s0457_top_right.png s0457_iii_start_left.png s0457_iii_start_right.png s0457_iii_left.png s0457_iii_right.png')
note(458, r'The final bands render all twenty-one repaired curly beta positions: three in the opening period display, one in \(t^{\varbeta-3}\), one in the sum ending \(\varbeta a\), twelve across the three point-IV rows, and four in the example. The example retains the raised beta root index and the other printed exponent and coefficient positions. The native \(T^{\prime\prime\prime\prime}t^4/T\) term remains as printed. No changed beta, prime group, or fraction is clipped or joined to an adjacent sign.', 'C3_I_late', 's0458_top_left.png s0458_top_right.png s0458_iv_left.png s0458_iv_right.png s0458_example_left.png s0458_example_right.png')
note(459, r'The opening \(\varbeta=n-1\) renders with the repaired curly glyph. The three selected enumerators \(1^{\circ},2^{\circ},3^{\circ}\) retain compact raised rings, and the adjoining period and polynomial expressions remain legible.', 'C3_I_late', 's0459_opening_left.png s0459_opening_right.png', [CASE+'C3-I-NOTATION/I459-first-enumerator.png', CASE+'C3-I-NOTATION/I459-second-third-enumerators.png'])
note(463, r'The two repaired curly beta forms render in \(Y=x^f-\alpha x^{f-1}+\varbeta x^{f-2}-\mathrm{etc.}\) and the following coefficient list. The one- and two-prime forms of \(Y\) and the adjoining coefficients retain their counts and do not collide with subscripts or punctuation.', 'C3_I_late', 's0463_ii_left.png s0463_ii_right.png')
note(477, r'The article 155 contents entry renders the recorded root sign with parenthesized \(bb-ac\), without a horizontal bar. Its \(\bmod M\) clause, the later \(M\), and the form \((a,b,c)\) remain intact on the adjoining lines. All five locator bands were opened; this finding is restricted to that changed counterpart and its line context.', 'C3_I_late', 's0477_barless_left.png s0477_barless_right.png')
note(482, r'The selected concluding-note formula retains its single primes in \(a^{\prime}pRh,\;\pm ahpRa^{\prime},\;\pm aa^{\prime}hRp\). The later repeated forms retain the same one-stroke positions. These small prime marks are clear beside their base letters in the final German bands.', 'C3-I-NOTATION', 'I482-single.png')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic(path, text):
    pending = path.with_suffix(path.suffix + '.tmp')
    pending.write_text(text, encoding='utf-8')
    pending.replace(path)


def main():
    assert not (DEST/'review_findings.json').exists(), 'Receipt already exists'
    current = json.loads((DEST/'render_manifest.json').read_text())
    old = json.loads((OLD/'render_manifest.json').read_text())
    assert current['PDF SHA-256'] == 'd46f10bf3c866cc19510f35f59875af76aabd489b1811ac8ea50d3ebf8530ab0'
    assert old['PDF SHA-256'] == '793cf6090ab117f4be4cc8d26bde982171f08788cb0b834f247ab16ebecccd3a'
    assert sha(OUT/current['PDF']) == current['PDF SHA-256']
    assert sha(OLD/'I_german.pdf') == old['PDF SHA-256']
    assert len(current['regions']) == len(old['regions']) == 101
    assert sorted(FINDINGS) == sorted({r['source leaf'] for r in current['regions']})
    assert len(FINDINGS) == 31

    old_viewed = []
    for i, row in enumerate(old['regions'][:83]):
        preserved = OLD/Path(row['image']).name
        assert sha(preserved) == row['SHA-256']
        old_viewed.append({**row, 'manifest index':i,
            'preserved image':str(preserved.relative_to(OUT)),
            'PDF SHA-256 at actual viewing':old['PDF SHA-256']})

    entries = []
    for leaf, f in FINDINGS.items():
        bands = []
        for i, row in enumerate(current['regions']):
            if row['source leaf'] != leaf:
                continue
            assert sha(OUT/row['image']) == row['SHA-256']
            actual = dict(row)
            actual['manifest index'] = i
            if i < 82:
                assert old['regions'][i]['image'] == row['image']
                preserved = OLD/Path(row['image']).name
                assert preserved.read_bytes() == (OUT/row['image']).read_bytes()
                actual['review route'] = 'Actual old-build image viewed; current image is byte-for-byte identical'
                actual['actual viewed image'] = str(preserved.relative_to(OUT))
                actual['PDF SHA-256 at actual viewing'] = old['PDF SHA-256']
            else:
                actual['review route'] = 'Actual current-build image viewed after final rebuild'
                actual['actual viewed image'] = row['image']
                actual['PDF SHA-256 at actual viewing'] = current['PDF SHA-256']
            bands.append(actual)
        natives = [{'image':p, 'SHA-256':sha(OUT/p)} for p in f['native paths']]
        entries.append({'source leaf':leaf,'finding':f['finding'],
                        'current PDF bands':bands,'native crops actually viewed':natives})

    with (OUT/'CHANGES_DE.tsv').open(newline='',encoding='utf-8') as stream:
        changes = list(csv.DictReader(stream,delimiter='\t'))
    changed_leaves = {r['scan page'] for r in changes if r['volume']=='I' and r.get('place') and r['scan page']}
    state = {
        'recorded at':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
        'reviewer':'i_flags_early',
        'scope':'Changed marked counterparts and their surrounding lines on the 31 listed source leaves; no whole-page reading credit.',
        'current PDF':current['PDF'],
        'current PDF SHA-256':current['PDF SHA-256'],
        'previous PDF preserved at':'reviews/I/before_457_fix/german/I_german.pdf',
        'previous PDF SHA-256':old['PDF SHA-256'],
        'current unique band identities reviewed':101,
        'old-build bands actually viewed':83,
        'current-build bands actually viewed':19,
        'exact-byte-identical previous bands carried forward':82,
        'current-build indices actually viewed':list(range(82,101)),
        'old-build indices actually viewed':list(range(83)),
        'full German changed-leaf count in CHANGES_DE':len(changed_leaves),
        'changed-leaf count limitation':'The full changed-leaf count gives no additional visual-review credit. The other notation changes have their separately recorded exact expansion/node and inverse-byte evidence.',
        'new rendering defects in reviewed counterparts':0,
        'old-build viewed band versions':old_viewed,
        'leaf findings':entries,
    }
    atomic(DEST/'review_findings.json',json.dumps(state,ensure_ascii=False,indent=2)+'\n')

    lines = ['# Volume I German rendered review','',
        'Reviewer: `i_flags_early`. All observations below are based on actually opened native crops and rendered PDF bands. The scope is the changed marked counterparts and surrounding lines on the 31 listed source leaves; it supplies no whole-page scan-reading credit.','',
        f'Current PDF SHA-256: `{current["PDF SHA-256"]}`. Previous reviewed PDF SHA-256: `{old["PDF SHA-256"]}`.','',
        'I opened old-build manifest indices 0–82 (83 band versions), then opened current-build index 82 again and indices 83–100 after the final rebuild (19 band versions). The exact bytes of old indices 0–81 equal those of the corresponding current images. Thus 101 current band identities are covered by 102 actually viewed band versions, with 82 exact-byte carry-forwards and 19 current-build readings. The previous PDF and images are preserved under `reviews/I/before_457_fix/german/`.','',
        f'The German change record contains {len(changed_leaves)} distinct changed source leaves. The visual findings here concern the specified 31 leaf regions. No additional leaf receives visual credit from that full change count. The other recorded prime/bracing changes retain their separate exact expansion/node and inverse-byte evidence.','',
        'No new rendering defect was found in the reviewed marked counterparts. The full image hashes, PDF version for each actual reading, native crop hashes, and the old/current image correspondence are in `review_findings.json`. The current render manifest is `render_manifest.json`.','']
    for entry in entries:
        lines += [f'## Source leaf {entry["source leaf"]}','',entry['finding'],'','Current band identities and actual reading route:','']
        for band in entry['current PDF bands']:
            lines += [f'- `{band["image"]}` — {band["review route"]}. SHA-256 `{band["SHA-256"]}`.']
        lines += ['','Native crops actually opened:','']
        lines += ['- `'+n['image']+'` — SHA-256 `'+n['SHA-256']+'`.' for n in entry['native crops actually viewed']]
        lines += ['']
    atomic(DEST/'receipt.md','\n'.join(lines))

    event('C3-I-DE-PDF-REVIEW','i_flags_early',
        'Actual visual review completed for all 31 assigned German source-leaf regions. Opened 83 old-build band versions and 19 final-build band versions; exact byte equality carries forward 82 old bands, giving coverage of all 101 current band identities. Final PDF SHA-256 '+current['PDF SHA-256']+'. Native crops and exact image hashes, PDF-at-reading history, and individual findings are recorded in reviews/I/german/review_findings.json and receipt.md. No new rendering defect found in the marked counterparts. The full 305 changed-leaf count gives no additional visual or whole-page reading credit.',
        'rendered PDF comparison')
    event('C3-I-RELEASE-DIAGNOSTICS-FINAL457','i_flags_early',
        'Actually reran Volume-I-only check_pages/check_parts wrappers at 2026-12-13T17:01:00.894562+00:00 after the final thirteen beta repairs on scan 457. Parsed 480 source leaves in each edition; zero page defects, zero images missing from the attached edition, and zero unreached marker files. Preserved all 1922 other-volume CHECK_PAGES rows and previous report evidence. Current formula comparisons leave 49 English and 56 German residuals. The complete-counter reconciliation at 2026-12-13T17:01:12.065854+00:00 covers all 105: 85 exact identities, 20 exact recorded transformations, zero unmapped. Actual raw TeX spans remain in analysis/c3_I_math_deltas.json; full reconciliation in analysis/c3_I_residual_reconciliation.json and append-only diagnostic text. No edition mutation, new exception, or visual credit is supplied by these diagnostics.',
        'release diagnostic')
    print(json.dumps({'leaf regions':len(entries),'current band identities':101,'actually viewed band versions':102,
                      'native crop references':sum(len(e['native crops actually viewed']) for e in entries),
                      'changed leaves':len(changed_leaves),'receipt':str((DEST/'receipt.md').relative_to(OUT))}))


if __name__ == '__main__':
    main()
