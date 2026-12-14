#!/usr/bin/env python3
"""Prepare the bounded IV beta counterpart transaction; never mutate edition files.

The exact selection is supplied by the recorded native readers. This script
records byte preimages, literal counterpart maps and the forward/inverse result.
Only the plan and its short explanation are written by main(). The notation
lead owns subsequent application and central change records.
"""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import OUT, active_path
from c3_iv_notation import EDITIONS, inventory
from tex_math_spans import scan

D = OUT / 'knowledge/CHEATSHEET/cases/G028'
SELECTION = D / 'beta_primary_selection.json'
PLAN = D / 'beta_local_plan.json'
MACRO = (r'\newfontfamily\GaussBetaFont{Noto Serif Italic}' + '\r\n' +
         r'\newcommand{\varbeta}{\mathord{\text{\GaussBetaFont\symbol{"03D0}}}}')
BETA = re.compile(r'\\beta(?![A-Za-z@])')


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def index_math(files):
    bypage = defaultdict(list)
    for rel, text in files.items():
        markers = list(re.finditer(r'\\SourceLeaf\{(\d+)\}', text))
        for i, marker in enumerate(markers):
            end = markers[i + 1].start() if i + 1 < len(markers) else len(text)
            spans, problems = scan(text[marker.start():end])
            assert not problems, (rel, problems)
            for span in spans:
                bypage[int(marker.group(1))].append(
                    (rel, marker.start() + span.start(), span.group()))
    return bypage


def target_literal(old, edition, page):
    """The only observed source/target difference in the selected math spans."""
    maps = []
    if page == 262 and r'\text{sive}' in old and edition != 'original':
        replacement = r'\text{or}' if edition == 'english' else r'\text{oder}'
        maps.append((r'\text{sive}', replacement))
    result = old
    for before, after in maps:
        assert result.count(before) == 1
        result = result.replace(before, after)
    return result, maps


