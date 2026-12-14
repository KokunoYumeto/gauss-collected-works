"""Bounded glyph repairs encountered in the twenty authorized II prime witnesses.

All selectors name complete existing math spans within one SourceLeaf. Native
readers have approved the individual positions; this script does not infer a
glyph from the lexical inventory. Run without --apply to inspect the plan.
"""
from collections import defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import OUT, active_path, append_tsv, append_markdown, event
from tex_math_spans import scan

KIND = 'local printed beta glyph correction encountered in prime witness'
CASE = 'knowledge/CHEATSHEET/cases/G021/'
GROUPS = [
    dict(page=72, source='third_algorithm_071_074.tex', target='third_algorithm.tex',
         readers='ii_pages and ii_notation', expected=8,
         crops=['II72-middle-left-prime-second.png', 'II72-middle-right-prime-second.png'],
         selectors=[
             (r'\gbr{\frac ab}', [0], 1, 6, 'the three bracket identities, two beta coefficients in each row'),
             (r'\varphi(b,a)=', [0], 1, 1, 'the first phi identity coefficient'),
             (r"\varphi(a,b)=a'b'-", [0], 1, 1, 'the second phi identity coefficient'),
         ]),
    dict(page=86, source='fourth_paper_086_090.tex', target='fourth_paper_13_19.tex',
         readers='ii_pages and ii_notation', expected=3,
         crops=['II86-middle-left-prime-second.png', 'II86-middle-right-prime-second.png'],
         selectors=[
             (r"$\beta,\beta',\beta''$", [0], 5, 3,
              'the first beta factor-label list in point III, with zero, one and two primes'),
         ]),
    dict(page=255, source='analysis_remarks_and_purae_251_255.tex', target='purae_1_4.tex',
         readers='ii_pages, ii_figures and ii_notation', expected=4,
         crops=['II255-lower-left-prime-second.png', 'II255-lower-right-prime-second.png'],
         selectors=[
             (r'\mu\equiv-\lambda(\mathrm{mod.}\,\beta)', [0], 1, 1,
              'the final modulus of the paragraph preceding theorem 4'),
             (r'$x^\beta-1=0$', [0], 1, 1, 'the theorem 4 equation exponent'),
             (r"&[r,R]\times[r',R']=", [0], 1, 2,
              'the terminal R and nested g exponents in the theorem 4 displayed product'),
         ]),
    dict(page=256, source='purae_256_260.tex', target='purae_1_4.tex',
         readers='ii_figures and ii_notation', expected=5,
         crops=['II256-upper-left-prime-second.png', 'II256-upper-right-prime-second.png',
                'II256-middle-left-prime-second.png', 'II256-middle-right-prime-second.png'],
         selectors=[
             (r"&[rr',RR']+R'[rr'", [0], 1, 2,
              'the terminal primed-R and nested g exponents in the swapped product'),
             (r'$x^\beta-1=0$', [0], 1, 1, 'the following equation exponent'),
             (r'$0,1,2,3\ldots\beta\gamma-1$', [0], 1, 1, 'the upper end of the number range'),
             (r'$\beta^{\mu-1}\gamma^{\mu-1}$', [0], 1, 1, 'the final count of terms'),
         ]),
    dict(page=277, source='periodes_nexus_276_280.tex', target='periods_276_278.tex',
         readers='ii_figures and ii_notation', expected=6,
         crops=['II277-upper-left-prime-second.png', 'II277-upper-right-prime-second.png',
                'II277-lower-left-prime-second.png', 'II277-lower-right-prime-second.png'],
         selectors=[
             (r'$b=p^\beta$', [0], 1, 1, 'the closing b equals p to beta identity'),
             (r'$p^{\alpha+\beta}$', [0, 1, 2], 4, 1,
              'the three fully visible class counts: donneront, point 3, and Or si ces'),
             (r'$a^\alpha,b^\beta,c^\gamma$', [0, 1], 2, 1,
              'the two comma-separated power lists in theorem II'),
         ]),
    dict(page=315, source='nexus_ternary_311_315.tex', target='ternary_315_318.tex',
         readers='ii_figures and ii_notation', expected=6,
         crops=['II315-prime-context-left.png', 'II315-prime-context-right.png'],
         selectors=[
             (r'\ldots\quad\beta u', [0], 1, 3,
              'the beta coefficients in the inline product pair'),
             (r'\times(\beta u', [0], 1, 3,
              'the beta coefficients in the displayed multiplication'),
         ]),
]


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def change_glyphs(old):
    # A formerly single control-sequence exponent receives a group around the
    # single mathord produced by varbeta. Nested or already grouped exponents
    # retain all existing delimiters.
    new = re.sub(r'([_^])\\beta\b', lambda m: m.group(1) + r'{\varbeta}', old)
    return re.sub(r'\\beta\b', lambda _: r'\varbeta', new)


