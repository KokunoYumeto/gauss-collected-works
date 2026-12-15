"""Retain root's actual bounded VI whole/reference comparisons, 14 Dec 2026.

This program records completed visible readings; it does not perform readings.
It checks the identities of the PDFs and actual opened render inputs first.
"""
from pathlib import Path
import json, hashlib, datetime

R = Path(__file__).resolve().parents[2]
WHO = 'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker root'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

views = json.loads((R/'_hexagon_VI_coverage/root_bridge_views.json').read_text())
notes = {
    'numeric_cells': (
        'refraction_190_195.tex', 155, 181,
        r'Both actual bands show the same Tafel II decimal cells, including \(7.7\), '
        r'\(3.7\), \(7.4\), \(6.7\), \(10.4\) and \(10.3\), with all decimal points '
        r'and cell boundaries intact. The global list of numeric gathering labels '
        r'had incorrectly licensed joining their digit tokens as if these cells '
        r'were letterspaced headings. The VI-local heading policy now excludes '
        r'all-numeric targets; this changes only normalization, not text or PDF bytes.'),
    'braces': (
        'osterfest_082_084.tex', 102, 121,
        r'Both actual bands visibly retain the braces around the two-row matrices '
        r'\(\begin{smallmatrix}M\\N\end{smallmatrix}\) and '
        r'\(\begin{smallmatrix}15+k-p-q\\4+k-q\end{smallmatrix}\), alongside the '
        r'\(3,4\), \(p,q\) and \(30,7\) pairs. The apparent whole-only tokens '
        r'\(n\) and \(o\) are font/extraction aliases of delimiters, not mathematical '
        r'letters in the source or a missing factor. The final reference copies '
        r'these delimiters as braces. No source or PDF is changed.'),
    'reviews_title': (
        'reviews_rohde_486_490a.tex', 1, 13,
        'Both actual bands show BEURTHEILUNGEN UND ANZEIGEN, NICHT EIGNER, and '
        'the deliberately spaced word S C H R I F T E N. The source writes that '
        'last heading literally with spaces, not with a textls command. The '
        'whole-source heading dictionary had joined it through a different '
        'earlier heading, while the selected reference had not. The VI-local '
        'policy recognizes this exact literal source heading and joins its '
        'letters consistently. It remains a counted heading, not removed furniture.'),
    'laplace_integral': (
        'review_connaissance1816_586b_591.tex', 72, 88,
        r'Both actual bands visibly retain \(1\times\int dV\), from \(V=0\) to '
        r'\(V=\sqrt{2D/(1+D/r)}\), on source leaf 588, printed page 583. '
        r'The whole-PDF extracted token \(R\) is the CMEX10 integral glyph alias; '
        r'the independent reference extracts the same visibly intact glyph as '
        r'\(\int\). No source factor is missing and no mathematical letter '
        r'\(R\) belongs to this expression. The separately opened paired view '
        r'also confirms identical surrounding prose, bounds and radical fractions.'),
}
for case in views:
    for v in case['views']:
        assert sha(R/v['PDF']) == v['PDF_sha256']
        assert sha(R/v['render']) == v['render_sha256']
    stem, lo, hi, note = notes[case['case']]
    source = R/'out/repo/original-language/volume-VI/edition-20261114/sections'/stem
    case.update(actual_view=True, read_by=WHO, what_was_seen=note,
                source_file=source.relative_to(R).as_posix(), source_SHA256=sha(source),
                source_lines=[lo,hi], source_text='\n'.join(source.read_text().splitlines()[lo-1:hi]))
    case['paired_bands_byte_identical'] = (case['views'][0]['render_sha256'] ==
                                          case['views'][1]['render_sha256'])
diagnostic = json.loads((R/'_hexagon_VI_coverage/whole_reference_diagnostic.json').read_text())
original = diagnostic['original']
assert original['whole_only'].get('n') == 1 and original['whole_only'].get('o') == 1
assert original['whole_only'].get('R') == 1
assert not any(k.isdigit() or k == 'SCHRIFTEN' for k in original['whole_only'])
out = {
    'volume':'VI', 'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'reviewer':WHO, 'status':'root-owned comparisons complete', 'cases':views,
    'scope':'Eight actually opened bounded PDF bands in four whole/reference pairs; '
            'the integral pair was also opened together on one labeled sheet. '
            'No native-scan or whole-source-page reading credit.',
    'remaining_bridge_class': {
        'language':'original', 'reference_minus_whole_tokens':{'n':-1,'o':-1,'R':-1},
        'reason':'The paired matrix delimiters and Laplace integral are intact in both '
                 'actual PDF views; only old whole-PDF font/extraction aliases differ.',
        'evidence_cases':['braces','laplace_integral']},
    'normalization_repairs': {
        'program':'out/scripts/c4_hexagon_VI_words.py',
        'raw_before_vectors':'out/hexagon/VI_evidence/before_source_guard_counter_vectors.json',
        'cases':['numeric_cells','reviews_title'],
        'effect':'VI-local word normalization only; edition text, builds and source selections unchanged.'},
    'fresh_original_counts':{'whole':original['whole_words'],'references':original['reference_words']},
    'other_bridge_evidence':'Original prose classes are independently retained by vi_german; '
                            'English and German classes by vi_english. Their complete balances '
                            'are incorporated into COVERAGE_VI.tsv.',
}
p = R/'out/hexagon/VI_evidence/root_bridge_findings.json'
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(p.relative_to(R),sha(p),p.stat().st_size)
