#!/usr/bin/env python3
"""Volume I notation decisions, made from the native crops listed in case.md.

Default: inspect the current active input graph and print proposed counts.
--apply-beta: apply the separately read fifteen curly beta glyphs at 362/363.
--apply-notation: apply the section mappings after the other readers release files.
No before/after source copies are made. Exact changes go in the required ledgers.
"""
import argparse
import bisect
import collections
import csv
import fcntl
import hashlib
import pathlib
import re
import zipfile

from c3_records import (OUT, ROOT, active_path, append_tsv, append_markdown,
                        add_place, places, read_tsv, event)
from tex_math_spans import scan

WORKER = 'i_notation'
EDITIONS = {
    'original': ('original-language/volume-I', 'source.tex', 'CHANGES_ORIGINAL.tsv'),
    'english': ('translations/volume_I/english', 'main.tex', 'CHANGES_EN.tsv'),
    'german': ('translations/volume_I/german', 'main.tex', 'CHANGES_DE.tsv'),
}
IDS = {
    'p1': ('P0514', 'P0512', 'P0513'),
    'p2': ('P0568', 'P0566', 'P0567'),
    'p3': ('P0620', 'P0618', 'P0619'),
    'p4': ('P0659', 'P0657', 'P0658'),
    'p5': ('P0678', 'P0676', 'P0677'),
    'p6': ('P0690', 'P0688', 'P0689'),
    'p7': ('P0699', 'P0697', 'P0698'),
    'zero': ('P0752', 'P0750', 'P0751'),
    'ring': ('P0702', 'P0700', 'P0701'),
    'ring-retained': ('P0737', 'P0735', 'P0736'),
}
SECTIONS = [
    (14, 18, 'Sectio I'), (19, 42, 'Sectio II'),
    (43, 77, 'Sectio III'), (78, 124, 'Sectio IV'),
    (125, 384, 'Sectio V'), (385, 416, 'Sectio VI'),
    (417, 469, 'Sectio VII'), (470, 471, 'Addenda'),
    (472, 479, 'Tables and contents'), (480, 481, 'Appendix'),
    (482, 483, 'Editorial closing'),
]
PROOF_PAGES = {
    'Sectio II': {'p1': [28], 'p2': [28], 'p3': [28], 'p4': [28]},
    'Sectio III': {'p1': [45], 'p2': [45], 'zero': [44, 63, 64, 68, 69]},
    'Sectio IV': {'p1': [106], 'p2': [106], 'p3': [106]},
    'Sectio V': {
        'p1': [131, 132, 185, 362, 363], 'p2': [131, 185, 362, 363],
        'p3': [132, 375, 383], 'p4': [151, 383], 'p5': [160, 179, 383],
        'p6': [160, 179, 383], 'p7': [179],
        'zero': [139, 194, 195, 197, 198, 199, 200, 222, 245],
        'ring': [185, 186, 195, 196], 'ring-retained': [273, 274],
    },
    'Sectio VI': {'p1': [400], 'p2': [400], 'p3': [400]},
    'Sectio VII': {'p1': [458, 468], 'p2': [458], 'p3': [458], 'p4': [458],
                   'zero': [421], 'ring': [459]},
    'Appendix': {'p1': [480]},
    'Editorial closing': {'p1': [482]},
}
EXPECTED = {'p1': 5890, 'p2': 2292, 'p3': 506, 'p4': 67,
            'p5': 17, 'p6': 12, 'p7': 2, 'zero': 55,
            'ring': 12, 'ring-retained': 6, 'prime-brace': 102}
CANDIDATE = re.compile(r"'+|\^0|\^\\circ\b|\^\{\\circ\}|\^\\prime\b")
LEAF = re.compile(r'\\SourceLeaf\{(\d+)\}')
COMMAND = re.compile(r'\\[A-Za-z@]+|\\.', re.S)
TEXT_ARGUMENTS = {
    r'\text', r'\textrm', r'\textsf', r'\texttt', r'\textnormal',
    r'\textit', r'\textsl', r'\textup', r'\textsc', r'\textbf',
    r'\textmd', r'\mbox', r'\hbox', r'\operatorname',
}


def read_source(path):
    return path.read_bytes().decode('utf-8')


def prior_notation_rows():
    ids = {x[0] for x in IDS.values()}
    return {ed: [r for r in read_tsv(ledger)
                 if r.get('place') in ids and r.get('kind') == 'notation']
            for ed, (_, _, ledger) in EDITIONS.items()}


def token_family(token):
    if token.startswith("'"): return 'p' + str(len(token))
    return {'^0': 'zero', r'^\circ': 'ring', r'^{\circ}': 'ring-retained',
            r'^\prime': 'prime-brace'}[token]


def resume_first_family():
    """Repair the interrupted first-family run's newline-only transport effect.

    The twelve affected files have no other source changes and the actual current
    contents equal their base plus the recorded single-prime operation. Original
    CRLF bytes are restored before the range-preserving operation resumes.
    """
    prior = prior_notation_rows()
    hashes = {}
    files = {r['file'] for r in prior['original']}
    for rel in files:
        base = ROOT / 'repo' / rel
        before = read_source(base)
        found, _ = candidates(before, None)
        result = before
        for x in reversed([x for x in found if x['family'] in {'p1', 'prime-brace'}]):
            result = result[:x['start']] + x['new'] + result[x['end']:]
        actual = read_source(active_path(rel))
        if actual != result:
            if actual != result.replace('\r\n', '\n'):
                raise ValueError('Interrupted-file content is not its exact recorded mapping: ' + rel)
            active_path(rel).write_bytes(result.encode('utf-8'))
        hashes[rel] = file_hash(base)
    if files:
        ledger = OUT / EDITIONS['original'][2]
        with ledger.open('r+', newline='') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            reader = csv.DictReader(f, delimiter='\t'); fields = reader.fieldnames; rows = list(reader)
            for r in rows:
                if r.get('place') == 'P0514' and r.get('kind') == 'notation' and r['file'] in files:
                    for field in ('before', 'after'):
                        r[field] = r[field].replace('\r\n', '\n').replace('\n', '\r\n')
            f.seek(0); f.truncate()
            w = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\n')
            w.writeheader(); w.writerows(rows)
        event('C3-I-NOTATION-RANGE-REFINEMENT', WORKER,
              'The first-family run stopped before writing a math environment spanning SourceLeaf anchors. '
              'Twelve completed source files,142 exact fragments, were retained. Their text was verified '
              'against the base plus the actual single-prime mapping; original CRLF bytes were restored, '
              'and their exact fragment fields retain those bytes. The continuation partitions spanning '
              'math only at the existing source anchors and reads UTF-8 bytes without newline conversion.',
              'computation or formal certificate')
    return hashes


