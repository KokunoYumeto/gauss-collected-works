#!/usr/bin/env python3
"""Read-only VI physical counterpart map; every projection retains its raw span.

This is a locator map, not a rewrite or a claim that different layouts coincide.
Only whitespace, literal math delimiters and the listed horizontal glue commands
are omitted from token locator keys. Selected tokens and their bases are fixed.
"""
import collections
import hashlib
import json
import re

import c3_vi_notation as N

GLUE = {r'\quad', r'\qquad', r'\,', r'\;', r'\ ', r'\!'}
DELIMITERS = {'$', r'\[', r'\]', r'\(', r'\)'}
TOKEN = re.compile(r'\\[A-Za-z@]+|\\.|[^\s]')


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def editorial_files():
    document = json.loads((N.CASE/'EDITORIAL_NOTE_READINGS_vi_pages.json').read_text())
    paths = {x['file'] for x in document['files']}
    for ed in ('english', 'german'):
        for stem in ('bode1812may5_sources', 'bode1815aug_sources'):
            paths.add(f'translations/volume_VI/{ed}/sections/{stem}.tex')
    return paths


def raw_tokens(text, start, end):
    return [(m.group(), start+m.start(), start+m.end())
            for m in TOKEN.finditer(text[start:end])
            if m.group() not in GLUE | DELIMITERS]


def context(item, files):
    text = files[item['file']]
    tokens = raw_tokens(text, item['math start'], item['math end'])
    before = tuple(x[0] for x in tokens if x[2] <= item['start'])
    after = tuple(x[0] for x in tokens if x[1] >= item['end'])
    return before, after


def span_key(item, files):
    text = files[item['file']]
    tokens = raw_tokens(text, item['math start'], item['math end'])
    i = sum(x[2] <= item['start'] for x in tokens)
    return tuple(x[0] for x in tokens), i


def table_cell_key(item, files):
    text = files[item['file']]
    raw = item['math span']
    if '\n' not in raw and raw.startswith('$') and raw.endswith('$'):
        start, end = item['math start']+1, item['math end']-1
    else:
        start = text.rfind('\n', 0, item['start'])+1
        end = text.find('\n', item['end'])
        if end < 0: end = len(text)
        while text[start].isspace(): start += 1
        assert text[start] == '&', (item, text[start:end])
        start += 1
        while end > start and text[end-1].isspace(): end -= 1
        if text[end-2:end] == '\\\\': end -= 2
    tokens = raw_tokens(text, start, end)
    index = sum(x[2] <= item['start'] for x in tokens)
    return tuple(x[0] for x in tokens), index, text[start:end]


def current_data():
    data = {}
    for ed in N.EDITIONS:
        files, items, notes = N.inventory(ed)
        for i, row in enumerate(items):
            row['current physical ordinal'] = i+1
            row['math span'] = files[row['file']][row['math start']:row['math end']]
        data[ed] = (files, items, notes)
    return data


