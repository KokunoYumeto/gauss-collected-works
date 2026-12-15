#!/usr/bin/env python3
"""Verified editorial bibliography for III; historical references are untouched."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'out'


def catalog():
    entries = []
    for name in ['III_historical_verified.json', 'common_verified.json',
                 'III_DLMF_Davis_verified.json']:
        entries.extend(json.loads((OUT / 'bibliography' / name).read_text())['entries'])
    entries.extend(e for e in json.loads((OUT / 'bibliography/VIII_historical_verified.json').read_text())['entries']
                   if e['key'] == 'gauss-werke-I-1870')
    assert len({e['key'] for e in entries}) == len(entries)
    assert len({e['label'] for e in entries}) == len(entries)
    for e in entries:
        assert '\n' not in e['tex'] and '\r' not in e['tex'], e['key']
        assert r'\nolinkurl' in e['tex'], e['key']
    return entries


def render_references(part=None, language='english'):
    entries = catalog()
    if part is not None and part != 1:
        omit = {'AR2026', 'D1964', 'AS1964', 'W1', 'PDM'}
        if part != 3:
            omit |= {'DG1866', 'MN1866'}
        entries = [e for e in entries if e['label'] not in omit]
    heading = 'Literaturverzeichnis' if language == 'german' else 'References'
    if part is None:
        head = (r'\clearpage\begingroup\raggedright\small' + '\n' +
                r'\section*{' + heading + '}\n' +
                r'\pdfbookmark[0]{' + heading + r'}{editorial-references}' + '\n')
    else:
        head = (r'\selectlanguage{english}' + '\n' + r'\chapter*{References}' + '\n' +
                r'\DepositChapterMarker{References}{deposit-references}' + '\n' +
                r'\markboth{References}{References}' + '\n' +
                r'\begingroup\raggedright\small' + '\n')
    return (head + r'\begin{description}' + '\n' +
            '\n\n'.join(r'\item[{\normalfont [' + e['label'] + ']}] ' + e['tex'] for e in entries) +
            '\n' + r'\end{description}\endgroup' + '\n')


def add_citations(text, language):
    """Append plain labels to added editorial paragraphs, never the source body."""
    lines = text.splitlines(keepends=True)
    result = []
    for line in lines:
        labels = []
        if ('Historical text:' in line or 'Historischer Text:' in line):
            labels.append('WIII')
        if re.search(r'Paul Taylor|Taylor[’s]|Taylors', line):
            labels.append('TL1983')
        if re.search(r'Maser|Masers', line) and 'Mascheroni' not in line:
            labels.append('M1889')
        if 'Morehead' in line or 'Hiltebeitel' in line:
            labels.append('MH1902')
        if 'Ulrich Görtz' in line:
            labels.append('GA2025, §3.1.1')
        if 'R. A. Askey' in line:
            labels.extend(['AR2026, §5.2(iii)', 'D1964, ch.6', 'AS1964'])
        if 'Historical calculations.' in line or 'Historische Berechnungen.' in line:
            labels.extend(['DG1866, art.31, p.154', 'MN1866, art.23, p.196'])
        if 'title vignette' in line or 'Titelvignette' in line:
            labels.extend(['W1', 'WIII', 'PDM'])
        if labels:
            marker = ' [' + '; '.join(dict.fromkeys(labels)) + ']'
            if marker not in line:
                newline = '\r\n' if line.endswith('\r\n') else '\n' if line.endswith('\n') else ''
                body = line[:-len(newline)] if newline else line
                if body.endswith(r'\par'):
                    body = body[:-4] + marker + r'\par'
                else:
                    body += marker
                line = body + newline
        result.append(line)
    return ''.join(result)


def changed(path, reason):
    import c3_records as r
    name = path.relative_to(OUT / 'repo').as_posix()
    rows = r.read_tsv('CHANGED_FILES.tsv')
    hits = [x for x in rows if x['path'] == name]
    if hits:
        assert len(hits) == 1, name
        if reason not in hits[0]['why']:
            r.update_row('CHANGED_FILES.tsv', 'path', name, {'why': hits[0]['why'] + '; ' + reason})
    else:
        r.append_tsv('CHANGED_FILES.tsv', {'path': name, 'new or changed': 'changed' if path.exists() else 'new', 'why': reason})


def install():
    import c3_records as r
    entries = catalog()
    bibliography = '% Bibliography of the added editorial citations.\n\n' + '\n\n'.join(
        '@' + e['type'] + '{' + e['key'] + ',\n' +
        ',\n'.join('  ' + k + ' = {' + str(v) + '}' for k, v in e['fields'].items()) + '\n}'
        for e in entries) + '\n'
    changes = []
    for language, base_name, entry_name in [
        ('original', 'original-language/volume-III', 'source.tex'),
        ('english', 'translations/volume_III/english', 'main.tex'),
        ('german', 'translations/volume_III/german', 'main.tex')]:
        base = OUT / 'repo' / base_name
        if language != 'original':
            notes = base / 'sections/translation_sources.tex'
            old = notes.read_bytes().decode('utf-8')
            new = add_citations(old, language)
            if new != old:
                changed(notes, 'C4 Telegram001: plain citations from added source/terminology paragraphs to verified end references; historical text unchanged')
                notes.write_bytes(new.encode('utf-8'))
                changes.append(str(notes.relative_to(OUT)))
        bib = base / 'CITATIONS.bib'
        if not bib.exists() or bib.read_text() != bibliography:
            changed(bib, 'C4 Telegram001: verified publication-level bibliography for actual added citations; replaces uncompiled production-granule metadata, with checking/provenance remarks kept in records')
            bib.write_text(bibliography)
            changes.append(str(bib.relative_to(OUT)))
        appendix = base / 'editorial_references/references.tex'
        appendix.parent.mkdir(exist_ok=True)
        new = render_references(language=language)
        if not appendix.exists() or appendix.read_text() != new:
            changed(appendix, 'C4 Telegram001: complete bibliographic-only references, using static labels and lawful primary-source URLs')
            appendix.write_text(new)
            changes.append(str(appendix.relative_to(OUT)))
        entry = base / entry_name
        old = entry.read_bytes().decode('utf-8')
        if r'\input{editorial_references/references.tex}' not in old:
            newline = '\r\n' if '\r\n' in old else '\n'
            assert old.count(r'\end{document}') == 1
            new = old.replace(r'\end{document}', r'\input{editorial_references/references.tex}' + newline + r'\end{document}')
            changed(entry, 'C4 Telegram001: append separate editorial References after the historical volume')
            entry.write_bytes(new.encode('utf-8'))
            changes.append(str(entry.relative_to(OUT)))
    result = {'files_changed': changes, 'entries': [{'key': e['key'], 'label': e['label']} for e in entries],
              'historical_text_changed': False, 'status': 'source integration complete; builds and rendered review pending'}
    (OUT / 'bibliography/III_integration.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    if changes:
        r.event('C4-BIBLIOGRAPHY-III-INTEGRATION', 'root',
                'Installed verified bibliography and static citations in added III apparatus, plus References after all three whole editions. Uncompiled inherited bibliography granules were superseded by verified publication-level entries; historical body and its citations unchanged. Builds/review pending. out/bibliography/III_integration.json.',
                'used and rechecked in this run')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    install()
