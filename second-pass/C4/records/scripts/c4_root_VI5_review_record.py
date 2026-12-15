"""Record root's completed actual VI.5 PDF reading, not an automated reading."""
from pathlib import Path
import csv, datetime, hashlib, json, sys
import fitz

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R/'out/scripts'))
import c3_records as rec
rec.WHO = 'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '
WHO = rec.WHO+'root'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

part = R/'out/hexagon/VI.5'
pdf = part/'VI.5.pdf'
assert sha(pdf) == 'a29f7a8cb562290b3c60c69e19fe17a5d170e073a5ad23c6156c3400dc10d0cc'
pages = [1,2,3,4,5,6,7,8,9,10,11,24,38,44,45,48,50,51,52,60,68,72,
         73,74,75,91,103,104,111,113,115,119,121,122,123,131,132,141,143,147,
         148,149,150,166,179,180,187,189,191,195,197,198,206,207,216,218,222,223,224]
assert len(pages) == 59 and len(set(pages)) == 59
notes = {}
def add(pp, why, note):
    for p in pp: notes[p] = (why, note)
add([1], 'Title and disclosure', 'The volume, Part 5 of 16, report title, three language links, AI-transcribed/AI-translated and No human review disclosures, model/settings credits and rights text are clear and inside the margins.')
add([2,3,4], 'All Contents pages', 'Every numbered Contents entry, continuation, dot leader and absolute page number is legible; long correspondence titles remain separated from their page numbers.')
add([5,6,7,8], 'Complete About section', 'Scope, sixteen-part sequence, witnesses, methods, check limits, human-source credits, rights and edition URL are legible, with clean list continuation.')
add([9,73,148], 'Language opening', 'The intended original German, English or modern German language opens at its own clearly typeset divider, with the correct Part 5 title.')
add([10,74,149], 'First body/source-note page', 'The opening report or inherited source note is complete, readable and correctly positioned after its language divider; no text is clipped.')
add([11,75,150], 'Juno sign and numerical tables', 'The Juno star-and-stem signs remain distinct in both coordinate headers. Dates, time units, degree and prime marks, signed residuals and numerical columns are legible and aligned.')
add([24,91,166], 'Distributed orbital and observational tables', 'The comet orbital elements and observational comparisons retain readable columns, signs, decimal digits, observer names and explanatory prose, with no overlapping or clipped cells.')
add([38,104,180], 'Pallas, Ceres and opposition signs', 'The diamond-and-cross Pallas sign, hooked Ceres sign and paired-circle opposition sign are individually visible in the same prose context; their baselines and neighboring text remain clear.')
add([103,179], 'Distributed orbital elements', 'The Pallas orbital-element rows and adjoining correspondence retain their epochs, decimal digits, primes and aligned labels without overflow.')
add([111,187], 'Pallas coordinate headers', 'Both coordinate headings carry a clear diamond-and-cross Pallas sign, distinct from the numerical primes and the table rules; the following letter remains readable.')
add([44,113,189], 'Vesta discovery altar in prose', 'The small drawn altar and flame in the naming account are visible within the prose, with clear base and upper strokes; neighboring letters and punctuation are not obscured.')
add([45,115,191], 'Vesta May-report coordinate marks', 'The two drawn altar forms in the right-ascension and declination headers are visible and separately placed above their numerical columns. The letter, date and tables fit their intended text area.')
add([48,119,195], 'Vesta second-elements inline mark', 'The inline drawn Vesta altar is present before the second-elements discussion. Orbital-element rows retain their values and columns; the original page also shows the following June table marks.')
add([121,197], 'Vesta June-report coordinate marks', 'The apparent-coordinate table has two visible drawn altar signs with intact bases and upper strokes; the mixed fraction and footnote in the following prose remain properly set.')
add([50], 'Vesta first elements and footnote', 'The orbital elements, degree and prime marks and long explanatory footnote are legible, with no collision at the page boundary. The following comparison table is reviewed on page 51.')
add([51,122], 'Vesta native291 comparison marks', 'The calculated-coordinate comparison has two separately drawn altar signs. All table columns, signs, blank cells and observer names remain distinct and inside the page.')
add([52,123], 'Vesta native292 comparison marks', 'The later comparison table retains its distinct altar signs in both calculated-coordinate headings, with readable residual signs, numerical cells and observer labels.')
add([198], 'Two consecutive Vesta comparison tables', 'Both comparison tables are visible on this page, including the separate native291 and native292 altar forms in their coordinate headings. Rows, signs and observer columns do not overlap.')
add([60,132,207], 'Vesta September coordinate marks and observed-time stroke', 'The Paris observation table retains its two distinct drawn altar marks and the special short time stroke in the first row. Dates, signed coordinate differences and the full sequence of rows remain clear.')
add([131,206], 'September report and orbital elements', 'The report opening and compact third-elements table are legible, with properly aligned numbers and intact degree, prime and decimal marks; the following observational table is reviewed separately.')
add([68,143,218], 'Vesta later inline altar and letter table', 'The later altar form is visible in the Milan-observation sentence, with intact base and flame strokes. The adjoining numerical reduction table and dated letter remain clear.')
add([141,216], 'Occultation prose and Greek letters', 'The two occultation entries retain readable Greek star designations, time superscripts and the following instrument/progress report, with ample clear margins.')
add([72,147,222], 'Language ending', 'The comet report closes at the intended part boundary. Its final prose and, in the translations, the preceding observation table are readable without lost lines or clipped characters.')
add([223,224], 'Complete References section', 'The witness and selected-work entry, named human credits, source URLs, edition link and rights entry remain legible across both final pages.')
assert set(notes) == set(pages)
contexts = []
doc = fitz.open(pdf)
for p in pages:
    render = R/f'_hexagon_review/VI.5/p{p:04}.png'
    # Bind the actual opened files to the current PDF, including supplementary pages.
    fresh = doc[p-1].get_pixmap(matrix=fitz.Matrix(130/72,130/72), alpha=False).tobytes('png')
    assert hashlib.sha256(fresh).hexdigest() == sha(render), p
    why, note = notes[p]
    contexts.append(dict(pdf_page=p, why=why, what_was_seen=note, actual_view=True,
                         read_by=WHO, render=render.relative_to(R).as_posix(),
                         render_sha256=sha(render), dpi=130, view='complete page'))
