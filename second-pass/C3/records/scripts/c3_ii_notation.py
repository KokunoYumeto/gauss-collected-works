#!/usr/bin/env python3
"""Volume II notation evidence inventory. No edition mutation is implemented.

The existing lexical math parser is reused without assigning a printed shape.
SourceLeaf and nested input events are followed in actual input order, including
the native327 diagram. Candidate counts are source-token counts only.
"""
import argparse
import bisect
import collections
import json
import pathlib
import re

from c3_records import ROOT, OUT, active_path
from c3_i_notation import (read_source, excluded_math_ranges, group_end, COMMAND)
from tex_math_spans import scan

WORKER = 'ii_notation'
EDITIONS = {
    'original': ('original-language/volume-II', 'source.tex', 'CHANGES_ORIGINAL.tsv'),
    'english': ('translations/volume_II/english', 'main.tex', 'CHANGES_EN.tsv'),
    'german': ('translations/volume_II/german', 'main.tex', 'CHANGES_DE.tsv'),
}
IDS = {
    'p1': ('P0517', 'P0515', 'P0516'),
    'p2': ('P0571', 'P0569', 'P0570'),
    'p3': ('P0623', 'P0621', 'P0622'),
    'p4': ('P0662', 'P0660', 'P0661'),
    'p5': ('P0681', 'P0679', 'P0680'),
    'p6': ('P0693', 'P0691', 'P0692'),
    'zero': ('P0755', 'P0753', 'P0754'),
    'ring': ('P0705', 'P0703', 'P0704'),
    'zero-retained': ('P0797', 'P0795', 'P0796'),
}
TOKENS = re.compile(r"'+|\^0|\^\{0\}|\^\\circ\b|\^\{\\circ\}|\^\\prime\b")
EVENT = re.compile(r'\\SourceLeaf\{(\d+)\}|\\(?:input|include)\s*\{([^{}]+)\}')


def lexical_candidates(text):
    maths, problems = scan(text)
    if problems:
        raise ValueError('Malformed math: ' + repr(problems))
    result = []
    for math in maths:
        raw = math.group()
        excluded = excluded_math_ranges(raw)
        for token in TOKENS.finditer(raw):
            protected = [r for r in excluded if r[0] <= token.start() < r[1]]
            if protected:
                if protected[0][2] == 'text argument':
                    raise ValueError('Candidate-shaped literal text needs its own reading: ' + raw)
                continue
            old = token.group()
            start, end = token.span()
            combined = False
            argument_start = argument_end = None
            prime_end = end
            if old.startswith("'"):
                family = 'p' + str(len(old))
                atoms = r'\prime' * len(old)
                if end < len(raw) and raw[end] == '^':
                    j = end + 1
                    while raw[j].isspace():
                        j += 1
                    if raw[j] == '{':
                        stop = group_end(raw, j)
                        argument = raw[j + 1:stop - 1]
                        argument_start, argument_end = j + 1, stop - 1
                    elif raw[j] == '\\':
                        stop = COMMAND.match(raw, j).end()
                        argument = raw[j:stop]
                        argument_start, argument_end = j, stop
                    else:
                        stop, argument = j + 1, raw[j]
                        argument_start, argument_end = j, stop
                    end = stop
                    atoms += (' ' if re.match(r'[A-Za-z@]', argument) else '') + argument
                    combined = True
                same_atoms = '^{' + atoms + '}'
            else:
                family, same_atoms = {
                    '^0': ('zero', '^{0}'), '^{0}': ('zero-retained', '^{0}'),
                    r'^\circ': ('ring', r'^{\circ}'),
                    r'^{\circ}': ('ring-retained', r'^{\circ}'),
                    r'^\prime': ('prime-brace', r'^{\prime}'),
                }[old]
            absolute = math.start() + start
            result.append({'start': absolute, 'end': math.start() + end,
                           'old': raw[start:end], 'same atoms': same_atoms,
                           'family': family, 'combined superscript': combined,
                           'prime end': math.start() + prime_end,
                           'argument start': None if argument_start is None else math.start() + argument_start,
                           'argument end': None if argument_end is None else math.start() + argument_end,
                           'math start': math.start(), 'math end': math.end(),
                           'line': text.count('\n', 0, absolute) + 1})
    return result