def input_files(edition):
    base, main, _ = EDITIONS[edition]
    text = read_source(active_path(base + '/' + main))
    text = text.split(r'\begin{document}', 1)[1]
    found = []
    for name in re.findall(r'\\input\{([^}]+)\}', text):
        rel = str(pathlib.Path(base) / (name if name.endswith('.tex') else name + '.tex'))
        if rel in found:
            raise ValueError('Repeated input in active graph: ' + rel)
        found.append(rel)
    return found


def section(page):
    for low, high, name in SECTIONS:
        if low <= page <= high:
            return name
    raise ValueError('Notation outside read historical sections: ' + str(page))


def group_end(text, start):
    assert text[start] == '{'
    depth, i = 1, start + 1
    while i < len(text):
        if text[i] == '\\':
            m = COMMAND.match(text, i)
            i = m.end()
            continue
        if text[i] == '%':
            j = text.find('\n', i)
            i = len(text) if j < 0 else j + 1
            continue
        if text[i] == '{': depth += 1
        if text[i] == '}':
            depth -= 1
            if depth == 0: return i + 1
        i += 1
    raise ValueError('Unclosed argument at ' + str(start))


def excluded_math_ranges(text):
    """Protect literal text arguments, comments, and control-symbol tokens.

    The active graph has no target candidate inside these protected ranges.
    A future candidate there is reported instead of being assigned a math identity.
    """
    out, i = [], 0
    while i < len(text):
        if text[i] == '%':
            end = text.find('\n', i)
            end = len(text) if end < 0 else end
            out.append((i, end, 'comment'))
            i = end
        elif text[i] == '\\':
            m = COMMAND.match(text, i)
            if m is None:
                i += 1
                continue
            end = m.end()
            if m.group() in TEXT_ARGUMENTS:
                j = end
                while j < len(text) and text[j].isspace(): j += 1
                if j < len(text) and text[j] == '*': j += 1
                while j < len(text) and text[j].isspace(): j += 1
                if j < len(text) and text[j] == '{':
                    end = group_end(text, j)
                    out.append((i, end, 'text argument'))
                else:
                    raise ValueError('Unbraced text argument in math')
            elif len(m.group()) == 2:
                out.append((i, end, 'control symbol'))
            i = end
        else:
            i += 1
    return out


def locate_page(marks, inherited, offset):
    n = bisect.bisect_right([x[0] for x in marks], offset) - 1
    return marks[n][1] if n >= 0 else inherited


def candidates(text, inherited):
    marks = [(m.start(), int(m[1])) for m in LEAF.finditer(text)]
    maths, problems = scan(text)
    if problems:
        raise ValueError('Unclosed or malformed math: ' + repr(problems))
    result = []
    for math in maths:
        raw = math.group()
        excluded = excluded_math_ranges(raw)
        consumed_to = 0
        for m in CANDIDATE.finditer(raw):
            if m.start() < consumed_to: continue
            protected = [x for x in excluded if x[0] <= m.start() < x[1]]
            if protected:
                # The inventory must report, never transform, prose punctuation.
                if protected[0][2] == 'text argument':
                    raise ValueError('Target-shaped token in text argument: ' + raw)
                continue
            token = m.group()
            start, end = m.span()
            special = False
            if token.startswith("'"):
                family = 'p' + str(len(token))
                atom = r'\prime' * len(token)
                # LaTeX pr@@@t consumes a following superscript argument into
                # the SAME field opened by the active apostrophe.
                if end < len(raw) and raw[end] == '^':
                    j = end + 1
                    while j < len(raw) and raw[j].isspace(): j += 1
                    if raw[j] == '{':
                        stop = group_end(raw, j)
                        argument = raw[j + 1:stop - 1]
                    elif raw[j] == '\\':
                        stop = COMMAND.match(raw, j).end()
                        argument = raw[j:stop]
                    else:
                        stop, argument = j + 1, raw[j]
                    end = stop
                    atom += argument
                    special = True
                replacement = '^{' + atom + '}'
            elif token == '^0':
                family, replacement = 'zero', '^{0}'
            elif token == r'^\circ':
                family, replacement = 'ring', r'^{\circ}'
            elif token == r'^{\circ}':
                family, replacement = 'ring-retained', token
            elif token == r'^\prime':
                family, replacement = 'prime-brace', r'^{\prime}'
            else:
                raise AssertionError(token)
            absolute = math.start() + start
            page = locate_page(marks, inherited, absolute)
            if page is None: raise ValueError('Missing source page')
            sec = section(page)
            proof_family = 'p1' if family == 'prime-brace' else family
            if family == 'ring-retained' and page not in PROOF_PAGES.get(sec, {}).get('ring-retained', []):
                proof_family = 'ring'
            if proof_family not in PROOF_PAGES.get(sec, {}):
                raise ValueError('No scan reading for ' + repr((page, sec, family)))
            result.append(dict(start=absolute, end=math.start()+end,
                               old=raw[start:end], new=replacement, family=family,
                               page=page, section=sec, special=special,
                               math_start=math.start(), math_end=math.end()))
            consumed_to = end
    return result, marks[-1][1] if marks else inherited


