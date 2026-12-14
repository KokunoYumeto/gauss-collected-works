#!/usr/bin/env python3
"""Refresh the current README and the required outgoing checkpoint message."""
import argparse
import collections
import csv
import re
from datetime import datetime, timezone

from c3_records import ROOT, OUT


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--number', required=True)
    ap.add_argument('--state', required=True)
    ap.add_argument('--delta-file', help='Actual findings since the preceding checkpoint; required after01')
    args = ap.parse_args()
    if int(args.number) > 1 and not args.delta_file:
        raise ValueError('Provide the actual since-previous-checkpoint findings file')
    stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
    done = rows(OUT / 'PLACES_DONE.tsv')
    outcomes = collections.Counter(r['outcome'] for r in done)
    changes = {name: sum(bool(r.get('place')) for r in rows(OUT / ('CHANGES_' + name + '.tsv')))
               for name in ('ORIGINAL', 'EN', 'DE')}
    total = len(rows(ROOT / 'records/PLACES_C3.tsv')) + len(rows(OUT / 'PLACES_ADDED_BY_RUN.tsv'))
    checked = sum(bool(r['checked by']) for r in done)
    progress = rows(OUT / 'PROGRESS_C3.tsv')
    released = ', '.join(r['volume'] for r in progress) or 'none yet'
    per_volume = {}
    for label in ('ORIGINAL', 'EN', 'DE'):
        for r in rows(OUT / ('CHANGES_' + label + '.tsv')):
            if r.get('place'):
                per_volume.setdefault(r['volume'], collections.Counter())[label] += 1
    name = 'GAUSS_STANDARD_CHECK_C3_checkpoint_' + args.number
    lines = [
        '# GAUSS_STANDARD_CHECK_C3 — current continuation',
        '', f'Snapshot for **{name}**, {stamp}.', '', args.state, '',
        f'The run has {len(done)} individual place records of {total} listed and added places; '
        f'{checked} rows currently name an independent checker. Volumes released by their actual '
        f'finish checks: {released}. A later volume opens only after the preceding volume is released.',
        '', '| Recorded outcome | Rows |', '|---|---:|',
        *[f'| {key} | {value} |' for key, value in sorted(outcomes.items())],
        '', '| C3 change ledger | Actual recorded change rows |', '|---|---:|',
        *[f'| {key} | {value} |' for key, value in changes.items()],
        '', 'The change-row counts are counts of exact recorded fragments. Glyph-occurrence counts '
        'are stated separately in `NOTATION_APPLIED.tsv` and the case receipts. Shared repairs are '
        'recorded once under their primary place id; paired flags state the resulting reading and '
        'refer to that prior repair.',
        '', '## Restoring this state', '',
        'Restore the five attached input ZIPs, then overlay the newest C3 checkpoint. The package '
        'contains every current edition TeX and build input at its effective `out/` path, including '
        'inherited sources, under C3 Telegram001. Other unchanged C2 analytical inputs '
        'remain supplied by `GAUSS_STANDARD_CHECK_C2_edition_files.zip`; input integrity and all '
        'downloaded scan addresses and hashes are recorded in `OPEN_DECISIONS.md`.',
        '', 'Resolve an edition input from `out/repo/` first and `repo/` otherwise. '
        '`scripts/c3_tex_env.py` recreates the local XeLaTeX configuration from the installed '
        'format sources. `scripts/c3_build.py` stages and builds only its explicitly selected volume. '
        '`scripts/c3_checkpoint.py` streams the C3 overlay into ZIP parts below 95 MiB.',
        '', 'The new place records, exact source and target changes, independent checks, '
        'witness comparisons, scripts, and cases indexed in `knowledge/CHEATSHEET/INDEX.md` '
        'document this continuation. '
        '`PAGE_RECORD.tsv` retains the earlier whole-page readings; C3’s targeted checks add '
        'no whole-page credit. `CHECK_EVENTS.tsv` remains an append-only history.',
        '', '## Telegram intake', '',
        'The C3 Telegram folder was empty at the start. Message001 was received and read in full '
        'at 21:09 UTC on13 December2026. Its complete-source and working-note retention rule and '
        'its exclusion of repeated page images and obsolete build copies apply from checkpoint07. '
        'The message and exact decision are in `incoming/C3_001/` and `OPEN_DECISIONS.md`.',
        '', '## Current findings', '',
        'The scan-87/88 translation boundaries were moved after the roots printed wholly on '
        'scan 87. The scan-read looped beta forms, the four-dot sequence on scan 390, inherited '
        'source punctuation, and the nine bounded bare-radical counterparts are carried into '
        'the targets with exact local records. Six XeLaTeX node comparisons prove the actual '
        'bare-radical wrapper mappings; 21 node comparisons cover the prime and superscript '
        'mappings. Grey witnesses supply the clearer seven-prime and raised-zero/ring readings.',
        '', r'A0001 preserves the printed first exponent \(n\) and later \(mn\) on scan 64. '
        r'The same-page example gives \(n=4\), \(AB=54\), and modulus \(73\). Direct multiplication '
        r'gives \(54^4\equiv16\pmod{73}\), and the complete power list first reaches '
        r'\(1\) at exponent \(36\). Both readers checked the print and this concrete discrepancy.',
        '', '## Retained C2 documentation', '',
        'The following is the received C2 README, retained as its historical record. The current '
        'C3 state and checkpoint rule are stated above.', '',
    ]
    block = '<!-- C3_CURRENT_START -->\n' + '\n'.join(lines) + '\n<!-- C3_CURRENT_END -->\n'
    if args.delta_file:
        delta = (ROOT / args.delta_file).read_text().strip()
        block = block.replace('## Retained C2 documentation',
                              '## Findings since the preceding checkpoint\n\n'+delta+'\n\n## Retained C2 documentation')
    path = OUT / 'README.md'
    old = path.read_text()
    if '<!-- C3_CURRENT_START -->' in old:
        new = re.sub(r'<!-- C3_CURRENT_START -->.*?<!-- C3_CURRENT_END -->\n', lambda _: block,
                     old, count=1, flags=re.S)
    else:
        new = block + '\n' + old
    path.write_text(new)
    message = [
        '# ' + name + ' — outgoing message', '', stamp, '',
        'Incoming message incorporated:001, received21:09 UTC on13 December2026. Checkpoint07 '
        'implements its complete current-source/working-note rule and excludes repeated page '
        'renders and obsolete build copies. The exact interpretation and intake are recorded '
        'in `OPEN_DECISIONS.md`.', '', args.state, '',
        f'Current place records: {len(done)}/{total}; independent-check fields populated: {checked}. '
        f'Exact C3 change rows: original {changes["ORIGINAL"]}, English {changes["EN"]}, '
        f'German {changes["DE"]}. Volumes released by actual finish checks: {released}.', '',
        'Hexagon volume changes (exact C3 fragment rows, original / English / German):', '',
        *[f'- {v}: {cs["ORIGINAL"]} / {cs["EN"]} / {cs["DE"]}.'
          for v,cs in per_volume.items() if v in {'I','II','III','IV','VI','VIII','IX'}], '',
        'Errors and exact tests since the preceding input package:', '',
        '- Misplaced scan-88 markers in both targets: native scan 87 contains the complete '
        'eleven-number root list; scan 88 begins with the continued word and nonresidue clause. '
        'P0846 records the shared repair; its paired flags record the resulting boundary.',
        '- Printed curly-beta forms were encoded with the ordinary beta at the individually '
        'listed corrected passages. Each repaired scope has native crops and a second reader; '
        'G017’s actual font render verifies the selected variant glyph.',
        '- Four dots and previously settled source punctuation on scan 390 had not reached '
        'both targets. P0857 records their exact propagation, with the inherited doubt retained.',
        '- The canonical bare-radical macro had not reached the nine selected counterparts '
        'on scans 127, 152 and 477. The target changes use the same source radicands. G018 '
        'records the exact node mapping and unchanged widths, heights and depths.',
        r'- A0001/C3-I64-AB: the first printed exponent fails the same-page example: '
        r'\(54^4\equiv16\pmod{73}\). The print is retained; the later \(mn=36\) agrees '
        'with the exhaustive modular-power calculation. This is a concrete refutation of '
        'the first statement for that example; no repaired general theorem is proposed.', '',
        'The supplied scan files, grey mapping, and local font files currently suffice. No '
        'additional source is requested at this checkpoint. Work continues from the recorded state.',
    ]
    if args.delta_file:
        marker = message.index('Errors and exact tests since the preceding input package:')
        message = message[:marker] + ['Findings since the preceding checkpoint:', '',
            (ROOT / args.delta_file).read_text().strip(), '',
            'Source requests and open items remain in OPEN_DECISIONS.md. Work continues from the recorded state.']
    (OUT / (name + '_out.md')).write_text('\n'.join(message) + '\n')
    print(name, stamp, len(done), dict(outcomes), changes)


if __name__ == '__main__':
    main()