def disjoint_replacements(text, selected):
    """Return exact outer fragments with their selected nested rewrites included.

    Each selected candidate remains in the returned ``members`` list once.
    A prime run followed by an explicit superscript consumes that superscript,
    just as latex.ltx's pr@@@t does. Its argument is recursively traversed before
    the outer prime atoms are prefixed. This handles the actual nested runs on
    leaves 256 and 303 without applying overlapping string replacements.

    ``desired`` on a zero/ring candidate is an occurrence-specific scan decision.
    This function neither supplies that decision nor writes edition files.
    """
    ordered = sorted(selected, key=lambda x: (x['start'], -x['end']))
    roots, stack = [], []
    for candidate in ordered:
        node = {'item': candidate, 'children': []}
        while stack and candidate['start'] >= stack[-1]['item']['end']:
            stack.pop()
        if stack:
            parent = stack[-1]['item']
            if candidate['end'] > parent['end']:
                raise ValueError('Partly overlapping notation candidates')
            if not parent['combined superscript'] or not (
                    parent['argument start'] <= candidate['start'] < candidate['end'] <= parent['argument end']):
                raise ValueError('Nested candidate lies outside the consumed superscript argument')
            stack[-1]['children'].append(node)
        else:
            roots.append(node)
        stack.append(node)

    def render(node):
        item = node['item']
        members = [item]
        if item['family'].startswith('p') and item['family'][1:].isdigit():
            atoms = r'\prime' * int(item['family'][1:])
            if item['combined superscript']:
                a, b = item['argument start'], item['argument end']
                pieces, cursor = [], a
                for child in node['children']:
                    replacement = render(child)
                    pieces.extend((text[cursor:replacement['start']], replacement['new']))
                    members.extend(replacement['members'])
                    cursor = replacement['end']
                pieces.append(text[cursor:b])
                argument = ''.join(pieces)
                # End the last control word before an ordinary letter. This
                # source space terminates \prime and is ignored in math mode.
                atoms += (' ' if re.match(r'[A-Za-z@]', argument) else '') + argument
            elif node['children']:
                raise ValueError('Simple prime unexpectedly has children')
            replacement = '^{' + atoms + '}'
        else:
            if node['children']:
                raise ValueError('Zero/ring candidate unexpectedly has children')
            replacement = item.get('desired', item['same atoms'])
        return {'start': item['start'], 'end': item['end'],
                'old': text[item['start']:item['end']], 'new': replacement,
                'members': members}

    result = [render(node) for node in roots]
    actual = [(r['start'], r['end'], r['family']) for fragment in result for r in fragment['members']]
    expected = [(r['start'], r['end'], r['family']) for r in selected]
    if collections.Counter(actual) != collections.Counter(expected):
        raise ValueError('Nested rewrite did not retain exactly the selected candidates')
    return result


def inventory(edition, overrides=None):
    base, main, _ = EDITIONS[edition]
    files, occurrences, visiting = {}, [], set()

    def walk(rel, inherited=None, main=False):
        if rel in visiting or rel in files:
            raise ValueError('Repeated input or input cycle requires explicit scope: ' + rel)
        visiting.add(rel)
        text = overrides[rel] if overrides is not None and rel in overrides else read_source(active_path(rel))
        body_start = text.index(r'\begin{document}') + len(r'\begin{document}') if main else 0
        body_end = text.index(r'\end{document}') if main else len(text)
        files[rel] = text
        events = [(r['start'], 'candidate', r) for r in lexical_candidates(text)
                  if body_start <= r['start'] < body_end]
        comments = [(m.start(), m.end()) for m in re.finditer(r'(?<!\\)%[^\r\n]*', text)]
        for match in EVENT.finditer(text, body_start, body_end):
            if any(a <= match.start() < b for a, b in comments):
                continue
            if match[1]:
                events.append((match.start(), 'leaf', int(match[1])))
            else:
                child = match[2]
                if '\\' in child:
                    raise ValueError('Dynamic input requires explicit expansion: ' + child)
                child = child if child.endswith('.tex') else child + '.tex'
                child = str(pathlib.PurePosixPath(base) / child)
                events.append((match.start(), 'input', child))
        page = inherited
        for _, kind, data in sorted(events, key=lambda event: event[0]):
            if kind == 'leaf':
                page = data
            elif kind == 'input':
                page = walk(data, page)
            else:
                if page is None:
                    raise ValueError('Candidate lacks an actual source leaf: ' + repr((rel, data)))
                occurrences.append(dict(data, file=rel, page=page))
        visiting.remove(rel)
        return page

    walk(base + '/' + main, main=True)
    return files, occurrences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edition', choices=EDITIONS)
    parser.add_argument('--contexts', choices=['zero', 'prime'])
    args = parser.parse_args()
    for edition in ([args.edition] if args.edition else EDITIONS):
        files, occurrences = inventory(edition)
        counts = collections.Counter(r['family'] for r in occurrences)
        pages = collections.defaultdict(collections.Counter)
        for item in occurrences:
            pages[item['family']][item['page']] += 1
        print(json.dumps({'edition': edition, 'active files': len(files),
                          'candidate counts': dict(counts),
                          'source pages by family': dict(pages)}, indent=2))
        if args.contexts:
            selected = [r for r in occurrences if
                        (r['family'] in {'zero', 'zero-retained', 'ring', 'ring-retained'}
                         if args.contexts == 'zero' else r['family'].startswith('p'))]
            seen = set()
            for item in selected:
                key = (item['file'], item['math start'], item['math end'])
                if key in seen:
                    continue
                seen.add(key)
                text = files[item['file']]
                print(json.dumps({'file': item['file'], 'page': item['page'],
                                  'line': item['line'],
                                  'math': text[item['math start']:item['math end']]},
                                 ensure_ascii=False))


if __name__ == '__main__':
    main()
