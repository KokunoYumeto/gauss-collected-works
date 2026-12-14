#!/usr/bin/env python3
"""Apply the witnessed last digit in the leaf16 mean-longitude cell."""
from pathlib import Path
import hashlib
import json
import re
from c3_records import OUT, active_path, append_tsv, append_markdown, add_place, event


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    case = OUT / 'knowledge/CHEATSHEET/cases/G031'
    receipt = case / 'A0019_applied_receipt.json'
    assert not receipt.exists()
    before = rb'$89^{0}\,20^{\prime}\,34^{\prime\prime}49$'
    after = before[:-2] + b'8$'
    paths = {
        'original': 'original-language/volume-VI/edition-20261114/sections/palladis_012_021.tex',
        'english': 'translations/volume_VI/english/sections/palladis.tex',
        'german': 'translations/volume_VI/german/sections/palladis.tex',
    }
    prepared = []
    for edition, relative in paths.items():
        data = active_path(relative).read_bytes()
        assert data.count(before) == 1
        offset = data.index(before)
        new = data[:offset] + after + data[offset + len(before):]
        changed = [i for i, (a, b) in enumerate(zip(data, new)) if a != b]
        assert len(data) == len(new) and changed == [offset + len(before) - 2]
        assert data[changed[0]:changed[0]+1] == b'9'
        assert new[changed[0]:changed[0]+1] == b'8'
        assert new[:offset] + before + new[offset + len(after):] == data
        assert re.findall(rb'\\SourceLeaf\{[^}]+\}', data) == re.findall(rb'\\SourceLeaf\{[^}]+\}', new)
        prepared.append((edition, relative, data, new, offset))
    changes = []
    for edition, relative, data, new, offset in prepared:
        assert active_path(relative).read_bytes() == data
        (OUT / 'repo' / relative).write_bytes(new)
        assert active_path(relative).read_bytes() == new
        changes.append({'edition': edition, 'file': relative,
                        'line': data.count(b'\n', 0, offset)+1, 'byte offset': offset,
                        'before': before.decode(), 'after': after.decode(),
                        'before SHA-256': sha(data), 'after SHA-256': sha(new),
                        'changed bytes': 1, 'whole-file inverse verified': True,
                        'SourceLeaf sequence and all other bytes unchanged': True})
    evidence = (r'The final mean-longitude cell on native leaf16 reads '
                r'\(89^{0}\,20^{\prime}\,34^{\prime\prime}48\). '
                r'The last digit has two enclosed lobes. The pre-repair German PDF '
                r'shows \(49\) in that cell, and all three source counterparts contain '
                r'the same terminal \(49\). Change only its final digit to \(8\). '
                r'vi_glyphs and root independently opened the native crop and German PDF band.')
    for row in changes:
        ed = row['edition']
        append_tsv({'original':'CHANGES_ORIGINAL.tsv','english':'CHANGES_EN.tsv',
                    'german':'CHANGES_DE.tsv'}[ed],
                   {'volume':'VI','scan page':'16','file':row['file'],'line':str(row['line']),
                    'before':row['before'],'after':row['after'],'kind':'local transcription',
                    'what the scan shows' if ed=='original' else 'why':evidence,'place':'A0019'})
    images = []
    for relative in ['knowledge/CHEATSHEET/cases/G030/VI016-native-locator-3-right.png',
                     'reviews/VI/german/s0016_pdf0016_band01.png']:
        p = OUT/relative
        images.append({'image':relative,'SHA-256':sha(p.read_bytes()),
                       'actual readers':['vi_glyphs','root']})
    pdf = OUT/'builds/VI/german/VI_german.pdf'
    record = {'place':'A0019','volume':'VI','source leaf':16,'primary reader':'vi_glyphs',
              'independent native/PDF reader':'root','finding':evidence,
              'source after-check':'pending root review of the exact applied fragments',
              'images actually opened':images,
              'pre-rebuild German PDF':str(pdf.relative_to(OUT)),
              'pre-rebuild German PDF SHA-256':sha(pdf.read_bytes()),
              'changes':changes,'new rendered comparison':'pending final rebuild'}
    receipt.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    note = case/'A0019_native_digit.md'
    note.write_text('# A0019 — leaf16 mean longitude\n\n'+evidence+'\n\n'
                    'The exact three one-byte replacements, complete file hashes, '
                    'opened image hashes and inverse checks are recorded in '
                    '`A0019_applied_receipt.json`. The current PDF remains the reviewed '
                    'pre-repair build until the coordinated final rebuild.\n')
    append_tsv('PLACES_ADDED_BY_RUN.tsv', {
        'id':'A0019','volume':'VI','scan page':'16','file (under repo/)':paths['original'],
        'line':str(changes[0]['line']),'kind':'numeric transcription mismatch',
        'what the note says':evidence,'note file':'out/'+str(note.relative_to(OUT))})
    add_place('A0019',evidence,'corrected','carried into English and German','vi_glyphs')
    event('C3-VI16-A0019-ROOT-NATIVE','root',
          'Actually opened VI016-native-locator-3-right.png and current German '
          's0016_pdf0016_band01.png: the native last digit is 8 with two enclosed lobes; '
          'the German counterpart shows 9. Exact image hashes are in '
          'G031/A0019_applied_receipt.json. This records the completed native/PDF '
          'reading, with the applied source after-check still pending.', 'targeted proof check')
    event('C3-VI16-A0019-TRANSACTION','vi_glyphs',
          'Applied one final-digit change in each of the original, English and German '
          'mean-longitude cells. The three inverse checks reconstruct the whole preimage '
          'files; every other byte and all source markers are unchanged. Exact hashes and '
          'fragments: G031/A0019_applied_receipt.json.', 'computation or formal certificate')
    append_markdown('knowledge/CHEATSHEET/cases/G031/case.md',
                    '\n\n## A0019: native leaf16 terminal digit\n\n'+evidence+'\n\n'
                    'Exact transaction: `A0019_applied_receipt.json`; final rendered '
                    'comparison remains pending the coordinated rebuild.\n')
    print(json.dumps({'place':'A0019','files':3,'one-byte replacements':3,
                      'receipt':str(receipt.relative_to(OUT))}))


if __name__ == '__main__':
    main()
