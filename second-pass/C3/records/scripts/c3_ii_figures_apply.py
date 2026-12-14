"""Apply the seven visually read II/320 beta forms, preserving all other bytes."""
from pathlib import Path
import hashlib
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c3_records as records

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'out'
CASE = OUT / 'knowledge/CHEATSHEET/cases/G019'
MACRO = (r'\newfontfamily\GaussBetaFont{Noto Serif Italic}' + '\n' +
         r'\newcommand{\varbeta}{\mathord{\text{\GaussBetaFont\symbol{"03D0}}}}')
ANCHOR = r'\newcommand{\gbr}[1]{\left[#1\right]}'
EDITIONS = [
    ('original', 'original-language/volume-II', 'CHANGES_ORIGINAL.tsv', 'what the scan shows'),
    ('English', 'translations/volume_II/english', 'CHANGES_EN.tsv', 'why'),
    ('German', 'translations/volume_II/german', 'CHANGES_DE.tsv', 'why'),
]
LABELS = [r'\beta\alpha\gamma', r'\alpha\beta\gamma', r'\gamma\alpha\beta',
          r'\alpha\gamma\beta', r'\gamma\beta\alpha', r'\beta\gamma\alpha']
POSITIONS = ['upper-left', 'upper-right', 'middle-left', 'middle-right', 'lower-left', 'lower-right']

receipt = []
for edition, base, ledger, evidence_key in EDITIONS:
    entries = []
    section = 'sections/ternary_316_320.tex' if edition == 'original' else 'sections/ternary_319_320.tex'
    for part in ('diagrams/native320_hexakis.tex', section, 'common.tex'):
        rel = base + '/' + part
        active = records.active_path(rel)
        # These nine incoming files were all inherited from repo at this bounded edit's start.
        # On an interrupted execution, accept only the exact planned after-bytes already written.
        before_bytes = (ROOT / 'repo' / rel).read_bytes()
        before = before_bytes.decode('utf-8')
        newline = '\r\n' if '\r\n' in before else '\n'
        changes = []
        if part.startswith('diagrams/'):
            assert before.count(r'\beta') == 6 and r'\varbeta' not in before
            for label, position in zip(LABELS, POSITIONS):
                old = r'\ensuremath{' + label + '}'
                new = old.replace(r'\beta', r'\varbeta')
                assert before.count(old) == 1, (rel, old)
                evidence = (f'Native scan 320 {position} Hexakisoctaeder region: the beta has an upper loop and rounded lower body. '
                            'G019/II320_hexakis_native2x.png and same-copy grey confirm the printed form; root independently read it. '
                            'Only that glyph command changes in this label; node position and adjacent alpha/gamma remain byte-identical.')
                changes.append((before.index(old), old, new, 'source glyph correction' if edition == 'original' else 'source-reading counterpart', evidence))
        elif part.startswith('sections/'):
            old = r'\[\alpha<\beta<\gamma\]'
            new = old.replace(r'\beta', r'\varbeta')
            assert before.count(old) == 1, rel
            evidence = (r'Native scan 320 inequality directly beneath the six-region figure reads \(\alpha<\varbeta<\gamma\), '
                        'with the same looped beta. G019/II320_inequality_native4x.png was independently read by ii_figures and root; '
                        'both comparison signs and adjacent variables are retained.')
            changes.append((before.index(old), old, new, 'source glyph correction' if edition == 'original' else 'source-reading counterpart', evidence))
        else:
            assert r'\GaussBetaFont' not in before and r'\newcommand{\varbeta}' not in before
            assert before.count(ANCHOR) == 1
            new = ANCHOR + newline + MACRO.replace('\n', newline)
            evidence = (r'Provides the exact released Volume I glyph mapping: \(\varbeta\) is the math-ordinary Noto Serif Italic character U+03D0. '
                        'This supports the seven personally read looped beta forms on native scan 320 and the separately owned scan 91 repairs; '
                        'the mapping is added once per edition.')
            changes.append((before.index(ANCHOR), ANCHOR, new, 'source glyph definition', evidence))
        after = before
        for offset, old, new, kind, evidence in sorted(changes, reverse=True):
            assert after[offset:offset + len(old)] == old
            after = after[:offset] + new + after[offset + len(old):]
            entries.append({'volume': 'II', 'scan page': '320', 'file': rel,
                            'line': str(before.count('\n', 0, offset) + 1),
                            'before': old, 'after': new, 'kind': kind,
                            evidence_key: evidence, 'place': 'D0050'})
        after_bytes = after.encode('utf-8')
        # Reverse each exact substitution and require reconstruction of the incoming bytes.
        reconstructed = after
        for offset, old, new, *_ in sorted(changes):
            assert reconstructed[offset:offset + len(new)] == new
            reconstructed = reconstructed[:offset] + old + reconstructed[offset + len(new):]
        assert reconstructed.encode('utf-8') == before_bytes
        target = OUT / 'repo' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        assert active.read_bytes() in (before_bytes, after_bytes), rel
        if active.read_bytes() != after_bytes:
            target.write_bytes(after_bytes)
        receipt.append({'edition': edition, 'file': rel, 'before_sha256': hashlib.sha256(before_bytes).hexdigest(),
                        'after_sha256': hashlib.sha256(after_bytes).hexdigest(),
                        'line_ending': 'CRLF' if newline == '\r\n' else 'LF',
                        'exact_substitutions': len(changes), 'inverse_bytes_equal': True})
    assert len(entries) == 8
    existing = [r for r in records.read_tsv(ledger) if r.get('place') == 'D0050']
    if existing:
        assert existing == entries, ledger
    else:
        records.append_tsv(ledger, entries)
CASE.mkdir(parents=True, exist_ok=True)
(CASE / 'beta_edit_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
records.event('C3-II-D0050-BETA-APPLIED', 'ii_figures',
              'Applied the seven root-second-read native scan 320 looped beta forms to original, English and German: six Hexakisoctaeder node labels plus the immediately adjacent inequality. '
              'Added the exact released Volume I varbeta glyph definition once in each II common.tex. Eight physical change records per edition; inverse reconstruction equals every incoming byte sequence. No other diagram/body bytes changed.')
print(json.dumps({'glyphs_per_edition': 7, 'records_per_edition': 8, 'files': receipt}, indent=2))