def record_changed(rel, reason):
    path = OUT / 'CHANGED_FILES.tsv'
    with path.open('r+', newline='') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        reader = csv.DictReader(f, delimiter='\t')
        fields, rows = reader.fieldnames, list(reader)
        hit = [r for r in rows if r['path'] in (rel, 'repo/' + rel)]
        if len(hit) > 1: raise ValueError('Duplicate changed path: ' + rel)
        if hit:
            if reason not in hit[0]['why']:
                hit[0]['why'] += '; ' + reason
        else:
            rows.append({'path': 'repo/' + rel, 'new or changed': 'changed', 'why': reason})
        f.seek(0); f.truncate()
        writer = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)


def apply_local_beta():
    evidence = (r'The primary scan shows the curled head and closed lower bowl in all '
                r'fifteen local beta signs: three in \(ptt+quu\), six in the beta-square '
                r'equality, three in the cross-product equality, and three in the '
                r'next-page list. Native crops I362-beta-term1/2/3, I362-beta-squares, '
                r'I362-beta-cross, I363-beta-list. N102 maps this visible form to \(\varbeta\).')
    for edition, (base, main, ledger) in EDITIONS.items():
        rel = base + ('/continuation_native362_483/body.tex' if edition == 'original'
                      else '/sections/fifth_section_297.tex')
        path = active_path(rel)
        text = read_source(path)
        start = text.index('ptt+quu')
        if edition == 'original':
            stop = text.index(r'\Article{298}', start)
        else:
            stop = len(text)
        scope = text[start:stop]
        if len(re.findall(r'\\beta\b', scope)) != 15:
            raise ValueError('Local beta scope is not fifteen unchanged tokens: ' + rel)
        edits, rows = [], []
        for math in scan(text)[0]:
            if math.end() <= start or math.start() >= stop: continue
            before = math.group()
            count = len(re.findall(r'\\beta\b', before))
            if not count: continue
            after = re.sub(r'\\beta\b', lambda _: r'\varbeta', before)
            page = 362 if math.start() < text.index(r'\SourceLeaf{363}', start) else 363
            rows.append({'volume': 'I', 'scan page': str(page), 'file': rel,
                         'line': str(text.count('\n', 0, math.start()) + 1),
                         'before': before, 'after': after, 'kind': 'source glyph correction',
                         ('what the scan shows' if edition == 'original' else 'why'):
                         evidence + ' This exact fragment has ' + str(count) + ' beta tokens.',
                         'place': 'P0514'})
            edits.append((math.start(), math.end(), after))
        assert len(rows) == 3
        for a, b, after in reversed(edits):
            text = text[:a] + after + text[b:]
        target = OUT / 'repo' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode('utf-8'))
        append_tsv(ledger, rows)
        record_changed(rel, 'C3 P0514: fifteen scan-verified curly beta glyphs at I362–363')
        print(edition, '15 beta tokens; 3 exact changed fragments', rel)
    event('P0514', WORKER, evidence + ' Corrected in the original, English and German.')


def inspect(prior=None):
    proposed = {}
    for edition in EDITIONS:
        inherited = None
        counts, persection, changed_files = collections.Counter(), collections.Counter(), []
        specials = []
        for rel in input_files(edition):
            text = read_source(active_path(rel))
            found, inherited = candidates(text, inherited)
            counts.update(x['family'] for x in found)
            for x in found:
                persection[x['section'], x['family']] += 1
                if x['special']:
                    specials.append((rel, x['page'], x['old'], x['new']))
            if any(x['old'] != x['new'] for x in found): changed_files.append(rel)
            proposed[edition, rel] = (text, found)
        print(edition, 'candidate counts', dict(counts))
        print(edition, 'files with proposed changes', len(changed_files))
        print(edition, 'section counts', dict(persection))
        print(edition, 'combined superscripts', specials)
        reconstructed = counts.copy()
        for r in (prior or {}).get(edition, []):
            reconstructed.update(token_family(x.group()) for x in CANDIDATE.finditer(r['before']))
            reconstructed.subtract(token_family(x.group()) for x in CANDIDATE.finditer(r['after']))
        reconstructed = {k: v for k, v in reconstructed.items() if v}
        if reconstructed != EXPECTED:
            raise ValueError('Current candidate count changed; inspect it: ' + edition)
    return proposed


def canonical(family):
    if family.startswith('p') and family[1:].isdigit():
        return '^{' + r'\prime' * int(family[1:]) + '}'
    return {'zero': '^{0}', 'ring': r'^{\circ}', 'ring-retained': r'^{\circ}'}[family]


def notation_row(family):
    if family == 'p1': return 'N004'
    if family == 'p2': return 'N005'
    if family.startswith('p'): return 'N006'
    return 'N001' if family == 'zero' else 'N002'


def printed_form(family):
    if family.startswith('p'):
        return str(int(family[1:])) + ' slanted prime strokes at the printed side of the base'
    if family == 'zero':
        return 'raised zero: elongated oval; power, index and enumeration functions retained'
    return 'raised compact ring form; enumeration and internal-reference positions retained'


def family_evidence(family, sec):
    pages = ', '.join(map(str, PROOF_PAGES[sec][family]))
    if family.startswith('p'):
        n = int(family[1:])
        return (sec + ': ' + str(n) + ' separate slanted prime strokes read on scans ' + pages +
                '. The active apostrophe expansion and explicit prime atoms have the same '
                'superscript field, stroke count and base; left primes keep their empty base. '
                'See CHEATSHEET/cases/G016/case.md and the 21-pair TeX node-list proof.')
    if family == 'zero':
        return (sec + ': raised-zero forms read on scans ' + pages +
                '. The tall oval at scan63 and the grey scan195 t/u index contours provide '
                'the type comparison; original power, index and enumeration uses stay in place. '
                'Braces group the same one-token zero superscript.')
    return (sec + ': compact raised closed-ring forms read on scans ' + pages +
            '. The grey scan195 enumerator is shorter and rounder than that page\'s index zeros. '
            'No angular meaning is assigned. Braces group the same ring atom.')


