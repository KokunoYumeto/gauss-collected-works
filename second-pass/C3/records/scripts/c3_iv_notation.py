#!/usr/bin/env python3
"""Read-only IV physical input, math-token and source-leaf inventory.

Uses the already inspected input/definition walker and TeX lexical tokenizer.
The resulting source tokens are candidates, not printed-contour decisions.
"""
import collections
import hashlib
import json
import re

from c3_records import ROOT, OUT, active_path
from c3_i_notation import read_source, group_end
import c3_iii_notation as _walker
from c3_iii_notation import lexical_candidates
from c3_ii_notation import disjoint_replacements
from tex_math_spans import scan

WORKER = 'iv_notation'
CASE = OUT / 'knowledge/CHEATSHEET/cases/G028'
EDITIONS = {
    'original': ('original-language/volume-IV', 'source.tex', 'CHANGES_ORIGINAL.tsv'),
    'english': ('translations/volume_IV/english', 'main.tex', 'CHANGES_EN.tsv'),
    'german': ('translations/volume_IV/german', 'main.tex', 'CHANGES_DE.tsv'),
}


def inventory(edition, overrides=None):
    previous = _walker.EDITIONS
    _walker.EDITIONS = EDITIONS
    try:
        return _walker.inventory(edition, overrides)
    finally:
        _walker.EDITIONS = previous


def main():
    CASE.mkdir(parents=True, exist_ok=True)
    result = {}
    for edition in EDITIONS:
        files, items, notes = inventory(edition)
        phantom_ranges = {}
        for path, text in files.items():
            ranges = []
            for match in re.finditer(r'\\(?P<macro>phantom|hphantom|vphantom)\s*\{', text):
                end = group_end(text, match.end() - 1)
                ranges.append({'macro': match['macro'], 'start': match.start(), 'end': end,
                               'argument start': match.end(), 'argument end': end - 1,
                               'exact invocation': text[match.start():end]})
            phantom_ranges[path] = ranges
        page_indices = collections.Counter()
        for item in items:
            kind = 'raised sign' if item['family'].startswith(('zero', 'ring')) else 'prime'
            page_indices[item['page'], kind] += 1
            item['leaf kind ordinal'] = page_indices[item['page'], kind]
            text = files[item['file']]
            item['math span'] = text[item['math start']:item['math end']]
            item['local context'] = text[max(item['math start'], item['start'] - 65):
                                        min(item['math end'], item['end'] + 65)]
            wrappers = [r for r in phantom_ranges[item['file']]
                        if r['argument start'] <= item['start'] < r['argument end']]
            item['phantom wrappers'] = wrappers
            item['emits its glyphs'] = not bool(wrappers)
            item['visibility basis'] = (
                'The actual phantom wrapper outputs a null box with copied dimensions; '
                'this argument contributes no visible printed glyph and receives no '
                'native-glyph reading credit.' if wrappers else
                'No phantom wrapper encloses this token. This is a rendering-scope '
                'classification; the actual native contour remains to be read.'
            )
        explicit = []
        syntax = []
        for path, text in files.items():
            maths, problems = scan(text)
            assert not problems
            for math in maths:
                for match in re.finditer(r'\\(?:prime|circ)(?![A-Za-z@])|[°′″‴]', math.group()):
                    explicit.append({'file': path, 'start': math.start() + match.start(),
                                     'token': match.group(), 'math span': math.group()})
                for match in re.finditer(r'\^\s+(?:0|\\circ(?![A-Za-z@]))|\^\{\s*0\s*\}', math.group()):
                    syntax.append({'file': path, 'start': math.start() + match.start(),
                                   'token': match.group()})
        result[edition] = {
            'scope': 'Actual recursively reached physical files, in main-file input order. '
                     'Tokens are counted once at their physical location; source-leaf '
                     'provenance follows actual SourceLeaf commands. Printed contours '
                     'are unresolved until the named native readings are recorded.',
            'files': [{'file': path, 'SHA-256': hashlib.sha256(active_path(path).read_bytes()).hexdigest()}
                      for path in files],
            'counts': dict(collections.Counter(x['family'] for x in items)),
            'emitting candidate counts': dict(collections.Counter(x['family'] for x in items if x['emits its glyphs'])),
            'phantom candidate counts': dict(collections.Counter(x['family'] for x in items if not x['emits its glyphs'])),
            'occurrences': items,
            'note definitions': notes,
            'explicit prime-circle or Unicode tokens': explicit,
            'whitespace or braced-zero spellings': syntax,
        }
        print(edition, len(files), result[edition]['counts'], 'explicit tokens', len(explicit))
    (CASE / 'initial_inventory.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    zeros = [x for x in result['original']['occurrences'] if x['family'].startswith(('zero', 'ring'))]
    leaves = {}
    for item in zeros:
        leaves.setdefault(str(item['page']), []).append(item)
    context = {
        'volume': 'IV',
        'unique raised-sign positions': len(zeros),
        'emitting raised-sign candidates': sum(x['emits its glyphs'] for x in zeros),
        'phantom raised-sign candidates': sum(not x['emits its glyphs'] for x in zeros),
        'unique leaves': len(leaves),
        'root primary / iv_notation secondary': [int(p) for p in leaves if int(p) <= 262],
        'iv_figures primary / iv_pages secondary': [int(p) for p in leaves if int(p) >= 268],
        'scope': 'Ordered original source candidates and exact math spans. Each edition has '
                 'the same per-leaf family counts. Existing zero encoding supplies no '
                 'printed-shape classification.',
        'leaves': leaves,
    }
    (CASE / 'raised_sign_candidates.json').write_text(json.dumps(context, indent=2, ensure_ascii=False) + '\n')
    md = ['# Volume IV raised-sign candidate locations', '', context['scope'], '',
          'The 1,084 physical source tokens include three phantom zeros (44 ordinals8/9 '
          'and256 ordinal6). There are 1,081 emitting candidates. All original candidate '
          'ordinals remain unchanged; phantom arguments receive no native-glyph reading credit.', '',
          '| Source leaf | Physical candidates | Emitting candidates | Primary | Secondary |', '|---|---:|---:|---|---|']
    for page, rows in leaves.items():
        md.append('| ' + page + ' | ' + str(len(rows)) + ' | ' + str(sum(x['emits its glyphs'] for x in rows)) + ' | ' +
                  ('root | iv_notation' if int(page) <= 262 else 'iv_figures | iv_pages') + ' |')
    (CASE / 'RAISED_SIGN_CANDIDATES.md').write_text('\n'.join(md) + '\n')


if __name__ == '__main__':
    main()
