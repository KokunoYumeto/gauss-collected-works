#!/usr/bin/env python3
"""Narrow read-only replay of the exact III239 tokenizer risk on released I/II."""
import hashlib
import json
import re

from c3_records import ROOT, OUT, active_path, event, append_markdown

BROAD = re.compile(r'\\(?:circ|prime)(?=\w)(?![A-Za-z@])')
OMITTED = re.compile(r'\^\\(?:circ|prime)(?=\w)(?![A-Za-z@])')

def main():
    report = {'reason': 'III239 exposed a TeX control word followed by digits that a Unicode regular-expression word boundary omitted. This checks that exact unbraced-superscript risk in all active-overlay TeX files of released I/II.', 'volumes': {}}
    for vol in ['I', 'II']:
        paths = set()
        for base in [f'original-language/volume-{vol}', f'translations/volume_{vol}/english', f'translations/volume_{vol}/german']:
            for prefix in [ROOT/'repo', OUT/'repo']:
                folder = prefix/base
                if folder.exists():
                    paths.update(str(p.relative_to(prefix)) for p in folder.rglob('*.tex'))
        files, broad, omitted = [], [], []
        for rel in sorted(paths):
            b = active_path(rel).read_bytes()
            s = b.decode('utf-8')
            files.append({'file': rel, 'SHA-256': hashlib.sha256(b).hexdigest()})
            for pattern, target in [(BROAD, broad), (OMITTED, omitted)]:
                for m in pattern.finditer(s):
                    target.append({'file': rel, 'line': s.count('\n',0,m.start())+1, 'context': s[max(0,m.start()-40):m.end()+40]})
        report['volumes'][vol] = {'tex files': len(files), 'broad control-word/digit matches': broad, 'exact omitted unbraced-superscript matches': omitted, 'files': files}
    assert all(not d['exact omitted unbraced-superscript matches'] for d in report['volumes'].values())
    report['result'] = 'No exact omitted spelling in either released volume. Broad matches are retained in the report: they occur inside the already explicit braced combined superscripts, and do not match the omitted unbraced-superscript pattern.'
    (OUT/'analysis/c3_released_control_word_boundary_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({v: {'tex files': d['tex files'], 'broad matches': len(d['broad control-word/digit matches']), 'exact omitted matches':len(d['exact omitted unbraced-superscript matches'])} for v,d in report['volumes'].items()}))
    event('C3-I-II-CONTROL-WORD-BOUNDARY','root','Following III239 tokenizer discovery, checked all active-overlay .tex files in released I/II for the exact omitted unbraced superscript circ/prime immediately followed by a Unicode word character outside ASCII letters/@:0 occurrences. Broad control-word/digit matches are retained with their braced combined-superscript context. No source changes, native rereading, or new page credit. Exact file hashes in analysis/c3_released_control_word_boundary_audit.json.','computation or formal certificate')
    append_markdown('OPEN_DECISIONS.md','\n### Narrow control-word boundary audit after III239\n\nThe III inventory reader found one unbraced superscript control word directly before digits that the old regular-expression word boundary omitted. III now uses an explicit control-word boundary and retains its earlier census receipt. Root checked all active-overlay TeX files of the already released I/II for that exact omitted spelling: no occurrences. The broader search hits inside already braced combined superscripts are retained in the report. No earlier edition change or reading credit was needed. Evidence: `analysis/c3_released_control_word_boundary_audit.json`; reproducible script: `scripts/c3_released_control_boundary_audit.py`.\n')

if __name__ == '__main__':
    main()
