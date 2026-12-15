"""Bind root's ten actual final whole-volume note-page views, 14 December 2026."""
from pathlib import Path
import datetime,hashlib,json,sys
import fitz
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'out/scripts'))
import c3_records as rec
rec.WHO='GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((R/'_hexagon_review/C4_VI_note_sync_whole/manifest.json').read_text())
findings={
 'A0011':r'The complete source note distinguishes the principal horizontal stroke and detached lower mark from the second copy’s resolved plus; the final reading \(+2.6\) and the separate first-printing citation are clear. Paragraphs and closing disclosure fit.',
 'A0012':r'The wire-load denominator is explicitly resolved as \(3\) by the second copy, and \(1\frac13\) grains/Gran is fully rendered. The separate first-printing and Wollaston references, other small fractions and source list remain legible.',
 'A0013':r'The principal indistinct Venus-mass denominator and the second copy’s \(9\) are clearly distinguished. The translated \(1/9\), bibliographic dates and source list are complete and fit.',
 'A0014':r'The spirit-level denominator is explicitly resolved as \(3\); both occurrences of \(1\frac23\) lines/Linien are clear. The retained first-printing distinction, irregular page-reference discussion and other printed forms remain legible.',
 'A0015':r'The Jupiter-error note distinguishes the principal \(72\) plus an indistinct mark from the second copy’s final digit \(3\), giving denominator \(723\). The first-printing citation, spelling discussion and final source list remain clear.'}
contexts=[]
for i,row in enumerate(manifest):
 p=R/row['PDF'];render=R/row['render']; assert sha(p)==row['PDF_sha256']
 doc=fitz.open(p)
 fresh=doc[row['page']-1].get_pixmap(matrix=fitz.Matrix(row['dpi']/72,row['dpi']/72),alpha=False).tobytes('png')
 assert hashlib.sha256(fresh).hexdigest()==sha(render)==row['render_sha256']
 pid=f'A{11+i%5:04}'
 contexts.append({k:v for k,v in row.items() if k!='text_excerpt'}|{'place':pid,'actual_view':True,'view':'complete page','what_was_seen':findings[pid]})
 doc.close()
receipt=R/'out/reviews/VI/final_reconciliation/C4_note_sync_root_actual.json'
result={'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reviewer':rec.WHO+'root','actual_full_page_views':10,'status':'pass','unresolved_render_defects':[],
 'scope':'Actual complete final PDF-page views after the ten authorized note changes. No native-scan or whole-source-page rereading credit. The four English pages through 1049 were opened before checkpoint06; the remaining six were opened after it.',
 'source_decision_receipts':['out/knowledge/CHEATSHEET/cases/G032/C4_A0011_note_sync.json','out/knowledge/CHEATSHEET/cases/G032/C4_A0012_A0015_note_sync.json'],
 'unchanged_context_carry':'out/hexagon/VI_evidence/NOTE_BATCH_RENDER_CARRY.json','contexts':contexts}
receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
event='C4-VI-NOTE-SYNC-WHOLE-RENDER-root'
if not any(x['statement id']==event for x in rec.read_tsv('CHECK_EVENTS.tsv')):
 rec.event(event,'root',f'PASS: ten final whole-volume note pages actually opened and read at 130 dpi; all five corrected clauses in each translation fit and agree with the settled source decisions. Receipt {receipt.relative_to(R)}, SHA-256 {sha(receipt)}. Exact reproduced PNG hashes verified. Historical views carried separately by NOTE_BATCH_RENDER_CARRY.json; no new native-source credit.')
print(receipt.relative_to(R),sha(receipt))
