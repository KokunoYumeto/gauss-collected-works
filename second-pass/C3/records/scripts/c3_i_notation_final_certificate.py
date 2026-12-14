#!/usr/bin/env python3
"""Reconcile Volume I notation hashes with subsequent exact C3 glyph edits.

This program reads edition files only. By default it prints the measured result.
--record appends the certificate to G016 and the required check-event ledger.
No source snapshots or extra result register are created.
"""
import argparse
import collections
import datetime
import hashlib
import json
import re
import zipfile

import c3_i_notation as notation
from c3_records import append_markdown, event


def sha(data):
    return hashlib.sha256(data).hexdigest()


def certify():
    case = notation.OUT / 'knowledge/CHEATSHEET/cases/G016/case.md'
    historical = case.read_text(encoding='utf-8').split(
        '## Applied-file receipt and final inventory', 1)[1]
    historical = historical.split('\n## ', 1)[0]
    recorded_pairs = {}
    for line in historical.splitlines():
        fields = [s.strip() for s in line.strip('|').split('|')]
        if len(fields) == 5 and re.fullmatch('[0-9a-f]{64}', fields[1]):
            recorded_pairs[fields[0]] = (fields[1], fields[2])

    family_ids = {row[0] for row in notation.IDS.values()}

    def owned(row):
        return row.get('place') in family_ids and row.get('kind') == 'notation'

    receipts, counts = [], collections.Counter()
    notation_counts, later_counts = collections.Counter(), collections.Counter()
    oldzip = notation.ROOT.parent / 'upload/GAUSS_STANDARD_CHECK_C2_edition_files.zip'
    with zipfile.ZipFile(oldzip) as archive:
        members = set(archive.namelist())
        for edition, (_, _, ledger) in notation.EDITIONS.items():
            rows = notation.read_tsv(ledger)
            files = sorted({r['file'] for r in rows if owned(r)})
            for rel in files:
                indexed = [(i, r) for i, r in enumerate(rows)
                           if r.get('place') and r['file'].removeprefix('repo/') == rel]
                positions = [i for i, r in indexed if owned(r)]
                first, last = min(positions), max(positions)
                interleaved = [r for i, r in indexed if first < i < last and not owned(r)]
                if interleaved:
                    raise ValueError('Other edits interleaved with notation: ' + rel)
                before_rows = [r for i, r in indexed if i < first]
                notation_rows = [r for _, r in indexed if owned(r)]
                after_rows = [r for i, r in indexed if i > last]
                current = notation.read_source(notation.active_path(rel))

                # The appended later rows are inverted first, in their actual ledger order.
                after_notation = notation.inverse_file(current, after_rows)
                preimage = notation.inverse_file(after_notation, notation_rows)
                replayed_notation = notation.forward_file(preimage, notation_rows)
                if replayed_notation != after_notation:
                    raise ValueError('Notation forward reconstruction failed: ' + rel)
                if notation.forward_file(replayed_notation, after_rows) != current:
                    raise ValueError('Final forward reconstruction failed: ' + rel)

                pre_hash = sha(preimage.encode('utf-8'))
                notation_hash = sha(after_notation.encode('utf-8'))
                final_hash = sha(current.encode('utf-8'))
                if recorded_pairs.get(rel) != (pre_hash, notation_hash):
                    raise ValueError('Recovered stages differ from historical hash receipt: ' + rel)

                # An independent forward route starts from the actual supplied input bytes.
                member = 'out/repo/' + rel
                reference = (archive.read(member).decode('utf-8') if member in members
                             else notation.read_source(notation.ROOT / 'repo' / rel))
                modes = [mode for mode in ('keep', 'lf')
                         if notation.prior_c3_reference(reference, before_rows, mode) == preimage]
                if not modes:
                    raise ValueError('Preimage differs from supplied input and prior C3 rows: ' + rel)
                anchors = [[m.group() for m in notation.LEAF.finditer(stage)]
                           for stage in (reference, preimage, after_notation, current)]
                if not all(sequence == anchors[0] for sequence in anchors[1:]):
                    raise ValueError('SourceLeaf token sequence changed: ' + rel)
                origin = ('supplied input' if preimage == reference
                          else 'input plus prior recorded C3 changes')
                counts[origin] += 1
                counts[edition] += 1
                if after_rows:
                    counts['files with subsequent exact edits'] += 1
                notation_counts[edition] += len(notation_rows)
                later_counts[edition] += len(after_rows)
                later_places = collections.Counter(r['place'] for r in after_rows)
                receipts.append({
                    'file': rel, 'before': pre_hash, 'after_notation': notation_hash,
                    'final': final_hash, 'basis': origin,
                    'newlines': 'input newline bytes' if 'keep' in modes else 'earlier LF transport',
                    'later_rows': dict(later_places),
                })

    if set(recorded_pairs) != {r['file'] for r in receipts}:
        raise ValueError('Historical and final receipt file sets differ')
    residual = collections.Counter()
    for edition in notation.EDITIONS:
        inherited = None
        for rel in notation.input_files(edition):
            found, inherited = notation.candidates(
                notation.read_source(notation.active_path(rel)), inherited)
            residual.update((edition, item['family']) for item in found)
    expected_residual = {(edition, 'ring-retained'): 18 for edition in notation.EDITIONS}
    if dict(residual) != expected_residual:
        raise ValueError('Unexpected final active-input residual: ' + repr(dict(residual)))
    # Confirm that files remained fixed throughout this read-only reconstruction.
    for receipt in receipts:
        if sha(notation.active_path(receipt['file']).read_bytes()) != receipt['final']:
            raise ValueError('File changed while certification was running: ' + receipt['file'])
    pdfs = {}
    for edition in notation.EDITIONS:
        path = notation.OUT / f'builds/I/{edition}/I_{edition}.pdf'
        pdfs[edition] = sha(path.read_bytes())
    return {
        'date': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
        'counts': dict(counts), 'notation fragments': dict(notation_counts),
        'subsequent exact fragments': dict(later_counts),
        'residual': {edition: {family: count for (ed, family), count in residual.items()
                               if ed == edition} for edition in notation.EDITIONS},
        'PDF SHA-256': pdfs, 'files': receipts,
    }


