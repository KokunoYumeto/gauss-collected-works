#!/usr/bin/env python3
"""Apply the 31 individually witnessed beta forms in the Summarische article."""
import datetime
import hashlib
import json
import re

from c3_records import OUT, active_path, add_place, append_markdown, append_tsv, event, read_tsv, update_row
from c3_i_notation import forward_file, inverse_file, record_changed

CASE = OUT / 'knowledge/CHEATSHEET/cases/G031'
PRIMARY = CASE / 'A0020_root_native_readings.json'
SECOND = CASE / 'A0020_independent_beta_native_vi_glyphs.json'
RECEIPT = CASE / 'A0020_applied_receipt.json'
EXPECTED = {154: 5, 157: 2, 159: 6, 160: 2, 162: 4, 164: 6, 168: 6}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    assert not RECEIPT.exists()
    assert not any(r['id'] == 'A0020' for r in read_tsv('PLACES_DONE.tsv'))
    primary = json.loads(PRIMARY.read_text())
    second = json.loads(SECOND.read_text())
    assert second['worker'] == 'vi_glyphs'
    assert {int(k): v for k, v in second['leaf counts'].items()} == EXPECTED
    native = {(r['source leaf'], r['leaf ordinal']): r for r in second['per-occurrence readings']}
    assert len(native) == 31
    assert all(r['native contour'] == 'curled upper stroke with a closed lower bowl' for r in native.values())
    for r in second['native images actually opened']:
        assert sha((OUT / r['image']).read_bytes()) == r['SHA-256']
    snapshots = {r['edition']: r for r in second['source snapshots before any A0020 correction']}
    prepared = []
    for edition, source in primary['source counterparts'].items():
        relative = source['file']
        data = active_path(relative).read_bytes()
        assert sha(data) == source['before SHA-256'] == snapshots[edition]['SHA-256 at reading']
        text = data.decode()
        assert len(re.findall(r'\\beta(?![A-Za-z])', text)) == 31
        assert not re.search(r'\\varbeta(?![A-Za-z])', text)
        rows = []
        replacements = []
        for occurrence, independently_mapped in zip(source['occurrences'], snapshots[edition]['beta occurrences'], strict=True):
            key = (occurrence['source leaf'], occurrence['leaf ordinal'])
            assert independently_mapped['source leaf'] == key[0]
            assert independently_mapped['leaf ordinal'] == key[1]
            start = occurrence['character offset']
            assert independently_mapped['char range'] == [start, start + 5]
            assert text[start:start + 5] == r'\beta'
            assert native[key]['source line by edition'][edition] == occurrence['line']
            evidence = ('A0020: root and vi_glyphs independently opened the native occurrence '
                        f"{key[0]}:{key[1]} in the printed Summarische article. It has an upper curl "
                        'and closed lower bowl. Apply the existing FreeSerif U+03D0 canonical '
                        r'\(\varbeta\) binding at this exact position. Every adjacent prime, '
                        'power, brace, operator and all other source bytes are retained. '
                        'G031/A0020_root_native_readings.json and '
                        'A0020_independent_beta_native_vi_glyphs.json bind the actual views; '
                        'A0020_applied_receipt.json gives exact whole-file inverse/replay.')
            row = {'volume': 'VI', 'scan page': str(key[0]), 'file': relative,
                   'line': str(occurrence['line']), 'before': r'\beta', 'after': r'\varbeta',
                   'kind': 'notation', 'what the scan shows' if edition == 'original' else 'why': evidence,
                   'place': 'A0020'}
            rows.append(row)
            replacements.append(dict(occurrence, **{'independent native context': native[key]['native context']}))
        post = forward_file(text, rows)
        assert inverse_file(post, rows) == text
        assert post.replace(r'\varbeta', r'\beta') == text
        assert re.findall(r'\\SourceLeaf\{[^}]+\}', post) == re.findall(r'\\SourceLeaf\{[^}]+\}', text)
        assert re.findall(r'\^\{[^}]*\}', post) == re.findall(r'\^\{[^}]*\}', text)
        assert (post.count('\r\n'), post.count('\n')) == (text.count('\r\n'), text.count('\n'))
        prepared.append({'edition': edition, 'file': relative, 'before SHA-256': sha(data),
                         'after SHA-256': sha(post.encode()), 'replacements': replacements,
                         'fragments': rows, 'whole-file inverse verified': True,
                         'all other bytes retained': True, 'superscript atom strings retained': True,
                         '_before': data, '_after': post.encode()})
    for plan in prepared:
        assert active_path(plan['file']).read_bytes() == plan['_before']
        (OUT / 'repo' / plan['file']).write_bytes(plan['_after'])
        assert sha(active_path(plan['file']).read_bytes()) == plan['after SHA-256']
        append_tsv({'original': 'CHANGES_ORIGINAL.tsv', 'english': 'CHANGES_EN.tsv',
                    'german': 'CHANGES_DE.tsv'}[plan['edition']], plan['fragments'])
        record_changed(plan['file'], 'A0020: 31 individually read curled beta forms in the Summarische article')
        append_tsv('NOTATION_APPLIED.tsv', {'volume': 'VI', 'edition': plan['edition'],
                   'section': 'VI-S026: Summarische Übersicht; printed September 1809 article',
                   'printed sign': 'Upper curl with closed lower bowl, individually read at all31 positions',
                   'the scan pages looked at': ', '.join(map(str, EXPECTED)),
                   'the LaTeX form': r'\varbeta', 'the row of NOTATION.tsv': 'N102',
                   'occurrences changed': '31', 'place ids': 'A0020'})
    evidence = (r'All31 beta positions in the printed Summarische article on native leaves154,157,159,160,162,164,168 '
                r'have the upper curl and closed lower bowl. Root and vi_glyphs read every listed occurrence independently. '
                r'Each corresponding source token now maps from \(\beta\) to the existing canonical \(\varbeta\). '
                r'The same 31-position map is applied in the original, English and German; all adjacent prime and power atoms '
                r'are retained, including \(\varbeta^{\prime2}\) under the radical on164. '
                r'Exact native views, offsets and whole-file inverse/replay appear in G031/A0020_applied_receipt.json.')
    receipt = {'place': 'A0020', 'volume': 'VI', 'status': 'applied; independent actual-after source check and final PDFs pending',
               'recorded UTC': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'primary reader and author': 'root', 'independent native reader': 'vi_glyphs',
               'first encountered by': 'vi_pages during the actual English leaf164 PDF comparison',
               'primary receipt': str(PRIMARY.relative_to(OUT)), 'primary receipt SHA-256': sha(PRIMARY.read_bytes()),
               'independent receipt': str(SECOND.relative_to(OUT)), 'independent receipt SHA-256': sha(SECOND.read_bytes()),
               'native counts by leaf': EXPECTED, 'native positions': 31, 'edition fragments': 93,
               'finding': evidence, 'files': [{k: v for k, v in p.items() if not k.startswith('_')} for p in prepared],
               'rendered comparison': 'pending coordinated final rebuild; existing review receipts keep the earlier PDF hashes'}
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    note = CASE / 'A0020_article_beta.md'
    note.write_text('# A0020 — curled beta throughout the Summarische article\n\n' + evidence + '\n\n'
                    'The finite occurrence map has counts154:5,157:2,159:6,160:2,162:4,164:6,168:6. '
                    'The exact change is one glyph control token at each recorded byte position. '
                    'The inverse replaces only those31 tokens and recovers every byte of the preceding source file. '
                    'The same construction is recorded separately for each translation. '
                    'The historical prime-node certificate remains a certificate of its recorded earlier source state; '
                    'this later glyph step preserves the prime and exponent token strings while selecting the witnessed letter contour.\n')
    first = prepared[0]
    append_tsv('PLACES_ADDED_BY_RUN.tsv', {'id': 'A0020', 'volume': 'VI', 'scan page': '154,157,159,160,162,164,168',
               'file (under repo/)': first['file'], 'line': str(first['replacements'][0]['line']),
               'kind': 'printed beta form throughout the encountered article', 'what the note says': evidence,
               'note file': 'out/' + str(note.relative_to(OUT))})
    add_place('A0020', evidence, 'notation settled', 'carried into English and German', 'root')
    for ident, suffix in [('N101', 'After A0020 the earlier VI statement about51 retained baseline tokens describes the pre-A0020 state. Actual occurrence-by-occurrence native reading of the Summarische article moves31 of those positions to N102. The canonical VI body beta count becomes79 per edition (110 minus31); the other glyph mappings are unchanged by this step.'),
                          ('N102', 'A0020 adds31 independently read curled beta positions per edition in the Summarische article, source154/157/159/160/162/164/168. The current VI varbeta body count becomes163 per edition (132 plus31). All31 added native positions have actual primary and independent views; the earlier132-position scope retains its stated reading limits. Historical census columns remain unchanged.')]:
        old = [r for r in read_tsv('standards/NOTATION.tsv') if r['id'] == ident][0]
        update_row('standards/NOTATION.tsv', 'id', ident, {'basis': old['basis'] + ' C3 Volume VI A0020: ' + suffix})
    append_markdown('knowledge/CHEATSHEET/cases/G031/case.md', '\n\n## A0020: complete article beta occurrence map\n\n' + evidence + '\n\n'
                    'This explicit later step updates the pre-A0020 claim that all51 inherited beta tokens were retained. '
                    'All31 positions in this article were actually reread by two workers and now follow their native curled forms. '
                    'The prior receipt remains an exact certificate of its historical input/output state.\n')
    event('C3-VI-A0020-TRANSACTION', 'root', 'Applied93 exact glyph-token fragments across three files:31 per edition. All31 native positions were independently read by root and vi_glyphs. The whole-file inverse and forward replay pass, every other byte and all superscript atom strings are unchanged, and the per-leaf counterpart maps agree exactly. G031/A0020_applied_receipt.json records each finite map. Current PDFs remain pre-A0020 until the coordinated rebuild.', 'computation or formal certificate')
    print('A0020 applied:31 witnessed glyph tokens per edition;93 fragments; exact inverses pass.')


if __name__ == '__main__':
    main()
