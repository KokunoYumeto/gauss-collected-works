#!/usr/bin/env python3
"""VI literal glyph definitions and emitting calls, with physical source provenance.

This is a locator inventory. It makes no native contour or reading claim.
"""
import collections
import csv
import hashlib
import json
import re
from pathlib import PurePosixPath

from c3_records import ROOT, OUT
from c3_i_notation import group_end
from c3_vi_notation import EDITIONS, inventory as notation_inventory
from tex_math_spans import scan

CASE = OUT / 'knowledge/CHEATSHEET/cases/G031'
DECL = re.compile(r'\\(?:newcommand|renewcommand|providecommand)\*?\s*(?:\{(?P<braced>\\[A-Za-z@]+)\}|(?P<bare>\\[A-Za-z@]+))\s*(?:\[[^\]]*\])?\s*(?:\[[^\]]*\])?\s*\{')
EVENT = re.compile(r'\\SourceLeaf\{(?P<leaf>\d+)\}|\\(?:input|include)\s*\{(?P<input>[^{}]+)\}|\\(?P<phase>begin|end)\{document\}')


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def is_glyph(ch):
    cp = ord(ch)
    return 0x370 <= cp <= 0x3ff or 0x1f00 <= cp <= 0x1fff or 0x2600 <= cp <= 0x26ff


def inventory(edition):
    files, _, notes = notation_inventory(edition)
    declarations = []
    decl_by_file = {}
    macro_chars = {}
    comments = {}
    math_by_file = {}
    for path, text in files.items():
        comments[path] = [m.span() for m in re.finditer(r'(?<!\\)%[^\r\n]*', text)]
        maths, issues = scan(text)
        assert not issues
        math_by_file[path] = maths
        defs = []
        for m in DECL.finditer(text):
            end = group_end(text, m.end() - 1)
            body = text[m.end():end - 1]
            chars = [ch for ch in body if is_glyph(ch)]
            item = {'macro': m['braced'] or m['bare'], 'file': path,
                    'start': m.start(), 'end': end, 'body start': m.end(),
                    'line': text.count('\n', 0, m.start()) + 1,
                    'exact definition': text[m.start():end], 'literal glyphs': chars}
            defs.append(item)
            if chars:
                declarations.append(item)
                prior = macro_chars.setdefault(item['macro'], chars)
                assert prior == chars, ('Different glyph payloads need explicit scope map', item['macro'])
        decl_by_file[path] = defs
    macro_re = re.compile('|'.join(re.escape(x) + r'(?![A-Za-z@])' for x in sorted(macro_chars, key=len, reverse=True)))
    emitted = []
    raw_literals = []
    file_entries = []
    active = False
    visited = set()

    def descriptor(path, text, pos, end, page, scope, chars):
        math = next((x for x in math_by_file[path] if x.start() <= pos < x.end()), None)
        return {'file': path, 'start': pos, 'end': end,
                'line': text.count('\n', 0, pos) + 1, 'source leaf': page,
                'scope': scope, 'token': text[pos:end], 'literal glyph payload': chars,
                'math span': math.group() if math else None,
                'local context': text[max(0, pos - 90):min(len(text), end + 100)]}

    def walk(path, leaf=None):
        nonlocal active
        assert path not in visited
        visited.add(path)
        text = files[path]
        file_entries.append({'file': path, 'inherited source leaf': leaf, 'SHA-256': sha(text)})
        defs = decl_by_file[path]
        note_defs = [n for n in notes if n['file'] == path]

        def nonbody(pos):
            return (any(a <= pos < b for a, b in comments[path]) or
                    any(d['start'] <= pos < d['end'] for d in defs) or
                    any(d['definition start'] <= pos < d['definition end'] for d in note_defs))

        events = []
        for i, ch in enumerate(text):
            if is_glyph(ch):
                definition = next((d for d in defs if d['start'] <= i < d['end']), None)
                raw_literals.append(descriptor(path, text, i, i + 1, None,
                    'macro definition' if definition else 'textual location awaiting traversal', [ch]) |
                    ({'macro': definition['macro']} if definition else {}))
                if not nonbody(i):
                    events.append((i, 'literal', (i + 1, [ch])))
        for m in macro_re.finditer(text):
            if nonbody(m.start()):
                continue
            line_start = text.rfind('\n', 0, m.start()) + 1
            if re.search(r'\\(?:global\s*)?let', text[line_start:m.start()]):
                continue
            events.append((m.start(), 'macro call', (m.end(), macro_chars[m.group()])))
        for m in EVENT.finditer(text):
            if nonbody(m.start()):
                continue
            kind = next(k for k, v in m.groupdict().items() if v is not None)
            events.append((m.start(), kind, m[kind]))
        for pos, kind, value in sorted(events):
            if kind == 'phase':
                active = value == 'begin'
            elif kind == 'leaf':
                assert active
                leaf = int(value)
            elif kind == 'input':
                child = value if value.endswith('.tex') else value + '.tex'
                leaf = walk(str(PurePosixPath(EDITIONS[edition][0]) / child), leaf)
            else:
                end, chars = value
                assert active and leaf is not None, (edition, path, pos, kind)
                emitted.append(descriptor(path, text, pos, end, leaf, kind, chars))
        return leaf

    walk(EDITIONS[edition][0] + '/' + EDITIONS[edition][1])
    assert visited == set(files)
    # Deferred notes use the actual call leaves supplied by the existing walker.
    for note in notes:
        body = note['body']
        for match in macro_re.finditer(body):
            assert note['calls']
            pos = note['body start'] + match.start()
            row = descriptor(note['file'], files[note['file']], pos,
                             note['body start'] + match.end(), note['calls'][0]['source leaf'],
                             'deferred note macro call', macro_chars[match.group()])
            row['calls'] = note['calls']
            emitted.append(row)
        for i, ch in enumerate(body):
            if is_glyph(ch):
                assert note['calls']
                pos = note['body start'] + i
                row = descriptor(note['file'], files[note['file']], pos, pos + 1,
                                 note['calls'][0]['source leaf'], 'deferred note literal', [ch])
                row['calls'] = note['calls']
                emitted.append(row)
    raw_map = {(r['file'], r['start']): r for r in emitted if r['scope'] == 'literal'}
    for r in raw_literals:
        if (r['file'], r['start']) in raw_map:
            r['source leaf'] = raw_map[r['file'], r['start']]['source leaf']
            r['scope'] = 'body literal'
    return {'edition': edition, 'files': file_entries, 'glyph definitions': declarations,
            'literal physical locations': raw_literals, 'emitting locations': emitted,
            'emitting counts by payload': dict(collections.Counter(ch for r in emitted for ch in r['literal glyph payload'])),
            'scope': 'Physical definitions and calls in the active graph. Actual contours require native reading. Repeated calls and physical definitions have separate denominators.'}


def main():
    CASE.mkdir(parents=True, exist_ok=True)
    data = {edition: inventory(edition) for edition in EDITIONS}
    places = [r for r in csv.DictReader((ROOT / 'records/PLACES_C3.tsv').open(), delimiter='\t')
              if r['volume'] == 'VI' and r['kind'] == 'notation: literal glyph']
    data['places'] = places
    output = CASE / 'initial_glyph_inventory.json'
    assert not output.exists()
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    for edition in EDITIONS:
        row = data[edition]
        print(edition, 'files', len(row['files']), 'definitions', len(row['glyph definitions']),
              'raw', len(row['literal physical locations']), 'emitting locations', len(row['emitting locations']),
              'counts', row['emitting counts by payload'])


if __name__ == '__main__':
    main()
