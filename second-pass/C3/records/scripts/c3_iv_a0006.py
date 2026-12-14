#!/usr/bin/env python3
"""Apply the one native-485 Basdahl cell correction, preserving exact bytes elsewhere."""
import copy
import datetime
import hashlib
import json
import re

from c3_records import OUT, active_path, append_tsv, event, read_tsv
from c3_i_notation import inverse_file, forward_file, record_changed

D = OUT / 'knowledge/CHEATSHEET/cases/G028'
RECEIPT = D / 'a0006_receipt.json'
EVIDENCE = OUT / 'reviews/IV/original/s0485_pdf0545_rows_tight.json'
sha = lambda b: hashlib.sha256(b).hexdigest()


def main():
    assert not RECEIPT.exists(), 'A0006 already applied'
    assert not any(r['id'] == 'A0006' for r in read_tsv('PLACES_DONE.tsv'))
    witness = json.loads(EVIDENCE.read_text())
    certificate_path = D / 'final_source_certificate.json'
    certificate_bytes = certificate_path.read_bytes()
    certificate = json.loads(certificate_bytes)
    pre_totals = copy.deepcopy(certificate['edition totals'])
    native = OUT / witness['native image']
    assert sha(native.read_bytes()) == witness['native image SHA-256']
    plans = []
    for selected in witness['exact active source cells']:
        ed = selected['edition']
        rel = selected['file'].removeprefix('repo/')
        before_bytes = active_path(rel).read_bytes()
        assert sha(before_bytes) == selected['SHA-256 before correction']
        before = before_bytes.decode()
        row_before = selected['exact current line']
        cell_before = selected['exact cell before']
        cell_after = selected['exact cell after authorized by root']
        assert before.count(row_before) == 1 and before.count(cell_before) == 1
        offset = before.index(row_before) + row_before.index(cell_before)
        assert before[:offset].count('\n') + 1 == selected['line'] == 51
        after = before[:offset] + cell_after + before[offset + len(cell_before):]
        assert after.count('\r\n') == before.count('\r\n')
        assert after.count('\n') == before.count('\n')
        assert re.findall(r'\\SourceLeaf\{\d+\}', before) == re.findall(r'\\SourceLeaf\{\d+\}', after)
        reason = (r'Native485 Basdahl Postament row is \(8\mid38\mid33.087\), '
                  r'independently read by root and iv_pages. The exact local cell '
                  r'\(22.087\mapsto33.087\) retains both neighbouring columns, '
                  'the edition-specific station words, and every other byte. '
                  'Evidence: G028/IV485-right-ordinal5-iv-figures.png and '
                  'reviews/IV/original/s0485_pdf0545_rows_tight.json.')
        ledger = {'original': 'CHANGES_ORIGINAL.tsv', 'english': 'CHANGES_EN.tsv', 'german': 'CHANGES_DE.tsv'}[ed]
        change = {'volume': 'IV', 'scan page': '485', 'file': rel, 'line': '51',
                  'before': cell_before, 'after': cell_after, 'kind': 'local transcription',
                  'what the scan shows' if ed == 'original' else 'why': reason, 'place': 'A0006'}
        assert inverse_file(after, [change]) == before
        assert forward_file(before, [change]) == after
        prior = next(r for r in certificate['changed file certificates'] if r['edition'] == ed and r['file'] == rel)
        assert prior['final sha256'] == sha(before_bytes)
        all_prior = [r for r in read_tsv(ledger) if r['volume'] == 'IV' and r['file'] == rel]
        notation = [r for r in all_prior if (r.get('what the scan shows') or r.get('why', '')).startswith('C3 IV notation family ')]
        glyph = [r for r in all_prior if r not in notation]
        assert all_prior == glyph + notation
        middle = inverse_file(before, notation) if notation else before
        initial = inverse_file(middle, glyph) if glyph else middle
        assert sha(initial.encode()) == prior['initial sha256']
        replay = forward_file(initial, glyph) if glyph else initial
        assert replay == middle
        replay = forward_file(replay, notation) if notation else replay
        assert replay == before and forward_file(replay, [change]) == after
        plans.append({'edition': ed, 'file': rel, 'ledger': ledger, 'line': 51,
                      'before sha256': sha(before_bytes), 'after sha256': sha(after.encode()),
                      'before row': row_before, 'after row': row_before.replace(cell_before, cell_after),
                      'character offset': offset, 'byte offset': len(before[:offset].encode()),
                      'exact fragment': change, 'inverse recovers pre-A0006 bytes': True,
                      'full ordered inverse recovers initial hash': prior['initial sha256'],
                      'forward recovers final bytes': True, 'line endings unchanged': True,
                      'SourceLeaf sequence unchanged': True, '_after': after})
    for p in plans:
        target = OUT / 'repo' / p['file']
        assert sha(active_path(p['file']).read_bytes()) == p['before sha256']
        target.write_bytes(p['_after'].encode())
        assert sha(target.read_bytes()) == p['after sha256']
        record_changed(p['file'], 'A0006 native485 Basdahl cell22.087 to33.087, exact bounded post-notation correction')
    for p in plans:
        append_tsv(p['ledger'], p['exact fragment'])
    rows = [{k: v for k, v in p.items() if not k.startswith('_')} for p in plans]
    receipt = {'place': 'A0006', 'volume': 'IV', 'source leaf': 485,
               'date UTC': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
               'worker applying exact fragments': 'iv_notation',
               'primary native reader': 'root', 'independent native reader': 'iv_pages',
               'author additional actual native view': 'iv_notation',
               'native image': witness['native image'], 'native image SHA-256': witness['native image SHA-256'],
               'native and historical PDF finding receipt': str(EVIDENCE.relative_to(OUT)),
               'native and historical PDF finding receipt SHA-256': sha(EVIDENCE.read_bytes()),
               'historical original PDF SHA-256': witness['PDF SHA-256'],
               'exact transformation': r'\(22.087\) to \(33.087\) in the Basdahl Postament/pedestal/Sockel row only',
               'files': rows, 'total changed cells': 3, 'exact fragments per edition': 1,
               'pre-A0006 final source certificate SHA-256': sha(certificate_bytes),
               'pre-A0006 edition totals': pre_totals}
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    append_tsv('PLACES_ADDED_BY_RUN.tsv', {'id': 'A0006', 'volume': 'IV', 'scan page': '485',
        'file (under repo/)': 'repo/original-language/volume-IV/sections/abrisse_485.tex', 'line': '51',
        'kind': 'local transcription: numerical table cell',
        'what the note says': r'Root and iv_pages read \(8\mid38\mid33.087\) beside Basdahl Postament; the active source and targets supplied \(22.087\) in the third cell.',
        'note file': 'out/knowledge/CHEATSHEET/cases/G028/case.md'})
    append_tsv('PLACES_DONE.tsv', {'id': 'A0006', 'volume': 'IV', 'scan page': '485',
        'file (under repo/)': 'repo/original-language/volume-IV/sections/abrisse_485.tex', 'line': '51',
        'what the scan shows': r'The direct principal crop shows \(8\mid38\mid33.087\) beside Basdahl Postament: two leading threes, then decimal digits087. Root and iv_pages independently read this exact row; iv_notation additionally opened the same crop and applied only \(22.087\mapsto33.087\). The exact original, English and German cell fragments and whole-file inverse hashes are in G028/a0006_receipt.json.',
        'outcome': 'corrected', 'translations': 'carried into English and German',
        'read by': 'root', 'checked by': 'iv_pages'})
    for p in rows:
        prior = next(r for r in certificate['changed file certificates'] if r['edition'] == p['edition'] and r['file'] == p['file'])
        prior['pre-A0006 final sha256'] = prior['final sha256']
        prior['final sha256'] = p['after sha256']
        prior['exact recorded fragments'] += 1
        prior['post-notation A0006 exact inverse and forward'] = True
        totals = certificate['edition totals'][p['edition']]
        assert totals['exact current C3 fragments'] == 2861
        totals['exact current C3 fragments'] = 2862
        totals['post-notation A0006 numerical cells corrected'] = 1
    certificate['scope'] += ' A0006 is an explicit subsequent phase on only three native485 files; those files alone are reversed through the new cell fragment and their existing phases, then replayed to the final hashes.'
    certificate['transaction order'].append('A0006 exact native485 Basdahl cell22.087 to33.087, one cell per edition')
    certificate['post-notation A0006 certificate'] = {
        'receipt': 'knowledge/CHEATSHEET/cases/G028/a0006_receipt.json',
        'receipt SHA-256': sha(RECEIPT.read_bytes()),
        'previous certificate SHA-256': sha(certificate_bytes),
        'new exact fragments': 3, 'changed-file count unchanged': 616,
        'verified paths': [p['file'] for p in rows],
        'verification': 'Each current file reverses A0006 to its previous final hash, then the actual existing notation and beta phases to its initial hash; ordered forward replay returns current bytes. The two changed digits introduce no prime, raised-sign, beta, macro, SourceLeaf or line-ending difference.'}
    certificate_path.write_text(json.dumps(certificate, ensure_ascii=False, indent=2) + '\n')
    event('A0006', 'iv_notation', 'Applied the root/iv_pages native485 Basdahl reading33.087 to the three exact mathematical cells previously22.087. Three current file hashes, exact fragments, line endings and SourceLeaf anchors were checked; full phased inverse/forward replay for these three files recovers their original admission hashes and final bytes. G028/a0006_receipt.json and final_source_certificate.json bind this explicit post-notation step. No prime-node proof rerun or broader source audit was performed.', 'computation or formal certificate')
    print(json.dumps({'status': 'source stable', 'files': [{k:p[k] for k in ('edition','file','before sha256','after sha256')} for p in rows], 'fragments per edition': 2862}, indent=2))


if __name__ == '__main__':
    main()
