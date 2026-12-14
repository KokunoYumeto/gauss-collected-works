#!/usr/bin/env python3
"""Apply the independently read leaf228 Ceres reflection at three exact sites."""
from pathlib import Path
import hashlib
import json
import re
from PIL import Image
from c3_records import OUT, active_path, append_tsv, append_markdown, add_place, event, read_tsv, update_row


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    case = OUT / 'knowledge/CHEATSHEET/cases/G031'
    receipt = case / 'A0022_applied_receipt.json'
    assert not receipt.exists()
    paths = {
        'original': 'original-language/volume-VI/edition-20261114/sections/ceres_pallas_222_231.tex',
        'english': 'translations/volume_VI/english/sections/bode_sep_228.tex',
        'german': 'translations/volume_VI/german/sections/bode_sep_228.tex',
    }
    before, after = rb'$\Ceres$', rb'$\CeresReversed$'
    prepared = []
    for ed, rel in paths.items():
        data = active_path(rel).read_bytes()
        start = data.index(rb'\SourceLeaf{228}')
        nxt = re.search(rb'\\SourceLeaf\{[^}]+\}', data[start + 1:])
        end = start + 1 + nxt.start() if nxt else len(data)
        scope = data[start:end]
        assert scope.count(before) == 1
        offset = start + scope.index(before)
        new = data[:offset] + after + data[offset + len(before):]
        assert new[:offset] + before + new[offset + len(after):] == data
        assert re.findall(rb'\\SourceLeaf\{[^}]+\}', data) == re.findall(rb'\\SourceLeaf\{[^}]+\}', new)
        line_start = data.rfind(b'\n', 0, offset) + 1
        line_end = data.find(b'\n', offset)
        line_end = len(data) if line_end < 0 else line_end
        row = {'edition': ed, 'file': rel, 'source leaf': 228,
               'line': data.count(b'\n', 0, offset) + 1, 'byte offset': offset,
               'before': before.decode(), 'after': after.decode(),
               'before source line': data[line_start:line_end].decode(),
               'before SHA-256': sha(data), 'after SHA-256': sha(new),
               'whole-file inverse verified': True,
               'all adjacent bytes and SourceLeaf markers unchanged': True}
        prepared.append((row, data, new))
    # This file records the exact three source preimages before any edition write.
    (case / 'A0022_prepared_transaction.json').write_text(
        json.dumps({'place': 'A0022', 'changes': [r for r, _, _ in prepared]},
                   ensure_ascii=False, indent=2) + '\n')
    for row, data, new in prepared:
        assert active_path(row['file']).read_bytes() == data
        (OUT / 'repo' / row['file']).write_bytes(new)
        assert active_path(row['file']).read_bytes() == new
    evidence = (r'In the closing paragraph on native leaf228, the Ceres outline has '
                r'its C-shaped upper curve opening right and its crossed vertical stem '
                r'at the right. The reviewed German PDF has the opening and stem at '
                r'the left. vi_glyphs and root independently opened both images. '
                r'At the one corresponding site per edition, apply the existing '
                r'\CeresReversed glyph, whose box map is '
                r'\(R(x,y)=(w-x,y)\). Its second application is '
                r'\(R(R(x,y))=(w-(w-x),y)=(x,y)\); the box width and vertical extent '
                r'are preserved. No other glyph in the paragraph is changed.')
    changes = [r for r, _, _ in prepared]
    for row in changes:
        ed = row['edition']
        append_tsv({'original': 'CHANGES_ORIGINAL.tsv', 'english': 'CHANGES_EN.tsv',
                    'german': 'CHANGES_DE.tsv'}[ed],
                   {'volume': 'VI', 'scan page': '228', 'file': row['file'],
                    'line': str(row['line']), 'before': row['before'], 'after': row['after'],
                    'kind': 'local glyph orientation',
                    'what the scan shows' if ed == 'original' else 'why': evidence,
                    'place': 'A0022'})
        append_tsv('NOTATION_APPLIED.tsv', {
            'volume': 'VI', 'edition': ed, 'section': row['file'],
            'printed sign': 'Ceres upper curve opens right; crossed stem at right',
            'the scan pages looked at': '228', 'the LaTeX form': r'\CeresReversed',
            'the row of NOTATION.tsv': 'N322', 'occurrences changed': '1', 'place ids': 'A0022'})
    images = []
    for rel in ['knowledge/CHEATSHEET/cases/G031/VI228-ceres-contour-detail.png',
                'reviews/VI/german/s0228_pdf0250_band02.png']:
        p = OUT / rel
        images.append({'image': rel, 'SHA-256': sha(p.read_bytes()),
                       'dimensions': list(Image.open(p).size),
                       'actual readers': ['vi_glyphs', 'root']})
    pdf = OUT / 'builds/VI/german/VI_german.pdf'
    counts = {'historical G031 canonical Ceres positions per edition': 140,
              'historical G031 canonical CeresReversed positions per edition': 13,
              'A0022 Ceres to CeresReversed positions per edition': 1,
              'current mapped Ceres positions per edition': 139,
              'current mapped CeresReversed positions per edition': 14,
              'unchanged total mapped Ceres outlines per edition': 153,
              'historical glyph_applied_receipt.json retained unchanged': True}
    record = {'place': 'A0022', 'volume': 'VI', 'source leaf': 228,
              'primary reader': 'vi_glyphs', 'independent native/PDF reader': 'root',
              'finding': evidence, 'images actually opened': images,
              'pre-rebuild German PDF': str(pdf.relative_to(OUT)),
              'pre-rebuild German PDF SHA-256': sha(pdf.read_bytes()),
              'changes': changes, 'appended count reconciliation': counts,
              'macro definitions changed': 0,
              'source after-check': 'pending root inspection of actual three source counterparts',
              'new rendered comparison': 'pending coordinated final rebuild'}
    receipt.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    (case / 'A0022_current_counts.json').write_text(json.dumps(counts, indent=2) + '\n')
    note = case / 'A0022_native_ceres.md'
    note.write_text('# A0022 — Ceres orientation on native leaf228\n\n' + evidence + '\n\n'
                    'The exact three source offsets, whole-file preimage and result hashes, '
                    'inverse checks, and actual native/PDF image hashes are in '
                    '`A0022_applied_receipt.json`. The historical initial census remains '
                    'unchanged; `A0022_current_counts.json` appends the current count map. '
                    'The final rendered check awaits the coordinated rebuild.\n')
    append_tsv('PLACES_ADDED_BY_RUN.tsv', {
        'id': 'A0022', 'volume': 'VI', 'scan page': '228',
        'file (under repo/)': paths['original'], 'line': str(changes[0]['line']),
        'kind': 'glyph orientation mismatch', 'what the note says': evidence,
        'note file': 'out/' + str(note.relative_to(OUT))})
    add_place('A0022', evidence, 'corrected', 'carried into English and German', 'vi_glyphs')
    row = next(r for r in read_tsv('standards/NOTATION.tsv') if r['id'] == 'N322')
    update_row('standards/NOTATION.tsv', 'id', 'N322', {
        'observed forms and body counts': json.dumps({r'current VI \CeresReversed': 14}),
        'body counts by volume': json.dumps({'VI': {r'\CeresReversed': 14}}),
        'count meaning': row['count meaning'] + ' The initial G031 count was 13 per edition; '
        'A0022 adds the independently read leaf228 position, for 14. Historical census '
        'and exact 140/13 to 139/14 reconciliation are retained in G031/A0022_current_counts.json.'})
    event('C3-VI228-A0022-ROOT-NATIVE', 'root',
          'Actually opened VI228-ceres-contour-detail.png and the current German '
          's0228_pdf0250_band02.png. The native opening and crossed stem are at the '
          'right; the PDF places them at the left. The existing horizontal reflection '
          'is supported. Exact image hashes are in G031/A0022_applied_receipt.json.')
    event('C3-VI228-A0022-TRANSACTION', 'vi_glyphs',
          'Applied one existing CeresReversed token per edition at the exact leaf228 '
          'closing-paragraph counterpart. All three whole-file inverse checks pass, '
          'and all adjacent bytes, source markers and macro definitions are unchanged. '
          'The historical glyph census remains unchanged; the bounded count update '
          'and actual source hashes are in G031/A0022_applied_receipt.json.',
          'computation or formal certificate')
    append_markdown('knowledge/CHEATSHEET/cases/G031/case.md',
                    '\n\n## A0022: native leaf228 Ceres reflection\n\n' + evidence + '\n\n'
                    'The exact source transaction and appended count reconciliation '
                    'are in `A0022_applied_receipt.json` and `A0022_current_counts.json`.\n')
    print(json.dumps({'place': 'A0022', 'files': 3, 'tokens changed': 3,
                      'receipt': str(receipt.relative_to(OUT))}))


if __name__ == '__main__':
    main()