def prepare():
    selection = json.loads(SELECTION.read_text())
    selected = selection['source spans']
    assert len(selected) == 41
    assert sum(s['count'] for s in selected) == 74
    graphs = {edition: inventory(edition)[0] for edition in EDITIONS}
    indices = {edition: index_math(files) for edition, files in graphs.items()}
    plans = {}
    mapping = []

    def get_plan(edition, rel):
        key = (edition, rel)
        if key not in plans:
            raw = active_path(rel).read_bytes().decode('utf-8')
            assert graphs[edition][rel] == raw
            plans[key] = dict(edition=edition, relative=rel,
                              ledger=EDITIONS[edition][2], before=raw,
                              replacements=[], changes=[], pages=defaultdict(int))
        return plans[key]

    for source in selected:
        page, old = source['leaf'], source['before']
        source_text = graphs['original'][source['file']]
        assert source_text[source['start']:source['end']] == old
        assert len(BETA.findall(old)) == source['count']
        source_matches = [(rel, start, text) for rel, start, text in indices['original'][page]
                          if text == old]
        assert len(source_matches) == 1, (page, source['line'], 'source multiplicity')
        assert source_matches[0][:2] == (source['file'], source['start'])
        for edition in EDITIONS:
            expected, maps = target_literal(old, edition, page)
            matches = [(rel, start, text) for rel, start, text in indices[edition][page]
                       if text == expected]
            assert len(matches) == 1, (edition, page, source['line'], len(matches))
            rel, absolute, before = matches[0]
            after = BETA.sub(lambda _: r'\varbeta', before)
            assert len(BETA.findall(before)) == source['count']
            assert after.replace(r'\varbeta', r'\beta') == before
            p = get_plan(edition, rel)
            assert p['before'][absolute:absolute + len(before)] == before
            assert all(not (a < absolute + len(before) and absolute < b)
                       for a, b, _ in p['replacements'])
            p['replacements'].append((absolute, absolute + len(before), after))
            p['pages'][str(page)] += source['count']
            why = (f"Native scan {page}: {source['count']} looped beta glyph(s) in the exact "
                   'selected math span. Named primary reader: ' + source['primary'] +
                   '; named independent native reader: ' + source['checker'] + '. '
                   'Reader completion is evidenced by the separately retained native receipts, '
                   'not by this transaction computation. The selected beta control sequence '
                   'maps to the Noto Serif Italic U+03D0 mathord defined by the paired common.tex '
                   'addition. All other atoms, prime runs, operators, coefficients, prose, '
                   'delimiters, and existing raw line endings remain fixed.')
            change = {'volume': 'IV', 'scan page': str(page), 'file': rel,
                      'line': str(p['before'][:absolute].count('\n') + 1),
                      'before': before, 'after': after,
                      'kind': 'local printed beta glyph correction encountered in native notation witness',
                      'what the scan shows' if edition == 'original' else 'why': why,
                      'place': source['place']}
            p['changes'].append(change)
            mapping.append({'edition': edition, 'source leaf': page,
                            'source file': source['file'], 'source start': source['start'],
                            'source end': source['end'], 'source line': source['line'],
                            'target file': rel, 'target start': absolute,
                            'target end': absolute + len(before),
                            'target byte start': len(p['before'][:absolute].encode('utf-8')),
                            'target byte end': len(p['before'][:absolute + len(before)].encode('utf-8')),
                            'matching count within source leaf': 1,
                            'exact counterpart text substitutions':
                                [{'before': a, 'after': b} for a, b in maps],
                            'glyph count': source['count'], 'place': source['place'],
                            'primary native reader': source['primary'],
                            'named independent native reader': source['checker']})

    for edition, (prefix, _, _) in EDITIONS.items():
        rel = prefix + '/common.tex'
        p = get_plan(edition, rel)
        before = r'\usepackage{fontspec}'
        assert p['before'].count(before) == 1
        assert r'\GaussBetaFont' not in p['before'] and r'\newcommand{\varbeta}' not in p['before']
        absolute = p['before'].index(before)
        assert p['before'][absolute + len(before):absolute + len(before) + 2] == '\r\n'
        after = before + '\r\n' + MACRO
        p['replacements'].append((absolute, absolute + len(before), after))
        p['changes'].append({'volume': 'IV', 'scan page': '44', 'file': rel, 'line': '3',
            'before': before, 'after': after,
            'kind': 'shared macro for witnessed looped beta glyph',
            'what the scan shows' if edition == 'original' else 'why':
                'Exact previously used definition from G023/beta_edit_receipt.json: the '
                'GaussBetaFont selects Noto Serif Italic, symbol U+03D0 is enclosed in text '
                'and then mathord. Added once for the 74 bounded IV positions. Existing '
                'common.tex bytes and its CRLF sequence remain in order; two new CRLF '
                'separators belong to the inserted two-line definition.',
            'place': 'P0761'})

    for p in plans.values():
        after = p['before']
        for a, b, new in sorted(p['replacements'], reverse=True):
            after = after[:a] + new + after[b:]
        count = sum(p['pages'].values())
        assert len(BETA.findall(p['before'])) - len(BETA.findall(after)) == count
        macro = p['relative'].endswith('/common.tex')
        assert after.count(r'\varbeta') - p['before'].count(r'\varbeta') == count + int(macro)
        assert after.count('\r\n') - p['before'].count('\r\n') == 2 * int(macro)
        assert re.findall(r'\\SourceLeaf\{\d+\}', p['before']) == re.findall(r'\\SourceLeaf\{\d+\}', after)
        delta = 0
        inverse_positions = []
        for a, b, new in sorted(p['replacements']):
            inverse_positions.append((a + delta, a + delta + len(new), p['before'][a:b]))
            delta += len(new) - (b - a)
        inverse = after
        for a, b, old in sorted(inverse_positions, reverse=True):
            inverse = inverse[:a] + old + inverse[b:]
        assert inverse.encode('utf-8') == p['before'].encode('utf-8')
        p['after'] = after
        p['inverse replacements'] = inverse_positions
        p['inverse exact'] = True
    result = list(plans.values())
    for edition in EDITIONS:
        members = [p for p in result if p['edition'] == edition]
        assert sum(sum(p['pages'].values()) for p in members) == 74
        assert sum(len(p['changes']) for p in members) == 42
    return result, mapping, selection