def record(result):
    heading = '## Final source hashes after subsequent exact C3 glyph edits'
    case = 'knowledge/CHEATSHEET/cases/G016/case.md'
    if heading in (notation.OUT / case).read_text(encoding='utf-8'):
        raise ValueError('Final certificate is already recorded; no duplicate appended')
    c = result['counts']
    lines = ['', '', heading, '',
             f'Recorded {result["date"]} by `i_notation`, using '
             '`out/scripts/c3_i_notation_final_certificate.py --record`. '
             'The preceding receipt remains the historical result at completion of the notation operation.', '',
             f'The current {len(result["files"])} notation-edited files all passed exact chronological '
             'inverse and forward reconstruction. The program first reversed each subsequent '
             'non-notation C3 row, then reversed the notation rows. Replaying both stages in '
             'their recorded order reproduced every current byte. Recovered preimage and '
             'after-notation hashes also matched every pair in the preceding historical receipt.', '',
             f'An independent reconstruction from the supplied C2 inputs and the C3 rows preceding '
             f'notation gave {c.get("supplied input", 0)} exact supplied-input preimages and '
             f'{c.get("input plus prior recorded C3 changes", 0)} preimages containing prior C3 edits. '
             'The full SourceLeaf token sequences agree across supplied input, recovered preimage, '
             'after-notation stage and final current source. No source file or newline convention '
             'was changed by this certificate.', '',
             f'Actual notation-fragment counts are `{result["notation fragments"]}`. '
             f'Subsequent exact-fragment counts are `{result["subsequent exact fragments"]}`, '
             f'affecting {c.get("files with subsequent exact edits", 0)} files. '
             'The subsequent rows are the local scan-458 and scan-457 beta corrections '
             'under P0877 and P0876; their precise fragments remain in the edition change ledgers.', '',
             f'The refreshed active-input residual inventory is `{result["residual"]}`. '
             'It finds zero literal math-prime runs, zero unbraced explicit primes, zero '
             'unbraced raised zeros and zero unbraced rings. Each edition has eighteen '
             'canonical braced ring forms. This certificate adds no new visual reading.', '',
             'The per-file table below gives the historical preimage, the recovered immediately '
             'after-notation stage, and the final current source. Subsequent-row counts are '
             'listed by their actual place IDs; “none” means zero such rows.', '',
             '| File | Before notation SHA-256 | After notation SHA-256 | Final source SHA-256 | Subsequent rows |',
             '|---|---|---|---|---|']
    for row in result['files']:
        later = ', '.join(f'{place}: {count}' for place, count in row['later_rows'].items()) or 'none'
        lines.append('| ' + ' | '.join((row['file'], row['before'], row['after_notation'], row['final'], later)) + ' |')
    lines += ['', '### PDF hashes present at this final source certificate', '',
              'These hashes identify the final build artifacts accompanying the source receipt. '
              'Rendered-band findings retain their exact scope in the edition review receipts.', '',
              '| Edition | PDF SHA-256 |', '|---|---|']
    for edition, digest in result['PDF SHA-256'].items():
        lines.append(f'| {edition} | `{digest}` |')
    lines += ['', 'All source files were rehashed at the end of the computation and remained '
              'identical to the final hashes above. No source snapshot copies were made.', '']
    append_markdown(case, '\n'.join(lines))
    event('C3-I-NOTATION-FINAL-HASH-RECEIPT', 'i_notation',
          f'Final chronological certificate: all{len(result["files"])} files pass exact inverse '
          'and forward replay after reversing subsequent P0877/P0876 glyph rows; all recovered '
          'preimage/after-notation hashes match the historical G016 receipt. '
          f'Actual preimage counts {result["counts"]}; actual later fragments '
          f'{result["subsequent exact fragments"]}; SourceLeaf sequences preserved; '
          f'actual residual {result["residual"]}. Final source hashes and current PDF hashes '
          'are in G016. No source edits or added visual-reading credit.',
          'computation or formal certificate')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    measured = certify()
    if args.record:
        record(measured)
    print(json.dumps({key: value for key, value in measured.items() if key != 'files'}, indent=2))
