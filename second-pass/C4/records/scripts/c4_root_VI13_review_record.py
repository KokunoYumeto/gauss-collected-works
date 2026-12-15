"""Record root's actual final VI.13 views, completed 14 December 2026."""
from pathlib import Path
import csv, datetime, hashlib, json, sys
import fitz
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'out/scripts'))
import c3_records as rec
rec.WHO='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '
WHO=rec.WHO+'root'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
part=R/'out/hexagon/VI.13';pdf=part/'VI.13.pdf'
assert sha(pdf)=='9ed772a624caa039c15b707b791e33be78a938fe259aa667a5df677eae5b309c'
pages=[1,2,3,4,5,6,7,8,9,10,11,13,27,44,59,77,78,79,80,82,93,113,128,141,142,143,144,145,146,157,178,195,209,211,212,213]
notes={}
def add(pp,why,note):
    for p in pp: notes[p]=(why,note)
add([1],'Title and disclosure','The volume and Part 13 of 16, review title, three language links, AI-transcribed/AI-translated and No human review disclosures, model/settings credits and rights text are clear and inside the margins.')
add([2,3,4],'All Contents pages','All numbered entries, continuations, dot leaders and absolute page numbers remain legible. Long source-note titles wrap cleanly; page 3 entry 4.7 has a visible gap before page number 156, additionally checked in an enlarged detail.')
add([5,6,7,8],'Complete About section','The scope from the 1809 solar-diameter report through the review of the 1814/1815 yearbooks, the sixteen-part sequence, witnesses, methods, check limits, human credits and rights are legible, with clean list continuation.')
add([9,79,143],'Language opening','The intended language opens cleanly at its own divider with the correct Part 13 title.')
add([10],'Original first body page','The dated review opening, prose paragraphs and retained gathering mark are legible and fit the page; the following six-column table is on page 11.')
add([80,144],'First inherited source-note page','The source note and its journal-versus-collected-print distinctions remain legible, with complete fractions and decimal strings, correct paragraph wrapping and no clipping.')
add([11,145],'Solar table header fragments and extraction guard','All six columns are intact. The year headings visibly break Beobach-/tung, while the count headings break Beobach-/tungen, in each half of the table. These are separate column words, not cross-column continuations. Every header ending, column rule and numerical row is present; the normalization guard changes extraction only.')
add([13,82,146],'Solar-radius formulas and small fractions',r'The solar-radius expression retains its nested parentheses, \(1/2\), \(bb/aa\), trigonometric factors and superscripts. Inline mixed fractions, numerical tables and small fraction bars remain readable and separated from surrounding prose.')
add([27,93,157],'Distributed solar observation tables',r'The monthly and annual solar-semidi­ameter tables retain their headings, years, decimal values and counts. Inline \(bb/aa-1=1/92\) where present remains properly set; table rules, prose and footnotes do not collide.')
add([44],'Latin letterspaced title words','The Pasquich review title visibly retains Elementa theoretica and Elementa practica in the italic bibliographic text. Every letter is present; intended spacing does not signify a split or missing word. The following dense prose remains legible.')
add([113],'English title-word counterparts','The Pasquich bibliographic title retains Theoretical Elements and Practical Elements with clear italic letters and word boundaries. Long title wrapping and the following review paragraphs are readable.')
add([178],'German title-word counterparts','The Pasquich bibliographic title retains Theoretische Grundlagen and praktische Grundlagen with clear italic letters and word boundaries. The subsequent dense prose and paragraph endings fit the page.')
add([59,128,195],'Distributed review and bibliographic context','The Gerling/Carlini review context retains its dated bibliographic heading, italic Latin or Italian title and prose. Long titles, names, eclipse times and paragraph continuations fit the text area.')
add([77,141,209],'Later review spread','The numbered yearbook observations and long review paragraphs remain legible, with intact item numbers, names and line continuations and no clipped text.')
add([78,142,211],'Language ending','The yearbook review ends at the intended part boundary with its complete closing wish and clean final paragraph. No line or closing text is lost.')
add([212,213],'Complete References section','The historical witness and work range, named human credits, source URLs, edition link and rights entry remain legible across both final pages.')
assert set(notes)==set(pages)
doc=fitz.open(pdf);contexts=[]
for p in pages:
    render=R/f'_hexagon_review/VI.13/p{p:04}.png'
    fresh=doc[p-1].get_pixmap(matrix=fitz.Matrix(130/72,130/72),alpha=False).tobytes('png')
    assert hashlib.sha256(fresh).hexdigest()==sha(render),p
    why,note=notes[p]
    contexts.append(dict(pdf_page=p,why=why,what_was_seen=note,actual_view=True,read_by=WHO,
                         render=render.relative_to(R).as_posix(),render_sha256=sha(render),dpi=130,view='complete page'))
detail=R/'_hexagon_review/VI.13/p0003_47_detail.png'
receipt=R/'out/hexagon/VI_evidence/VI13_root_actual_contexts.json'
out=dict(part='VI.13',UTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),reviewer=WHO,
         PDF_sha256=sha(pdf),PDF_pages=len(doc),PDF_bytes=pdf.stat().st_size,actual_full_page_views=len(pages),
         actual_detail_views=1,status='pass',unresolved_render_defects=[],contexts=contexts,
         scope='Actual layout, glyph and extraction-context review only; no native-scan or whole-source-page reading credit.',
         detail=dict(pdf_page=3,clip=[45,310,465,370],scale=2.5,actual_view=True,
                     render=detail.relative_to(R).as_posix(),render_sha256=sha(detail),
                     what_was_seen='Contents entry 4.7 ends with 1810, followed by a clear gap and the complete page number 156. No collision or repair is needed.'))
receipt.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
with (part/'RENDERED.tsv').open('w',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['pdf_page','why','what_was_seen'])
    for x in contexts:w.writerow([x['pdf_page'],x['why'],WHO+': '+x['what_was_seen']])
event='C4-VI13-RENDERED-root'
if not any(x['statement id']==event for x in rec.read_tsv('CHECK_EVENTS.tsv')):
    rec.event(event,'root',f'PASS: 36 actual full-page views at 130 dpi and one enlarged Contents detail; final PDF {sha(pdf)}. Retained receipt {receipt.relative_to(R)}, SHA-256 {sha(receipt)}. No unresolved layout/glyph defect and no source-page reading credit.')
print(receipt.relative_to(R),sha(receipt));print('RENDERED',sha(part/'RENDERED.tsv'))
