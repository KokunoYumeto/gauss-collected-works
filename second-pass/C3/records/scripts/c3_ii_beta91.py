#!/usr/bin/env python3
"""Apply the twenty individually read looped beta signs in II Article 17."""
import hashlib
import json
import re

from c3_records import OUT, active_path, append_tsv, event
from c3_i_notation import record_changed
from tex_math_spans import scan

EDITIONS = [
    ('original', 'original-language/volume-II/sections/fourth_paper_091_095.tex',
     'CHANGES_ORIGINAL.tsv', 'solutiones diversas.'),
    ('english', 'translations/volume_II/english/sections/fourth_paper_13_19.tex',
     'CHANGES_EN.tsv', 'different solutions.'),
    ('german', 'translations/volume_II/german/sections/fourth_paper_13_19.tex',
     'CHANGES_DE.tsv', 'verschiedene Lösungen.'),
]


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def main():
    plans = []
    for edition, relative, ledger, ending in EDITIONS:
        text = active_path(relative).read_bytes().decode('utf-8')
        start = text.index(r'\Article{17}')
        stop = text.index(ending, start) + len(ending)
        assert len(re.findall(r'\\beta\b', text[start:stop])) == 20
        spans, problems = scan(text)
        assert not problems
        edits, rows = [], []
        count = 0
        for span in spans:
            if span.end() <= start or span.start() >= stop:
                continue
            old = span.group()
            n = len(re.findall(r'\\beta\b', old))
            if not n:
                continue
            assert start <= span.start() < span.end() <= stop
            new = re.sub(r'\\beta\b', lambda _: r'\varbeta', old)
            assert new.replace(r'\varbeta', r'\beta') == old
            edits.append((span.start(), span.end(), new))
            count += n
            evidence = (
                f'Native leaf91 Article17, positions {count-n+1}–{count} of20: '
                'the curled head and closed lower bowl were personally read by ii_notation '
                'and independently by root in six middle and two upper tight G021 crops. '
                'Only the glyph control word changes; all coefficients, primes, zeros, '
                'operators and delimiters retain their current bytes. The next paragraph '
                'lies outside this bounded repair.')
            rows.append({'volume': 'II', 'scan page': '91', 'file': relative,
                         'line': str(text.count('\n', 0, span.start()) + 1),
                         'before': old, 'after': new,
                         'kind': 'source glyph correction' if edition == 'original'
                                 else 'source-reading counterpart',
                         'what the scan shows' if edition == 'original' else 'why': evidence,
                         'place': 'P0755'})
        assert count == 20
        result = text
        for a, b, new in reversed(edits):
            result = result[:a] + new + result[b:]
        inverse, cursor, delta = [], 0, 0
        for a, b, new in edits:
            na = a + delta
            assert result[na:na+len(new)] == new
            inverse.extend((result[cursor:na], text[a:b]))
            cursor = na + len(new)
            delta += len(new) - (b-a)
        inverse.append(result[cursor:])
        assert ''.join(inverse) == text
        assert result.count('\r\n') == text.count('\r\n')
        assert re.findall(r'\\SourceLeaf\{\d+\}', result) == re.findall(r'\\SourceLeaf\{\d+\}', text)
        plans.append((edition, relative, ledger, text, result, rows))
    receipts = []
    for edition, relative, ledger, before, after, rows in plans:
        assert active_path(relative).read_bytes().decode('utf-8') == before
        target = OUT / 'repo' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(after.encode('utf-8'))
        append_tsv(ledger, rows)
        record_changed(relative, 'C3 II P0755: twenty native-read looped beta signs in Article17 on leaf91')
        receipts.append({'edition': edition, 'file': relative, 'glyph count': 20,
                         'exact fragment count': len(rows), 'before sha256': sha(before),
                         'after sha256': sha(after), 'inverse recovered before': True,
                         'CRLF count': after.count('\r\n'), 'SourceLeaf sequence unchanged': True})
        append_tsv('NOTATION_APPLIED.tsv', {
            'volume': 'II', 'edition': edition, 'section': 'fourth_paper: Article17 on native91',
            'printed sign': 'curled-head, closed-bowl variant beta, twenty bounded Article17 positions',
            'the scan pages looked at': '91', 'the LaTeX form': r'\varbeta',
            'the row of NOTATION.tsv': 'N102', 'occurrences changed': '20',
            'place ids': 'P0755 P0753 P0754'})
    (OUT / 'knowledge/CHEATSHEET/cases/G021/beta91_receipt.json').write_text(
        json.dumps(receipts, ensure_ascii=False, indent=2) + '\n')
    event('P0755', 'ii_notation',
          'Applied exactly twenty read looped-beta glyphs in Article17 on native91 to all three editions. '
          'Exact fragments and per-file hashes are recorded; inverse reconstruction, CRLF counts and '
          'SourceLeaf token sequences agree. This repair is separate from ii_pages twenty signs on364/365.',
          'targeted proof check')
    print(json.dumps(receipts, indent=2))


if __name__ == '__main__':
    main()