def prepare():
    data = current_data()
    excluded = editorial_files()
    result = []
    unresolved = []
    for ed in ('english', 'german'):
        for leaf in sorted({x['page'] for x in data['original'][1]}):
            original = [x for x in data['original'][1] if x['page'] == leaf]
            target = [x for x in data[ed][1]
                      if x['page'] == leaf and x['file'] not in excluded]
            # A0018 was an earlier exact physical edit. Its target atom already
            # has canonical explicit primes and is deliberately absent from the
            # lexical rewrite census. It has its own three-cell receipt.
            a0018 = [x for x in original
                     if leaf == 302 and x['math span'] == "$770''2143$"]
            assert len(a0018) == (1 if leaf == 302 else 0)
            original = [x for x in original if x not in a0018]
            assert len(original) == len(target), (ed, leaf, len(original), len(target))
            pending_o = list(original)
            pending_t = list(target)

            def commit(a, b, mode, evidence):
                assert a['old'] == b['old'] and a['family'] == b['family']
                assert a['combined superscript'] == b['combined superscript']
                result.append({'edition': ed, 'source leaf': leaf,
                               'original': a, 'target': b,
                               'locator morphism': mode, 'locator evidence': evidence})
                pending_o.remove(a)
                pending_t.remove(b)

            # Identical entire mathematical token contexts take priority. The
            # token index transports the exact selected occurrence, including
            # table-cell permutations and repeated atoms within one formula.
            queues = collections.defaultdict(list)
            for b in pending_t:
                queues[span_key(b, data[ed][0])].append(b)
            for a in list(pending_o):
                key = span_key(a, data['original'][0])
                q = queues[key]
                if q:
                    b = q.pop(0)
                    commit(a, b, 'whole exact math token sequence and selected token index',
                           {'shared tokens': key[0], 'selected token index': key[1],
                            'omitted locator tokens': sorted(GLUE | DELIMITERS),
                            'repeated identical contexts paired in physical order': True})

            if leaf in (233, 234):
                queues = collections.defaultdict(list)
                for b in pending_t:
                    tokens, index, raw = table_cell_key(b, data[ed][0])
                    queues[tokens, index].append((b, raw))
                for a in list(pending_o):
                    tokens, index, raw = table_cell_key(a, data['original'][0])
                    assert queues[tokens, index], (ed, leaf, raw, index)
                    b, target_raw = queues[tokens, index].pop(0)
                    commit(a, b, 'exact table-cell token sequence and selected index; row-major to column-major permutation',
                           {'original raw cell': raw, 'target raw cell': target_raw,
                            'shared cell tokens': tokens, 'selected token index': index,
                            'omitted locator tokens': sorted(GLUE | DELIMITERS)})

            # Display splitting and translated prose may change the enclosing
            # span. A unique equal two-sided token neighbourhood still binds
            # the selected old atom and its base without changing either text.
            for width in (20, 12, 8, 6, 4, 3, 2):
                queues = collections.defaultdict(list)
                for b in pending_t:
                    left, right = context(b, data[ed][0])
                    queues[(b['old'], left[-width:], right[:width])].append(b)
                oq = collections.Counter()
                for a in pending_o:
                    left, right = context(a, data['original'][0])
                    oq[(a['old'], left[-width:], right[:width])] += 1
                for a in list(pending_o):
                    left, right = context(a, data['original'][0])
                    key = (a['old'], left[-width:], right[:width])
                    if oq[key] == 1 and len(queues[key]) == 1:
                        b = queues[key].pop()
                        commit(a, b, 'unique exact two-sided token neighbourhood within the same source leaf',
                               {'maximum neighbouring tokens each side': width,
                                'left tokens': key[1], 'right tokens': key[2],
                                'old token': key[0],
                                'omitted locator tokens': sorted(GLUE | DELIMITERS)})

            # Already paired atoms provide an explicit association between two
            # enclosing spans. A remaining atom is transported by its ordinal
            # within those spans, with the old spelling and immediately adjacent
            # base token checked. The raw spans retain translated text/layout.
            span_targets = collections.defaultdict(set)
            for pair in result:
                if pair['edition'] != ed or pair['source leaf'] != leaf: continue
                a, b = pair['original'], pair['target']
                span_targets[a['file'],a['math start'],a['math end']].add(
                    (b['file'],b['math start'],b['math end']))
            for source_span, targets in span_targets.items():
                if len(targets) != 1: continue
                target_span = next(iter(targets))
                os = [a for a in original if (a['file'],a['math start'],a['math end']) == source_span]
                ts = [b for b in target if (b['file'],b['math start'],b['math end']) == target_span]
                if len(os) != len(ts): continue
                for ordinal, (a, b) in enumerate(zip(os,ts),1):
                    if a not in pending_o or b not in pending_t: continue
                    al, ar = context(a,data['original'][0]); bl, br = context(b,data[ed][0])
                    if a['old'] != b['old'] or not al or al[-1:] != bl[-1:]: continue
                    commit(a,b,'exact selected-atom ordinal within an already paired enclosing span',
                           {'ordinal within source and target span':ordinal,
                            'selected atom count in each span':len(os),
                            'identical immediately preceding base token':al[-1:],
                            'raw span differences retained':True})

            if leaf in (92, 93):
                def label(x, files):
                    text=files[x['file']]
                    m=re.search(r'(\d+)$',text[x['math start']:x['start']])
                    assert m and x['old']==r'^{0}'
                    return m[1]
                queues={label(b,data[ed][0]):b for b in pending_t}
                assert len(queues)==len(pending_t)
                for a in list(pending_o):
                    key=label(a,data['original'][0]); b=queues.pop(key)
                    commit(a,b,'exact numbered calculation label across table-to-separate-display layout',
                           {'literal base numeral':key,'old raised atom':r'^{0}',
                            'both enclosing raw displays retained':True})

            if leaf==48 and len(pending_o)==len(pending_t)==1:
                a,b=pending_o[0],pending_t[0]
                al,ar=context(a,data['original'][0]);bl,br=context(b,data[ed][0])
                assert a['old']==b['old']=="'" and al[-2:]==bl[-2:]==(r'\sin','h')
                commit(a,b,'literal sine-h-prime argument under the read local equation/label macro definitions',
                       {'identical base argument tokens':(r'\sin','h'),
                        'original wrapper':'GaussVIPoliEquationRow argument3',
                        'target wrapper':'GaussVIPoliLabel argument3'})
            if pending_o or pending_t:
                unresolved.append({'edition': ed, 'source leaf': leaf,
                                   'original': pending_o, 'target': pending_t})
    receipt = {'scope': 'Read-only map of active collected-body physical candidates. Separately attributed editorial quotations are not assigned a preceding SourceLeaf contour. Every raw source and target span is retained. Locator token projections are explicit; no source is changed.',
               'files': {ed: [{'file': p, 'SHA-256': sha(t)} for p, t in d[0].items()]
                         for ed, d in data.items()},
               'pairs': result, 'unresolved': unresolved,
               'A0018': 'The earlier canonical target pair is bound by a0018_receipt.json; its original apostrophe pair remains in the source rewrite census.'}
    return data, receipt


if __name__ == '__main__':
    _, receipt = prepare()
    (N.CASE/'counterpart_preview.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+'\n')
    print('mapped pairs', len(receipt['pairs']))
    for r in receipt['unresolved']:
        print(r['edition'], r['source leaf'], len(r['original']), len(r['target']))