def file_hash(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while chunk := f.read(1024 * 1024): h.update(chunk)
    return h.hexdigest()


def apply_family(family, prior=None):
    """One actual family operation; all three editions are edited before its rows settle."""
    target_families = {family, 'prime-brace'} if family == 'p1' else {family}
    stats, total_fragments = collections.Counter(), collections.Counter()
    for edition, rows in (prior or {}).items():
        for r in rows:
            if r['place'] == IDS[family][0]:
                n = int(re.search(r'This exact fragment changes (\d+) occurrence',
                                  r.get('what the scan shows', r.get('why', '')))[1])
                stats[edition, section(int(r['scan page']))] += n
                total_fragments[edition] += 1
    for edition, (_, _, ledger) in EDITIONS.items():
        inherited = None
        for rel in input_files(edition):
            raw_bytes = active_path(rel).read_bytes()
            text = raw_bytes.decode('utf-8')
            found, inherited = candidates(text, inherited)
            selected = [x for x in found if x['family'] in target_families]
            if not selected: continue
            blocks = collections.defaultdict(list)
            anchors = list(LEAF.finditer(text))
            for x in selected:
                start, end = x['math_start'], x['math_end']
                for anchor in anchors:
                    if start < anchor.start() < x['start']:
                        start = anchor.end()
                    elif x['start'] < anchor.start() < end:
                        end = anchor.start()
                        break
                blocks[start, end].append(x)
                stats[edition, x['section']] += 1
            changed, rows = [], []
            for (start, end), items in sorted(blocks.items()):
                before = text[start:end]
                after = before
                for x in sorted(items, key=lambda x: x['start'], reverse=True):
                    a, b = x['start'] - start, x['end'] - start
                    assert after[a:b] == x['old']
                    after = after[:a] + x['new'] + after[b:]
                assert before != after
                if len({x['page'] for x in items}) != 1:
                    raise ValueError('Per-leaf fragment crosses source leaves: ' + rel)
                x = items[0]
                why = family_evidence(family, x['section'])
                why += ' This exact fragment changes ' + str(len(items)) + ' occurrence(s).'
                if any(z['special'] for z in items):
                    why += (r' Scan468 shows the prime beside the raised letters in '
                            r'\(p^{\prime\mathrm{ti}}\); the kernel merges the following '
                            r'superscript argument into that same field.')
                rows.append({'volume': 'I', 'scan page': str(x['page']), 'file': rel,
                             'line': str(text.count('\n', 0, start) + 1),
                             'before': before, 'after': after, 'kind': 'notation',
                             ('what the scan shows' if edition == 'original' else 'why'): why,
                             'place': IDS[family][0]})
                changed.append((start, end, after))
            # The entire output is the unchanged gaps plus the recorded exact math fragments.
            pieces, pos = [], 0
            for start, end, after in changed:
                pieces.extend((text[pos:start], after)); pos = end
            pieces.append(text[pos:])
            result = ''.join(pieces)
            inverse, pos, delta = [], 0, 0
            for start, end, after in changed:
                new_start = start + delta
                assert result[new_start:new_start + len(after)] == after
                inverse.extend((result[pos:new_start], text[start:end]))
                pos = new_start + len(after)
                delta += len(after) - (end - start)
            inverse.append(result[pos:])
            assert ''.join(inverse) == text
            assert hashlib.sha256(''.join(inverse).encode('utf-8')).digest() == hashlib.sha256(raw_bytes).digest()
            target = OUT / 'repo' / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(result.encode('utf-8'))
            append_tsv(ledger, rows)
            record_changed(rel, 'C3 I notation: scan-read section mappings N001/N002/N004–N006')
            total_fragments[edition] += len(rows)
    for edition in EDITIONS:
        expected = EXPECTED[family] + (EXPECTED['prime-brace'] if family == 'p1' else 0)
        if sum(n for (ed, _), n in stats.items() if ed == edition) != expected:
            raise ValueError('Family did not apply to the expected current occurrences: ' + family)
    rows = []
    for (edition, sec), n in stats.items():
        rows.append({'volume': 'I', 'edition': edition, 'section': sec,
                     'printed sign': printed_form(family),
                     'the scan pages looked at': ', '.join(map(str, PROOF_PAGES[sec][family])),
                     'the LaTeX form': canonical(family), 'the row of NOTATION.tsv': notation_row(family),
                     'occurrences changed': str(n), 'place ids': ' '.join(IDS[family])})
    append_tsv('NOTATION_APPLIED.tsv', rows)
    event(IDS[family][0], WORKER,
          'Applied the native-scan section mapping in all three active editions. '
          + repr(dict(stats)) + '; exact changed math fragments by edition ' + repr(dict(total_fragments)) +
          '. Recorded unchanged gaps were reconstructed exactly; no prose, control definitions '
          'or unselected mathematical token was edited.', 'computation or formal certificate')
    print('APPLIED', family, dict(stats), 'exact fragments', dict(total_fragments))
    return stats, total_fragments


PLACE_READINGS = {
    'P0514': r'In the display on scan362 the middle square contains one raised slanted stroke on each of \(\alpha\) and the curly beta; the final square has two. The adjacent gathered equations and the scan363 list show fifteen curled-head, closed-bowl betas, now \(\varbeta\). The single-prime family, including the existing unbraced explicit prime atoms, is applied with its original placement.',
    'P0568': r'The last square of the scan362 identity has exactly two separately raised strokes after both \(\alpha\) and the curly beta, giving \((\alpha^{\prime\prime}t+\varbeta^{\prime\prime}u)^2\). The double-prime section mappings preserve both strokes and the surrounding sum.',
    'P0620': r'The class paragraph on scan375 visibly names \(C^{\prime\prime\prime}\) with three rising slanted marks to the right of the capital. The SectionV sample on scan132 independently supplies the same three-stroke form in the ordered \(F\)-sequence.',
    'P0659': r'The first member of the marked three-member line on scan383 is \(V^{\prime\prime\prime\prime}\): four short oblique strokes stand above and to the right of \(V\). The following members visibly continue the counts to five and six; no stroke is absorbed into a quotation mark.',
    'P0678': r'The middle member of the scan383 sequence has five oblique upper-right strokes, \(V^{\prime\prime\prime\prime\prime}\), between its four-stroke and six-stroke neighbors. The corresponding fifth-index term in the scan160 calculation supplies a separate setting of this count.',
    'P0690': r'The rightmost member of the scan383 sequence carries six slanted strokes above \(V\), followed by punctuation outside that superscript. The scan160 terminal \(h\)-value also has six strokes and the value zero, so the exact six-atom form is retained through the section.',
    'P0699': r'At the top of scan179 the left-hand mark on the row \((-10,7,3)\) precedes \(f\). The principal image joins the first two strokes; grey leaf184 shows seven separate oblique strokes, followed in the next rows by six and five. The transcription keeps the empty left base and all seven prime atoms.',
    'P0752': r'The start of the powers on scan421 reads \(1(=r^{0}),r,rr,\ldots\). The mark above \(r\) has an elongated closed zero outline, heavier at the vertical sides. The SectionIII and SectionV zero uses were separately inspected, including the elongated enumeration mark on scan63 and the grey scan195 index-zero comparison.',
    'P0702': r'The opening paragraph of scan459 has three compact raised closed marks after its enumeration numerals \(1,2,3\), with sectionem and extractionem in the surrounding prose. They are encoded as \(1^{\circ},2^{\circ},3^{\circ}\), retaining their enumeration positions; the earlier SectionV settings were checked individually.',
    'P0737': r'The first case of article246 on scan273 has a compact raised ring after \(1\), before the words Si p est divisor. The six existing braced ring occurrences at scans273–274 already use the selected form \(^{\circ}\); their source text receives no physical edit.',
    'P0512': r'The quoted Latin formula in the German closing note on scan482 begins \(a^{\prime}pRh\); another one-stroke mark follows the later \(a\). After the P0514 family operation, the English counterpart was read from its current bytes and contains the corresponding explicit single-prime atoms. This duplicate census item makes no further edit.',
    'P0513': r'On scan482 the third quoted expression \(\pm aa^{\prime}hRp\) places one oblique stroke after its second \(a\), while the surrounding German prose has its own punctuation. The German target was inspected after P0514 supplied the identical prime field; this item introduces no additional source or target change.',
    'P0566': r'The opening theorem of article159 on scan131 passes from \(F\) through \(F^{\prime}\) to \(F^{\prime\prime}\); the final capital has two separate elevated strokes. The missing scan locator is131, recovered from the active input sequence. The English target now shows the two-atom result already applied under P0568.',
    'P0567': r'The last displayed class name in article159\'s opening statement on scan131 is \(F^{\prime\prime}\), with both strokes on its right. The German file\'s inherited source marker resolves the census\'s empty page field to131. Its current double-prime spelling was inspected after the P0568 operation and requires no further edit.',
    'P0618': r'The ordered capital sequence in the scan132 line ends \(F,F^{\prime},F^{\prime\prime},F^{\prime\prime\prime}\); the terminal mark contains three oblique strokes. The English counterpart inspected after P0620 retains this order and contains three explicit prime atoms at that terminal capital.',
    'P0619': r'In the scan132 sequence the fourth capital \(F\) bears three distinct upper-right strokes; they are followed by the sentence\'s own punctuation. The German rendering\'s current source, inspected after P0620, has exactly \(F^{\prime\prime\prime}\). No second physical change is attributed to this duplicate census item.',
    'P0657': r'Article171 on scan151 includes \(a^{\prime\prime\prime\prime}=(b^{\prime\prime\prime}b^{\prime\prime\prime}+D)/a^{\prime\prime\prime}\). Four strokes are printed on the left-hand \(a\), and three on each indicated neighbor. The active input context supplies the formerly absent scan151 locator; the English four-prime spelling is the completed P0659 result.',
    'P0658': r'The iterative equation near the bottom of scan151 gives its new \(a\)-term four oblique upper-right strokes, with the preceding \(b\)-terms carrying three each. After P0659, the German target\'s current equation preserves these separate counts. Its empty census page field is resolved to151, and no new text edit is made for this row.',
    'P0676': r'In the numerical \(h\)-line on scan160 the penultimate term is \(h^{\prime\prime\prime\prime\prime}=-1\); five upper-right strokes precede the equals sign. The English current file was checked after P0678 and retains those five atoms and the negative unit value.',
    'P0677': r'The scan160 calculation puts five slanted strokes over the \(h\) whose value is \(-1\), between the four-stroke value \(-3\) and the six-stroke value zero. The German target inspected after the P0678 family operation has this exact five-prime exponent and makes no additional change here.',
    'P0688': r'The rightmost \(h\)-value in the scan160 calculation is zero and its \(h\) carries six short slanted strokes. The close-up separates the full run from the adjacent equals sign. The English source now has six explicit prime atoms from P0690, which this duplicate item verifies without another edit.',
    'P0689': r'At the end of the scan160 \(h\)-sequence, six strokes occur before the terminal \(=0\), after the five-stroke term valued \(-1\). The German counterpart was inspected after P0690; the six-atom grouping preserves that boundary and all neighboring values.',
    'P0697': r'The scan179 table\'s first row places its seven strokes to the left of \(f\), on the row \((-10,7,3)\). Grey leaf184 separates the two touching strokes of the primary scan. After P0699 the English target has the empty left base with seven explicit prime atoms; this already-applied result needs no further edit.',
    'P0698': r'Grey leaf184, corresponding to scan179, clearly separates seven marks before the first-row \(f\), while the next row has six before its own \(f\). The German current source was inspected after P0699 and keeps that seven-to-six descent on the left side, with no additional physical mutation.',
    'P0750': r'The parenthetical reference on scan139 ends with supra followed by \(3^{0}\); the small raised contour is an elongated oval with weighted sides. The English counterpart inspected after P0752 retains that zero glyph and the same reference, with only the already-completed superscript grouping.',
    'P0751': r'After supra in the scan139 parenthesis, the raised mark beside \(3\) has the tall closed outline read as the zero form, rather than assigning its form from the reference\'s meaning. The German current bytes were inspected after P0752 and show \(3^{0}\); no further edit is recorded here.',
    'P0700': r'The first case on scan185 begins with \(1^{\circ}\) before Si and the Fraktur coefficient condition. Its compact closed raised contour is also visible in the following case labels. The English current form was inspected after the P0702 ring-family operation and needs no additional edit.',
    'P0701': r'In article193 on scan185, a compact raised ring sits beside the first enumeration numeral and the next line gives the case\'s coefficient relations. After P0702, the German counterpart has the braced form \(1^{\circ}\). This census duplicate records the resulting form without a second physical change.',
    'P0735': r'The scan273 first case has a raised compact ring next to \(1\), and the second case on that page repeats the contour beside \(2\). The English source already encodes both with \(^{\circ}\); its six braced examples across scans273–274 were inspected and remain as they stand.',
    'P0736': r'The six case and reference marks across scans273–274 are compact raised closed forms; the scan274 reference \((1^{\circ})\) keeps its parentheses. The German counterpart\'s already-braced ring tokens were read at these locations and are retained with zero occurrences changed.',
}


def inspect_and_record_places():
    source_places = places()
    for family, ids in IDS.items():
        original, english, german = ids
        order = (original, english, german)
        for index, pid in enumerate(order):
            item = source_places[pid]
            current = read_source(active_path(item['file (under repo/)']))
            page = {'P0566': 131, 'P0567': 131, 'P0657': 151, 'P0658': 151}.get(pid)
            needle = canonical(family)
            # Inspect the canonical token at the actual recorded example line.
            line = int(item['line'])
            lines = current.splitlines()
            window = '\n'.join(lines[max(0, line-3):line+3])
            if needle not in window:
                raise ValueError('Canonical example not at recorded place: ' + pid)
            altered = index == 0 and family != 'ring-retained'
            evidence = PLACE_READINGS[pid].replace("\\'", "'")
            evidence = re.sub(r'\b(scan|article|leaf)(\d+)', r'\1 \2', evidence)
            evidence = re.sub(r'\bSection([IVX]+)\b', r'Section \1', evidence)
            evidence = evidence.replace('is131', 'is 131').replace('to131', 'to 131').replace('to151', 'to 151')
            add_place(pid, evidence,
                      'notation applied' if altered else 'right as it stands',
                      'carried into English and German' if altered else 'nothing changed',
                      WORKER, page=page)


def apply_notation():
    already = {r['id'] for r in read_tsv('PLACES_DONE.tsv')}
    if already.intersection(PLACE_READINGS):
        raise ValueError('A notation place already has its completed row; do not reapply.')
    recovered_hashes = resume_first_family()
    prior = prior_notation_rows()
    proposed = inspect(prior=prior)
    before_hashes = {rel: file_hash(active_path(rel)) for (ed, rel), (text, found) in proposed.items()
                     if any(x['old'] != x['new'] for x in found)}
    before_hashes.update(recovered_hashes)
    if '### C3 I notation: shared census items and exact changes' not in (OUT/'OPEN_DECISIONS.md').read_text():
      append_markdown('OPEN_DECISIONS.md',
        '\n\n### C3 I notation: shared census items and exact changes\n\n'
        'Each sign family occurs as three census items, one per edition. The operation is '
        'performed once under the original-edition item, with exact counterpart changes in '
        'both translation ledgers. After that operation the English and German census examples '
        'are inspected in their resulting current text and recorded as right as they stand, '
        'with no additional physical edit. NOTATION_APPLIED associates all three ids with '
        'the same section decision. This avoids counting one physical change more than once. '
        'The six already-braced rings in each edition are retained after actual scan reading. '
        'Root approved these family groups: ' + repr(IDS) + '.\n\n'
        'The principal scan195 makes the index-zero contour nearly round. Grey leaf200 '
        'shows the t/u zero indices elongated with weighted sides and the case mark shorter '
        'and rounder. Native scan63 separately shows an elongated zero in an enumeration. '
        'These visible forms govern N001/N002; grammatical use does not assign a glyph. '
        'No cause is asserted for the witness-image shape difference.\n')
    all_stats, fragments = {}, collections.Counter()
    for family in ('p1','p2','p3','p4','p5','p6','p7','zero','ring'):
        stats, rows = apply_family(family, prior=prior)
        all_stats[family] = stats
        fragments.update(rows)
    # The canonical ring form was read before any operation and is unchanged here.
    retained = collections.Counter()
    for (edition, rel), (text, found) in proposed.items():
        for x in found:
            if x['family'] == 'ring-retained': retained[edition, x['section']] += 1
    append_tsv('NOTATION_APPLIED.tsv', [
        {'volume': 'I', 'edition': ed, 'section': sec,
         'printed sign': 'already-braced compact ring in case labels and their reference',
         'the scan pages looked at': '273, 274', 'the LaTeX form': r'^{\circ}',
         'the row of NOTATION.tsv': 'N002', 'occurrences changed': '0',
         'place ids': ' '.join(IDS['ring-retained'])}
        for (ed, sec), n in retained.items() if n == 6])
    append_tsv('NOTATION_APPLIED.tsv', [
        {'volume': 'I', 'edition': ed, 'section': 'Sectio V: local article297 paragraph',
         'printed sign': 'curled-head, closed-bowl variant beta at the marked equation and continuation',
         'the scan pages looked at': '362, 363', 'the LaTeX form': r'\varbeta',
         'the row of NOTATION.tsv': 'N102', 'occurrences changed': '15', 'place ids': 'P0514'}
        for ed in EDITIONS])
    append_tsv('VARIANTS.tsv', [
        {'volume': 'I', 'scan page': '179', 'place': 'first table row, seven left primes before f',
         'principal visible': 'The first two of seven slanted strokes touch in the binary image.',
         'other witness': 'IA:werkecarlf01gausrich leaf184, I_grey_leaf0184_p174.jpg',
         'other reading': r'\({}^{\prime\prime\prime\prime\prime\prime\prime}f\) with seven separately visible strokes.',
         'decision': 'Keep the seven left prime atoms; the grey separates the touching strokes.',
         'place id': 'P0699'},
        {'volume': 'I', 'scan page': '195', 'place': 't/u initial indices and first enumerator',
         'principal visible': 'The raised t/u marks and enumerator appear nearly round at native resolution.',
         'other witness': 'IA:werkecarlf01gausrich leaf200, I_grey_leaf0200_p190.jpg',
         'other reading': 'The index marks have elongated, side-weighted zero contours; the enumerator is shorter and rounder.',
         'decision': r'Use \(^{0}\) for the read index zeros and \(^{\circ}\) for the compact ring form. No image-processing cause is inferred.',
         'place id': 'P0752'}])
    # Read the completed targets only after the actual source-and-target operations.
    inspect_and_record_places()
    remaining = collections.Counter()
    for edition in EDITIONS:
        inherited = None
        for rel in input_files(edition):
            found, inherited = candidates(read_source(active_path(rel)), inherited)
            remaining.update((edition, x['family']) for x in found)
    if any(f != 'ring-retained' for ed, f in remaining):
        raise ValueError('A noncanonical candidate remains: ' + repr(remaining))
    if any(remaining[ed, 'ring-retained'] != 18 for ed in EDITIONS):
        raise ValueError('Wrong number of final compact-ring forms: ' + repr(remaining))
    receipt = '\n\n## Applied-file receipt\n\n'
    receipt += ('The following hashes delimit the actual notation operation. The before values '
                'already include all released translation and local glyph corrections. No source '
                'snapshot copies were made. Exact changed LaTeX fragments are in the three '
                'CHANGES ledgers.\n\n| File | Before SHA-256 | After SHA-256 |\n|---|---|---|\n')
    for rel, old_hash in before_hashes.items():
        receipt += '| ' + rel + ' | ' + old_hash + ' | ' + file_hash(active_path(rel)) + ' |\n'
    receipt += '\nExact notation fragments by edition: ' + repr(dict(fragments)) + '.\n'
    receipt += 'Final candidate scan: ' + repr(dict(remaining)) + '.\n'
    case = OUT / 'knowledge/CHEATSHEET/cases/G016/case.md'
    with case.open('a') as f: f.write(receipt)
    event('C3-I-NOTATION-COMPLETE', WORKER,
          'The nine family operations are applied; all30 census examples were inspected in '
          'the resulting text. There are no literal math-prime runs, unbraced explicit primes, '
          'unbraced zeros or unbraced rings left in the active Volume I body graph. Each edition '
          'has18 braced ring forms. Exact notation fragment counts: ' + repr(dict(fragments)) +
          '. Independent scan-check assignments remain for root to record.',
          'computation or formal certificate')
    print('COMPLETE NOTATION', 'fragments', dict(fragments), 'remaining', dict(remaining))


def inverse_file(text, rows):
    last_family, limit = None, len(text) + 1
    for r in reversed(rows):
        if r['place'] != last_family:
            last_family, limit = r['place'], len(text) + 1
        lines = [0] + [m.end() for m in re.finditer('\n', text)]
        n = int(r['line']); lo = lines[n-1]
        hi = lines[n] if n < len(lines) else len(text) + 1
        positions, pos = [], text.find(r['after'], lo)
        while pos >= 0 and pos < min(hi, limit):
            positions.append(pos); pos = text.find(r['after'], pos + 1)
        if not positions: raise ValueError('Missing inverse fragment: ' + repr((r['file'], n, r['place'])))
        pos = positions[-1]
        text = text[:pos] + r['before'] + text[pos + len(r['after']):]
        limit = pos
    return text


def forward_file(text, rows):
    last_family, low = None, 0
    for r in rows:
        if r['place'] != last_family:
            last_family, low = r['place'], 0
        lines = [0] + [m.end() for m in re.finditer('\n', text)]
        n = int(r['line']); lo = max(lines[n-1], low)
        hi = lines[n] if n < len(lines) else len(text) + 1
        pos = text.find(r['before'], lo)
        if pos < 0 or pos >= hi:
            raise ValueError('Missing forward fragment: ' + repr((r['file'], n, r['place'])))
        text = text[:pos] + r['after'] + text[pos + len(r['before']):]
        low = pos + len(r['after'])
    return text


def prior_c3_reference(text, rows, newline_mode):
    if newline_mode == 'lf': text = text.replace('\r\n', '\n')
    for r in rows:
        before, after = r['before'], r['after']
        if '\r\n' not in text:
            before, after = before.replace('\r\n', '\n'), after.replace('\r\n', '\n')
        lines = [0] + [m.end() for m in re.finditer('\n', text)]
        n = int(r['line']); lo = lines[n-1] if n <= len(lines) else 0
        hi = lines[n] if n < len(lines) else len(text) + 1
        pos = text.find(before, lo)
        if pos < 0 or pos >= hi:
            pos = text.find(before)
            if pos < 0 or text.find(before, pos+1) >= 0:
                return None
        text = text[:pos] + after + text[pos+len(before):]
    return text


def finish_receipt():
    """Read-only source certificate; write only the case receipt and check event.

    This recovers the first full operation's preimage hashes after a post-mutation
    inventory guard interrupted the final receipt. It also checks the recovery
    against the supplied C2 overlay and each other C3 correction, independently
    of the notation inverse. It creates no copies of source files.
    """
    family_ids = {x[0] for x in IDS.values()}
    oldzip = ROOT.parent / 'upload/GAUSS_STANDARD_CHECK_C2_edition_files.zip'
    receipts, counts = [], collections.Counter()
    with zipfile.ZipFile(oldzip) as z:
        members = set(z.namelist())
        for edition, rows in prior_notation_rows().items():
            byfile = collections.defaultdict(list)
            for r in rows: byfile[r['file']].append(r)
            allrows = read_tsv(EDITIONS[edition][2])
            for rel, changes in byfile.items():
                current = read_source(active_path(rel))
                preimage = inverse_file(current, changes)
                assert forward_file(preimage, changes) == current
                member = 'out/repo/' + rel
                reference = z.read(member).decode('utf-8') if member in members else read_source(ROOT/'repo'/rel)
                others = [r for r in allrows if r.get('place') and r['file'].removeprefix('repo/') == rel
                          and not (r['place'] in family_ids and r.get('kind') == 'notation')]
                matches = []
                for mode in ('keep', 'lf'):
                    rebuilt = prior_c3_reference(reference, others, mode)
                    if rebuilt == preimage: matches.append(mode)
                if not matches:
                    raise ValueError('Inverse does not match C2 plus the other C3 records: ' + rel)
                assert [m.group() for m in LEAF.finditer(preimage)] == [m.group() for m in LEAF.finditer(current)]
                origin = 'supplied input' if preimage == reference else 'input plus other recorded C3 changes'
                counts[origin] += 1
                counts[edition] += 1
                receipts.append((rel, hashlib.sha256(preimage.encode('utf-8')).hexdigest(),
                                 hashlib.sha256(current.encode('utf-8')).hexdigest(), origin,
                                 'input newline bytes' if 'keep' in matches else 'earlier LF transport'))
    residual = collections.Counter()
    for edition in EDITIONS:
        inherited = None
        for rel in input_files(edition):
            found, inherited = candidates(read_source(active_path(rel)), inherited)
            residual.update((edition, x['family']) for x in found)
    assert dict(residual) == {(ed, 'ring-retained'): 18 for ed in EDITIONS}
    text = '\n\n## Applied-file receipt and final inventory\n\n'
    text += ('The notation operation is complete. Each edition has **8,955 changed notation '
             'occurrences in 4,372 exact changed math or per-leaf fragments**, plus the separately '
             'recorded fifteen local beta glyphs in three fragments. Its final active-input scan '
             'finds no literal math-prime runs, unbraced explicit primes, unbraced zeros or unbraced '
             'rings; each edition contains eighteen braced ring forms. Six were already canonical.\n\n')
    text += ('The first run stopped at its explicit cross-page-math guard. It had completed '
             '142 original fragments in twelve files. Those changes were retained; inherited CRLF '
             'bytes were restored, and the continuation read raw UTF-8 bytes. Math environments '
             'containing SourceLeaf markers were partitioned for ledger purposes at the existing '
             'marker boundaries; anchors themselves remained in unchanged gaps. No mathematical '
             'environment was restructured. The standalone beta option was also changed to raw-byte '
             'reads and writes, and the two local target beta files retain their input CRLF bytes.\n\n')
    text += ('A final inventory initially classified newly braced scan459 rings through the '
             'preexisting-canonical example list. Its guard was corrected to use the already-read '
             'ring evidence for their actual page. All source mutations and place records had '
             'already finished. This receipt was then reconstructed from the exact change rows '
             'without source copies. For every edited file, reversing and replaying the recorded '
             'fragments reproduces the current bytes exactly. Independently, the inverse matches '
             'the supplied C2 input plus the other recorded C3 changes, with the recorded/current '
             'newline convention. There are189 exact input preimages and15 preimages containing '
             'other C3 changes. All204 files preserve the full SourceLeaf token sequence.\n\n')
    text += '| File | Before SHA-256 | After SHA-256 | Preimage basis | Newline convention |\n|---|---|---|---|---|\n'
    for row in receipts: text += '| ' + ' | '.join(row) + ' |\n'
    text += '\nThe scan185 crop has the supplied-input restoration alias `../G006/I_s0185_ordinal_first.png`, '
    text += 'SHA-256 `d086ea27bef0481262a7e0a521c103760d78c00699c0ce441e72b4e031b59ba8`; '
    text += 'no duplicate input image is needed in a checkpoint.\n'
    text += ('\nN102 now lists Volume I source encoding and the fifteen local scan362/363 '
             'print-verified examples, with G016 and root’s G017 glyph proof as evidence. Its '
             'numerical census columns retain their earlier historical scope.\n')
    case = OUT / 'knowledge/CHEATSHEET/cases/G016/case.md'
    with case.open('a') as f: f.write(text)
    event('C3-I-NOTATION-HASH-RECEIPT', WORKER,
          'All204 edited files passed exact inverse and forward reconstruction.189 preimages '
          'match supplied C2 bytes and15 match those inputs plus the other recorded C3 corrections. '
          'Per-file SHA-256 pairs and newline conventions are in G016. SourceLeaf token sequences '
          'are identical before and after the notation operations. Final residual inventory is '
          + repr(dict(residual)) + '.', 'computation or formal certificate')
    print('HASH RECEIPT', dict(counts), 'actual residual', dict(residual))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply-beta', action='store_true')
    ap.add_argument('--apply-notation', action='store_true')
    ap.add_argument('--finish-receipt', action='store_true')
    args = ap.parse_args()
    if args.apply_beta:
        apply_local_beta()
    elif args.apply_notation:
        apply_notation()
    elif args.finish_receipt:
        finish_receipt()
    else:
        inspect(prior=prior_notation_rows())


if __name__ == '__main__':
    main()
