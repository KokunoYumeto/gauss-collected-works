"""Apply the twenty actually read looped-beta signs on marked II leaves 364/365."""
from pathlib import Path
import hashlib
import re
import sys
sys.path.insert(0, str(Path(__file__).parent))
from c3_records import ROOT, OUT, active_path, append_tsv, append_markdown, event
from tex_math_spans import scan

EDITIONS = [
    ('original', 'original-language/volume-II/sections/biquadratic_361_365.tex', 'CHANGES_ORIGINAL.tsv'),
    ('english', 'translations/volume_II/english/sections/postbiquad_V_7_12.tex', 'CHANGES_EN.tsv'),
    ('german', 'translations/volume_II/german/sections/postbiquad_V_7_12.tex', 'CHANGES_DE.tsv'),
]
receipt = ['# Bounded beta repairs on Volume II scans 364 and 365\n',
           'Both ii_pages and ii_notation independently opened the native top, middle, lower, and bottom strip pairs for each leaf. Scan 364 shows fourteen looped beta signs: four in the opening display, five in the remainder paragraph, two in the paired identities, one in the sign condition, and two in the closing positivity statements. Scan 365 shows six: two fraction denominators, one defining identity, two paired identities, and one sign condition. The exact glyph mapping is \\(\\beta\\) to the existing \\(\\varbeta\\) macro, with all surrounding atoms preserved.\n']
for edition, relative, ledger in EDITIONS:
    before = active_path(relative).read_bytes().decode('utf-8')
    changes, replacements = [], []
    for leaf, expected in [(364, 14), (365, 6)]:
        start = before.index(r'\SourceLeaf{' + str(leaf) + '}')
        next_leaf = re.search(r'\\SourceLeaf\{\d+\}', before[start + 1:])
        end = start + 1 + next_leaf.start() if next_leaf else len(before)
        scope = before[start:end]
        assert len(re.findall(r'\\beta\b', scope)) == expected
        spans, problems = scan(scope)
        assert not problems, problems
        count = 0
        for span in spans:
            old = span.group()
            n = len(re.findall(r'\\beta\b', old))
            if not n:
                continue
            count += n
            new = re.sub(r'\\beta\b', lambda _: r'\varbeta', old)
            absolute = start + span.start()
            why = (f'Native scan {leaf}, looped-beta positions {count-n+1}–{count} of {expected}: '
                   'the small upper loop and rounded lower bowl were personally read with the complete formula or sentence in the G021 native strip pairs. '
                   'ii_notation independently read the same positions. This edit changes only the glyph macro; every coefficient, exponent, sign, and delimiter remains byte-for-byte unchanged.')
            changes.append({'volume': 'II', 'scan page': str(leaf), 'file': relative,
                            'line': str(before[:absolute].count('\n') + 1),
                            'before': old, 'after': new,
                            'kind': 'source glyph correction' if edition == 'original' else 'source-reading counterpart',
                            'what the scan shows' if edition == 'original' else 'why': why,
                            'place': 'P0755'})
            replacements.append((absolute, start + span.end(), new))
        assert count == expected, (edition, leaf, count)
    after = before
    for a, b, replacement in reversed(replacements):
        after = after[:a] + replacement + after[b:]
    assert before.count(r'\beta') - after.count(r'\beta') == 20
    assert after.count(r'\varbeta') - before.count(r'\varbeta') == 20
    target = OUT / 'repo' / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(after.encode('utf-8'))
    append_tsv(ledger, changes)
    receipt.append(f'## {edition.capitalize()}\n\n- File: `{relative}`.\n- Twenty glyph changes in {len(changes)} exact math spans.\n- Before SHA-256: `{hashlib.sha256(before.encode()).hexdigest()}`.\n- After SHA-256: `{hashlib.sha256(after.encode()).hexdigest()}`.\n')
    print(edition, '20 glyph changes;', len(changes), 'math spans')
append_markdown('knowledge/CHEATSHEET/cases/G021/BETA_LOCAL_364_365.md', '\n'.join(receipt))
event('P0755', 'ii_pages', r'Applied the twenty personally read looped-beta signs on scans 364 and 365 to original, English and German: fourteen on 364 and six on 365. The exact mapping is \(\beta\) to the already defined \(\varbeta\); all other bytes in the selected math spans remain. Native top/middle/lower/bottom strip pairs under G021 were independently read by ii_notation. Exact math-span ledger rows and per-file hashes are recorded in BETA_LOCAL_364_365.md. No place checker is set until the completed edits are independently inspected.')
