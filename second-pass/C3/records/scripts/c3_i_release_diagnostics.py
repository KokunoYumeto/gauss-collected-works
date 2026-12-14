"""Run the supplied page/part diagnostics on the active Volume I editions only.

Uses check_pages.evaluate(..., only='I') and check_parts.compare_content.
Only Volume I edition trees are read. The prior comparison reports and exception
evidence remain in place. CHECK_PAGES.tsv is updated only for Volume I; all other
volume rows are retained. Actual diagnostic output is appended to the run log.
No diagnostic is automatically accepted as an editorial exception.
"""
import collections
import contextlib
import csv
import datetime
import fcntl
import io
import json
import pathlib
import re
import sys

OUT = pathlib.Path(__file__).resolve().parents[1]
ROOT = OUT.parent
sys.path.insert(0, str(ROOT / 'tools'))
import check_pages
import check_parts


def read_tsv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write_tsv(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def merge_current_page_rows(current):
    path = OUT / 'CHECK_PAGES.tsv'
    with path.open('r+', encoding='utf-8', newline='') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        reader = csv.DictReader(f, delimiter='\t')
        fields = reader.fieldnames
        assert fields == ['volume', 'edition', 'scan page', 'kind', 'text', 'exception']
        previous = list(reader)
        other = [r for r in previous if r['volume'] != 'I']
        previous_i = [r for r in previous if r['volume'] == 'I']
        fresh_i = [dict(zip(fields, r)) for r in current]
        assert all(r['volume'] == 'I' for r in fresh_i)
        print('Previous Volume I CHECK_PAGES rows:', json.dumps(previous_i, ensure_ascii=False))
        if previous_i != fresh_i:
            merged = other + fresh_i
            assert [r for r in merged if r['volume'] != 'I'] == other
            f.seek(0)
            f.truncate()
            writer = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\n')
            writer.writeheader()
            writer.writerows(merged)
            f.flush()
        print('Other-volume CHECK_PAGES rows preserved:', len(other))


def raw_formulas(text):
    result = collections.defaultdict(list)
    for m in check_parts.MATH.finditer(text):
        key = check_parts.drop_words(check_parts.unwrap(re.sub(r'\s+', '', m.group(0))))
        result[key].append(m.group(0))
    return result


def run():
    print('Volume I release diagnostics:', datetime.datetime.now(datetime.timezone.utc).isoformat())
    print('The supplied tools parse source files; their page counts confer no visual reading credit.')
    rows, left, parsed = check_pages.evaluate(ROOT, OUT, only='I')
    assert all(r[0] == 'I' for r in rows)
    assert all(volume == 'I' for volume, edition in parsed)
    page_report = OUT / 'analysis' / 'c3_CHECK_PAGES_I.tsv'
    check_pages.write_report(page_report, rows, left, parsed)
    for row in rows:
        print('PAGE CHECK:', json.dumps(row, ensure_ascii=False))
    merge_current_page_rows(rows)

    # overlay() enumerates paths; reading_order() opens only the given I folder.
    all_files = check_pages.overlay(ROOT, OUT)
    folders = {ed: folder for (volume, ed), folder in check_pages.editions(ROOT, OUT).items()
               if volume == 'I'}
    assert folders == {
        'original': 'original-language/volume-I',
        'english': 'translations/volume_I/english',
        'german': 'translations/volume_I/german',
    }, folders
    pages = {}
    for ed, folder in folders.items():
        files = {key: value for key, value in all_files.items() if key.startswith(folder + '/')}
        body, unreached = check_pages.reading_order(files, folder)
        pages[ed] = check_pages.cut_pages(body)
        print('Active', ed, 'parsed pages:', len(pages[ed]), 'unreached marker files:', unreached)

    marked = collections.defaultdict(list)
    for row in read_tsv(ROOT / 'records' / 'PLACES_C3.tsv'):
        if row['volume'] == 'I' and 'translation comparison flag' in row['kind']:
            ed = 'english' if '(English)' in row['kind'] else 'german'
            marked[(ed, int(row['scan page']))].append(row['id'])
    done = {r['id']: r for r in read_tsv(OUT / 'PLACES_DONE.tsv')}
    deltas = []
    for ed in ('english', 'german'):
        old_path = OUT / ('REPORT_' + ed + '_I.tsv')
        old = {r['part']: r for r in read_tsv(old_path)}
        result_rows = []
        mismatches = 0
        for page, source in pages['original'].items():
            part = 'page ' + str(page)
            target = pages[ed].get(page)
            if target is None:
                result, detail = 'NO TRANSLATION', ''
                bad = [('missing-page', '')]
            else:
                bad = check_parts.compare_content(source, target)
                result = 'OK' if not bad else '; '.join(x[0] for x in bad)
                detail = ' | '.join(x[1] for x in bad)
            previous = old.get(part)
            ids = marked.get((ed, page), [])
            relation = ('same stored diagnostic text' if previous and
                        previous['result'] == result and previous['detail'] == detail else
                        'changed stored diagnostic text' if previous and previous['result'] != 'OK' else
                        'new diagnostic' if bad else 'now matches')
            note = relation + ('; marked places: ' + ','.join(ids) if ids else '')
            result_rows.append({'part': part, 'result': result, 'detail': detail, 'note': note})
            if not bad:
                continue
            mismatches += 1
            fs = check_parts.formulas(source)
            ft = check_parts.formulas(target or '')
            source_raw, target_raw = raw_formulas(source), raw_formulas(target or '')
            gone, new = fs - ft, ft - fs
            entry = {
                'volume': 'I', 'edition': ed, 'scan_page': page,
                'kinds': [kind for kind, text in bad],
                'diagnostic_relation': relation,
                'previous_report_row': previous,
                'marked_places': ids,
                'recorded_outcomes': {pid: done.get(pid, {}).get('outcome') for pid in ids},
                'source_only': dict(gone), 'translation_only': dict(new),
                'source_raw_forms': {key: source_raw[key] for key in gone},
                'translation_raw_forms': {key: target_raw[key] for key in new},
                'details': bad,
            }
            deltas.append(entry)
            print('PART CHECK:', ed, json.dumps(result_rows[-1], ensure_ascii=False))
            print('FULL FORMULA DELTA:', json.dumps(entry, ensure_ascii=False))
        for page in pages[ed]:
            if page not in pages['original']:
                mismatches += 1
                row = {'part': 'page ' + str(page), 'result': 'ONLY IN THE TRANSLATION',
                       'detail': '', 'note': 'Requires examination'}
                result_rows.append(row)
                print('PART CHECK:', ed, json.dumps(row, ensure_ascii=False))
        report = OUT / 'analysis' / ('c3_REPORT_' + ed + '_I.tsv')
        write_tsv(report, ['part', 'result', 'detail', 'note'], result_rows)
        print(ed, len(pages['original']), 'source pages;', mismatches, 'comparisons to examine; report:', report)
    (OUT / 'analysis' / 'c3_I_math_deltas.json').write_text(
        json.dumps(deltas, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('The diagnostic relation compares report strings only; it does not adjudicate any finding.')


if __name__ == '__main__':
    (OUT / 'analysis').mkdir(parents=True, exist_ok=True)
    log = OUT / 'analysis' / 'c3_I_release_checks.txt'
    captured = io.StringIO()
    try:
        with contextlib.redirect_stdout(captured):
            run()
    finally:
        output = captured.getvalue()
        with log.open('a', encoding='utf-8') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.write(output)
        if '--quiet' in sys.argv:
            for line in output.splitlines():
                if line.startswith(('Volume I release diagnostics:', 'pages read:',
                                    'defects without an exception:', 'Other-volume',
                                    'Active ', 'english ', 'german ')):
                    print(line)
        else:
            print(output, end='')