detail = R/'_hexagon_review/VI.5/p0191_date_detail.png'
detail_record = dict(pdf_page=191, clip=[280,110,475,145], scale=2, actual_view=True,
                    render=detail.relative_to(R).as_posix(), render_sha256=sha(detail),
                    what_was_seen='The complete date Braunschweig, den 8. Mai 1807. is visibly inside the page; the initial displayed full-page preview had made its right end hard to inspect. No PDF defect or change.')
out = dict(part='VI.5', UTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),
           reviewer=WHO, PDF_sha256=sha(pdf), PDF_pages=len(doc), PDF_bytes=pdf.stat().st_size,
           actual_full_page_views=len(pages), actual_detail_views=1, status='pass',
           unresolved_render_defects=[], scope='Actual layout and glyph review only; no native-scan or whole-source-page reading credit.',
           contexts=contexts, detail=detail_record)
receipt = R/'out/hexagon/VI_evidence/VI5_root_actual_contexts.json'
receipt.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
with (part/'RENDERED.tsv').open('w',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['pdf_page','why','what_was_seen'])
    for x in contexts: w.writerow([x['pdf_page'],x['why'],WHO+': '+x['what_was_seen']])
event='C4-VI5-RENDERED-root'
if not any(x['statement id']==event for x in rec.read_tsv('CHECK_EVENTS.tsv')):
    rec.event(event,'root',f'PASS: 59 actual full-page views at 130 dpi and one actual date detail; final PDF {sha(pdf)}. Retained receipt {receipt.relative_to(R)}, SHA-256 {sha(receipt)}. No unresolved layout/glyph defect and no source-page reading credit.')
print(receipt.relative_to(R), sha(receipt));print('RENDERED',sha(part/'RENDERED.tsv'))
