"""Reconcile the complete current Volume I formula residuals, without edits.

This compares signature Counters produced by the supplied check_parts.py.  It
does not convert a diagnostic into an editorial exception.  The native-reading
decisions remain in PLACES_DONE.tsv and REPORT_EXCEPTIONS.md.  Existing proof
G016 supplies the prime encodings; the bounded beta changes below have their own
recorded readings and independent checks.
"""
import collections
import csv
import datetime
import fcntl
import json
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parents[1]
ROOT = OUT.parent
sys.path.insert(0, str(ROOT / 'tools'))
import check_pages
import check_parts
import c3_i_notation

FOLDERS = {
    'original': 'original-language/volume-I',
    'english': 'translations/volume_I/english',
    'german': 'translations/volume_I/german',
}
BETA_PRIMARY = {
    424: 'P0862', 435: 'P0868', 437: 'P0869', 438: 'P0870',
    455: 'P0874', 456: 'P0875', 457: 'P0876',
}


def read_tsv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def read_pages(active):
    result = {}
    all_files = check_pages.overlay(ROOT, OUT) if active else None
    for ed, folder in FOLDERS.items():
        if active:
            files = {k: v for k, v in all_files.items() if k.startswith(folder + '/')}
        else:
            files = {p.relative_to(ROOT / 'repo').as_posix(): p
                     for p in (ROOT / 'repo' / folder).rglob('*.tex')}
        body, unreached = check_pages.reading_order(files, folder)
        assert not unreached, (active, ed, unreached)
        result[ed] = check_pages.cut_pages(body)
    return result


def map_counter(counter, page):
    mapped = collections.Counter()
    mappings = []
    for before, count in counter.items():
        # These are checker signatures, not compilable edition content.  The
        # wrapper lets the actual notation selector trace its exact rewrite.
        raw = '\\SourceLeaf{' + str(page) + '}\n$' + before + '$'
        edits, lastpage = c3_i_notation.candidates(raw, page)
        assert lastpage == page
        for edit in reversed(edits):
            raw = raw[:edit['start']] + edit['new'] + raw[edit['end']:]
        beta_count = raw.count(r'\beta') if page in BETA_PRIMARY else 0
        if beta_count:
            raw = raw.replace(r'\beta', r'\varbeta')
        formulas = check_parts.formulas(raw)
        assert sum(formulas.values()) == 1, (before, raw, formulas)
        after = next(iter(formulas))
        mapped[after] += count
        if before != after:
            mappings.append({
                'before_signature': before, 'after_signature': after,
                'multiplicity': count,
                'notation_steps': [{k: e[k] for k in ('old', 'new', 'family')}
                                   for e in edits if e['old'] != e['new']],
                'beta_glyph_steps': beta_count,
                'beta_primary_place': BETA_PRIMARY.get(page) if beta_count else None,
            })
    return dict(mapped), mappings


def main():
    base = read_pages(False)
    active = read_pages(True)
    deltas = json.loads((OUT / 'analysis/c3_I_math_deltas.json').read_text())
    done = {r['id']: r for r in read_tsv(OUT / 'PLACES_DONE.tsv')}
    unchanged = changed = 0
    unmapped = []
    rows = []
    for delta in deltas:
        ed, page = delta['edition'], delta['scan_page']
        assert delta['volume'] == 'I' and ed in ('english', 'german')
        assert delta['marked_places'], (ed, page, 'unmarked diagnostic')
        current_source = check_parts.formulas(active['original'][page])
        current_target = check_parts.formulas(active[ed][page])
        assert dict(current_source - current_target) == delta['source_only']
        assert dict(current_target - current_source) == delta['translation_only']
        fs = check_parts.formulas(base['original'][page])
        ft = check_parts.formulas(base[ed][page])
        source_before, target_before = fs - ft, ft - fs
        identity = (dict(source_before) == delta['source_only'] and
                    dict(target_before) == delta['translation_only'])
        if identity:
            source_mapped, target_mapped = dict(source_before), dict(target_before)
            source_map, target_map = [], []
            unchanged += 1
        else:
            source_mapped, source_map = map_counter(source_before, page)
            target_mapped, target_map = map_counter(target_before, page)
            changed += 1
        match = (source_mapped == delta['source_only'] and
                 target_mapped == delta['translation_only'])
        if not match:
            unmapped.append((ed, page))
        rows.append({
            'edition': ed, 'scan_page': page, 'marked_places': delta['marked_places'],
            'current_outcomes': {pid: done[pid]['outcome'] for pid in delta['marked_places']},
            'relation': 'identity of full residual Counters' if identity else 'exact recorded rewrite',
            'source_before': dict(source_before), 'target_before': dict(target_before),
            'source_current': delta['source_only'], 'target_current': delta['translation_only'],
            'source_signature_mapping': source_map, 'target_signature_mapping': target_map,
            'matches_exactly': match,
        })
    resolved = {}
    for ed in ('english', 'german'):
        old = {r['part']: r for r in read_tsv(OUT / ('REPORT_' + ed + '_I.tsv'))}
        current = {r['part']: r for r in read_tsv(OUT / 'analysis' / ('c3_REPORT_' + ed + '_I.tsv'))}
        resolved[ed] = [part for part in old
                        if old[part]['result'] != 'OK' and current[part]['result'] == 'OK']
        assert all(current[p]['result'] != 'OK' or old[p]['result'] == 'OK'
                   for p in old if p not in resolved[ed])
    report = {
        'date': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'scope': 'Volume I only; current formula residuals; no edition mutations',
        'active_parsed_page_counts': {ed: len(pages) for ed, pages in active.items()},
        'base_parsed_page_counts': {ed: len(pages) for ed, pages in base.items()},
        'meaning_of_base': 'repo/ before the existing out/repo overlay; old reports are separately retained',
        'comparison_count': len(rows), 'identical_complete_counters': unchanged,
        'exactly_mapped_complete_counters': changed, 'unmapped': unmapped,
        'now_matching_old_report_pages': resolved,
        'notation_evidence': 'knowledge/CHEATSHEET/cases/G016/case.md and scripts/c3_i_notation.py',
        'native_reading_evidence': 'PLACES_DONE.tsv and REPORT_EXCEPTIONS.md, at each listed place',
        'diagnostic_limit': 'Counters retain the supplied checker word/whitespace projection. Actual TeX spans remain in c3_I_math_deltas.json. This audit gives no new visual reading credit and creates no new exception.',
        'comparisons': rows,
    }
    (OUT / 'analysis/c3_I_residual_reconciliation.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = [
        'Volume I full residual reconciliation: ' + report['date'],
        f'Current residual comparisons: {len(rows)}; unchanged full Counters: {unchanged}; exactly mapped full Counters: {changed}; unmapped: {len(unmapped)}.',
        'Actual active formula Counters equal the saved current diagnostic data for every residual.',
        'Now matching old flagged pages: ' + json.dumps(resolved),
    ]
    for row in rows:
        if row['relation'] == 'exact recorded rewrite':
            lines.append(json.dumps({k: row[k] for k in (
                'edition', 'scan_page', 'marked_places', 'source_signature_mapping',
                'target_signature_mapping', 'matches_exactly')}, ensure_ascii=False))
    lines.append('No source/target edition text, old report, or exception prose was modified by this audit.')
    output = '\n'.join(lines) + '\n'
    for name in ('c3_I_residual_reconciliation.txt', 'c3_I_release_checks.txt'):
        with (OUT / 'analysis' / name).open('a', encoding='utf-8') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.write(output)
    print('\n'.join(lines[:4]))
    assert not unmapped, unmapped


if __name__ == '__main__':
    main()