def serialise(plans):
    return [{'edition': p['edition'], 'file': p['relative'],
             'pages': dict(p['pages']), 'glyph count': sum(p['pages'].values()),
             'fragment count': len(p['changes']), 'macro addition': p['relative'].endswith('/common.tex'),
             'before_sha256': sha(p['before']), 'after_sha256': sha(p['after']),
             'raw_CRLF_before': p['before'].count('\r\n'), 'raw_CRLF_after': p['after'].count('\r\n'),
             'source leaves preserved': True, 'inverse reproduces every incoming byte': p['inverse exact'],
             'forward replacements (character offsets)': p['replacements'],
             'inverse replacements (character offsets)': p['inverse replacements'],
             'exact_fragments': p['changes']} for p in plans]


def main():
    assert len(sys.argv) == 1, 'This preview tool accepts no apply action.'
    plans, mapping, selection = prepare()
    info = {'status': 'prepared preview only; no edition mutation', 'worker': 'iv_figures',
            'volume': 'IV', 'glyphs_per_edition': 74, 'math_spans_per_edition': 41,
            'macro_additions_per_edition': 1, 'edition_files': len(plans),
            'counts by leaf': selection['counts by leaf'], 'files': serialise(plans),
            'counterpart_mapping': mapping, 'native evidence': selection['native evidence'],
            'native reading scope of implementer':
                'iv_figures independently read the five positions on 253 and primarily read '
                'the thirteen positions on 314,315,316,337,338. Other selections come from '
                'the named readers; this preparation claims no additional native reading.',
            'exact glyph map': r'\beta -> \varbeta, with the explicit U+03D0 mathord macro',
            'application owner': 'iv_notation; separate current-preimage and reader checks required before application'}
    PLAN.write_text(json.dumps(info, ensure_ascii=False, indent=2) + '\n')
    lines = ['# Volume IV bounded beta transaction preview', '',
             'Prepared without edition writes. The selection contains 74 glyph positions in 41 exact mathematical '
             'spans per edition. One exact two-line glyph definition is added to each common.tex, giving 42 '
             'proposed physical change fragments per edition.', '',
             'The explicit glyph mapping replaces the selected `\\beta` control sequence with `\\varbeta`. '
             'The latter expands through `\\mathord` and `\\text` to Noto Serif Italic U+03D0. '
             'The plan retains every other body byte, all prime counts, all existing CRLF line endings, '
             'and every SourceLeaf command. The only added line separators belong to the two new macro lines.', '',
             'Each proposed file is evaluated forward and then inverted at its exact shifted offsets; '
             'the inverse reproduces the complete incoming byte sequence. No edition file has been written.', '',
             'All selected target spans equal their source spans exactly except the existing text word on '
             'leaf 262: source `\\text{sive}` corresponds to English `\\text{or}` and German `\\text{oder}`. '
             'Those target words stay fixed. The explicit two word substitutions are recorded solely in the '
             'source-to-target comparison map.', '',
             '| Source leaf | Glyph positions per edition |', '|---|---:|']
    for page, count in selection['counts by leaf'].items():
        lines.append(f'| {page} | {count} |')
    lines += ['', info['native reading scope of implementer'], '',
              'The notation lead owns application after its independent inspection and confirmation of '
              'the named native second-reader receipts. The exact fragments, character and byte offsets, '
              'preimage hashes, projected output hashes, and inverse replacements are in beta_local_plan.json.', '']
    (D / 'BETA_LOCAL_PLAN.md').write_text('\n'.join(lines))
    print(json.dumps({k: info[k] for k in ('status', 'glyphs_per_edition', 'math_spans_per_edition',
                                          'macro_additions_per_edition', 'edition_files')}, indent=2))


if __name__ == '__main__':
    main()