def prepare():
    plans = {}
    for edition, ledger in [('original', 'CHANGES_ORIGINAL.tsv'), ('english', 'CHANGES_EN.tsv'),
                            ('german', 'CHANGES_DE.tsv')]:
        for group in GROUPS:
            rel = ('original-language/volume-II/sections/' + group['source'] if edition == 'original'
                   else 'translations/volume_II/' + edition + '/sections/' + group['target'])
            key = (edition, rel)
            plan = plans.setdefault(key, dict(edition=edition, relative=rel, ledger=ledger,
                                             before=active_path(rel).read_bytes().decode('utf-8'),
                                             replacements=[], changes=[], pages=defaultdict(int)))
            text = plan['before']
            start = text.index(r'\SourceLeaf{' + str(group['page']) + '}')
            end_marker = re.search(r'\\SourceLeaf\{\d+\}', text[start + 1:])
            end = start + 1 + end_marker.start() if end_marker else len(text)
            spans, problems = scan(text[start:end])
            assert not problems, problems
            count = 0
            for needle, indices, occurrence_count, beta_count, label in group['selectors']:
                matched = [span for span in spans if needle in span.group()]
                assert len(matched) == occurrence_count, (edition, group['page'], needle, len(matched))
                for index in indices:
                    span = matched[index]
                    old = span.group()
                    assert len(re.findall(r'\\beta\b', old)) == beta_count
                    new = change_glyphs(old)
                    absolute = start + span.start()
                    assert all(a != absolute for a, _, _ in plan['replacements'])
                    description = (f"Native scan {group['page']}, {label}, occurrence {index + 1} of "
                                   f"{occurrence_count} matching math spans: {beta_count} looped beta signs, "
                                   f"independently read by {group['readers']} in " + ', '.join(group['crops']) + '. '
                                   'The glyph control sequence changes from beta to the existing varbeta; '
                                   'a single unbraced beta exponent is enclosed around that one mathord. '
                                   'All other atoms and surrounding bytes are retained.')
                    plan['changes'].append({'volume': 'II', 'scan page': str(group['page']), 'file': rel,
                                            'line': str(text[:absolute].count('\n') + 1),
                                            'before': old, 'after': new, 'kind': KIND,
                                            'what the scan shows' if edition == 'original' else 'why': description,
                                            'place': 'P0517'})
                    plan['replacements'].append((absolute, start + span.end(), new))
                    count += beta_count
            assert count == group['expected'], (edition, group['page'], count)
            plan['pages'][str(group['page'])] += count
    for plan in plans.values():
        after = plan['before']
        for a, b, replacement in sorted(plan['replacements'], reverse=True):
            after = after[:a] + replacement + after[b:]
        expected = sum(plan['pages'].values())
        assert plan['before'].count(r'\beta') - after.count(r'\beta') == expected
        assert after.count(r'\varbeta') - plan['before'].count(r'\varbeta') == expected
        plan['after'] = after
    return list(plans.values())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    plans = prepare()
    summary = [dict(edition=p['edition'], file=p['relative'], pages=dict(p['pages']),
                    math_spans=len(p['changes']), before_sha256=sha(p['before']),
                    after_sha256=sha(p['after'])) for p in plans]
    print(json.dumps(summary, indent=2))
    if not args.apply:
        return
    receipt = ['# Bounded beta repairs encountered in the Volume II prime witnesses\n\n',
               'The exact glyph mapping is `\\beta` → `\\varbeta`. A single unbraced exponent '
               '`^\\beta` maps to `^{\\varbeta}`: its exponent remains the one printed beta atom, '
               'now supplied by the existing Noto Serif Italic mathord macro. The transaction '
               'retains existing prime tokens, nested exponents, coefficients, operators, '
               'delimiters, prose, and line endings.\n\n',
               'All glyph positions named below have two actual native readers. The script '
               'selects only their complete existing mathematical counterparts. Cropped signs '
               'outside those named positions receive no glyph correction.\n\n']
    for group in GROUPS:
        receipt.append(f"## Scan {group['page']}\n\n{group['expected']} printed positions; readers: "
                       f"{group['readers']}.\n\n")
        for name in group['crops']:
            path = OUT / CASE / name
            receipt.append(f'- [{name}]({name}), SHA-256 `{hashlib.sha256(path.read_bytes()).hexdigest()}`.\n')
        receipt.append('\n')
    # Refuse stale reads before any edition mutation.
    for plan in plans:
        assert active_path(plan['relative']).read_bytes().decode('utf-8') == plan['before']
    for plan in plans:
        target = OUT / 'repo' / plan['relative']
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(plan['after'].encode('utf-8'))
        append_tsv(plan['ledger'], plan['changes'])
    receipt.append('## File receipt\n\n```json\n' + json.dumps(summary, indent=2) + '\n```\n')
    append_markdown(CASE + 'BETA_LOCAL_PRIME_CONTEXT.md', ''.join(receipt))
    (OUT / CASE / 'beta_prime_context_manifest.json').write_text(
        json.dumps(dict(groups=GROUPS, files=summary), indent=2) + '\n')
    event('P0517', 'ii_pages',
          'Applied only the independently read looped-beta positions encountered in the agreed prime '
          'witnesses: ' + ', '.join(str(g['page']) + ': ' + str(g['expected']) for g in GROUPS) +
          '. Exact original, English and German math-span rows record the glyph mapping and necessary '
          'single-exponent bracing; BETA_LOCAL_PRIME_CONTEXT.md records native assets and file hashes. '
          'The completed patch awaits independent current-byte inspection before checker credit.')


if __name__ == '__main__':
    main()
