"""Register the sixteen reviewed Volume VI parts, all as new records.

Prepared for root to execute only after all WORDS, RENDERED and COVERAGE evidence
is complete. Reads live final metadata and BUILD ranges; then runs the supplied
part/global/place gates. Importing this module performs no registration.
"""
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import fitz
import c3_records as records
from c4_hexagon_volume_VI_metadata import PARTS

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'out'
records.WHO = 'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pdf_utc(value):
    match = re.fullmatch(r"D:(\d{14})([+-])(\d{2})'?(\d{2})'?", value)
    if not match:
        raise ValueError('Unrecognized PDF date: ' + value)
    clock, sign, hours, minutes = match.groups()
    offset = datetime.timedelta(hours=int(hours), minutes=int(minutes))
    if sign == '-':
        offset = -offset
    return datetime.datetime.strptime(clock, '%Y%m%d%H%M%S').replace(
        tzinfo=datetime.timezone(offset)).astimezone(datetime.timezone.utc).isoformat()


def main():
    rows = []
    assert (OUT/'hexagon/COVERAGE_VI.tsv').is_file()
    for number in range(1, 17):
        part = f'VI.{number}'
        folder = OUT/'hexagon'/part
        for required in ['BUILD.json', 'WORDS.tsv', 'RENDERED.tsv', 'HEXAGON_METADATA.json']:
            assert (folder/required).is_file(), (part, required)
        build = json.loads((folder/'BUILD.json').read_text())
        meta = json.loads((folder/'HEXAGON_METADATA.json').read_text())
        pdf = folder/(part+'.pdf')
        actual_hash = sha(pdf)
        assert actual_hash == build['PDF_sha256']
        doc = fitz.open(pdf)
        assert meta['arxivId'] is None, (part, 'Volume VI parts are all new records')
        assert doc.metadata['title'] == meta['title'], (part, 'PDF/metadata title mismatch')
        assert len(doc) == build['pages'] and pdf.stat().st_size == build['PDF_bytes']
        with (folder/'RENDERED.tsv').open(newline='') as stream:
            rendered = list(csv.DictReader(stream, delimiter='\t'))
        reviewed = {int(row['pdf_page']) for row in rendered}
        required_pages = {1, *range(build['contents_PDF_pages'][0], build['contents_PDF_pages'][1]+1)}
        required_pages.update(value[0] for value in build['language_PDF_pages'].values())
        assert required_pages <= reviewed, (part, required_pages-reviewed)
        with (folder/'WORDS.tsv').open(newline='') as stream:
            word_rows = list(csv.DictReader(stream, delimiter='\t'))
        assert len(word_rows) == 3
        ranges = {language: f'{bounds[0]}–{bounds[1]}' for language, bounds in build['language_PDF_pages'].items()}
        rows.append({
            'part':part, 'volume':'VI', 'number':str(number), 'of':'16',
            'record':'new record',
            'title':meta['title'], 'works':PARTS[number]['scope'],
            'original_pdf_pages':ranges['original'], 'english_pdf_pages':ranges['english'],
            'german_pdf_pages':ranges['german'], 'pdf_pages':str(len(doc)),
            'pdf_bytes':str(pdf.stat().st_size), 'pdf_sha256':actual_hash,
            'built_utc':pdf_utc(doc.metadata['creationDate']),
            'checked_by':'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker root; vi_english (words and complete coverage); vi_german (metadata and assigned renders); restore (build and assigned renders)'
        })
        doc.close()
    with (OUT/'hexagon/PARTS.tsv').open(newline='') as stream:
        existing = list(csv.DictReader(stream, delimiter='\t'))
    old = [row for row in existing if row['volume']=='VI']
    if old:
        assert old == rows, 'Existing VI registration differs'
    else:
        records.append_tsv('hexagon/PARTS.tsv', rows)
    results=[]
    commands = [['python','tools/check_hexagon_parts.py','.','out','--part',f'VI.{n}'] for n in range(1,17)]
    commands.extend([['python','tools/check_hexagon_parts.py','.','out'],
                     ['python','tools/check_places.py','.','out','--volume','VI']])
    for command in commands:
        run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        results.append({'command':command,'returncode':run.returncode,'stdout':run.stdout,'stderr':run.stderr})
    result={'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'part_count':16,'PDF_pages':sum(int(row['pdf_pages']) for row in rows),
            'PDF_bytes':sum(int(row['pdf_bytes']) for row in rows),
            'coverage_sha256':sha(OUT/'hexagon/COVERAGE_VI.tsv'),'gates':results}
    (OUT/'analysis/C4_VI_hexagon_gates.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    for item in results:
        print(' '.join(item['command'])+'\n'+item['stdout'].strip())
    assert all(item['returncode']==0 and f'part VI.{n} passes' in item['stdout']
               for n, item in enumerate(results[:16], 1))
    assert results[-1]['returncode']==0 and 'complete (places, volume VI)' in results[-1]['stdout']
    print(json.dumps({key:value for key,value in result.items() if key!='gates'}))


if __name__ == '__main__':
    main()
