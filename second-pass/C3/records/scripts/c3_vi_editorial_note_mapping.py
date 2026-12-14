#!/usr/bin/env python3
"""Record completed whole-file editorial readings and exact textual locators only."""
from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import event
ROOT=Path(__file__).resolve().parents[2]
CASE=ROOT/'out/knowledge/CHEATSHEET/cases/G030'
sourcebase='original-language/volume-VI/edition-20261114/sections/'
def active(rel):
 p=ROOT/'out/repo'/rel
 return p if p.exists() else ROOT/'repo'/rel
def C(file,line,leaf,fragment,description='Collected-volume quotation'):
 return {'role':'collected source quotation','attribution':description,'source file':sourcebase+file,'source line':line,'source scan':leaf,'exact source component':fragment}
def Q(description):
 return {'role':'separate first-print or comparator quotation','attribution':description,'source scan':None,'native reading claimed':False,'propagation':'Preserve this independently attributed quote; do not inherit a preceding collected SourceLeaf glyph decision.'}
M={
'bode1816aug_sources.tex':[Q('Astronomisches Jahrbuch 1819, pp. 219–221: June 12 time mark'),Q('Same first printing: daily tropical motion'),C('gauss_bode_august1816_397_398a.tex',66,398,r"812''40187")],
'bodemaraug1817_sources.tex':[Q('Astronomisches Jahrbuch 1820, p. 202: eastward offset'),Q('Same first printing, p. 204: latitude'),Q('Same first printing, p. 204: two stated differences')],
'bodesep1818_sources.tex':[Q('Astronomisches Jahrbuch 1821, pp. 212–216: June 3 Uranus declination'),C('bode1818_419b_421.tex',93,421,r"41''6")],
'burckhardt1813_sources.tex':[C('review_burckhardt_558_559a.tex',20,558,r"4182''",'Gauss collected review; Burckhardt introduction is a separately cited comparator')],
'carlini1814_sources.tex':[C('review_carlini1814_571b_572a.tex',24,572,r"25^\circ\,4",'Collected review; Cesaris table is separately quoted as +25,4')],
'ceres180210_note.tex':[Q('Monatliche Correspondenz VI, p. 388: longitude argument'),C('ceres_pallas_222_231.tex',422,230,r"11\quad24\quad1''"),Q('Same journal, p. 388: radius-vector argument'),C('ceres_pallas_222_231.tex',447,230,r"23\quad42\quad53''")],
'ceres180211_note.tex':[Q('Monatliche Correspondenz VI, November, p. 496: first longitude coefficient'),Q('Same first printing: unsigned annual inclination decrease'),C('ceres_pallas_232_241.tex',123,233,r"-231''00"),C('ceres_pallas_232_241.tex',114,233,r"+0''38")],
'comet1815apr_sources.tex':[C('comet_april1815_387b_388a.tex',33,387,r"246^\circ\;7'\;2''"),Q('Göttingische gelehrte Anzeigen, 8 April 1815, pp. 537–538: perihelion longitude')],
'comet1815jul_sources.tex':[C('comet_july1815_390b_392a.tex',68,391,r"82^\circ\;43'\;6''")],
'comet1815sep_sources.tex':[Q('Göttingische gelehrte Anzeigen, 18 September 1815, pp. 1473–1476: inclination with unit signs; the collected inclination has unmarked components')],
'comet1818zaa_sources.tex':[Q('Zeitschrift für Astronomie V, pp. 276–277: comparison-star declination'),C('sternbedeckungen_cometen1818_407b_409a.tex',92,408,r"15^\circ\,9'"),C('sternbedeckungen_cometen1818_407b_409a.tex',95,408,r"14''98"),Q('Same first printing: comet time offset with decimal comma')],
'cometreportfeb1844_sources.tex':[C('observations1838_1844_469_470.tex',128,470,r"3'34''18"),Q('Astronomische Nachrichten XXI, no. 496, cols. 247–248: comet-star difference')],
'connaissance1813_sources.tex':[Q('Laplace, Connaissance des tems 1813, p. 225: lunar coefficient, a work reviewed by Gauss'),C('review_connaissance_559b_560.tex',23,560,r"-13''96")],
'pallas180206_note.tex':[C('ceres_pallas_212_221.tex',375,219,r"7^0\ 26'"),Q('Monatliche Correspondenz V, June 1802, p. 595: orbital arc')],
'pallas180210_note.tex':[Q('Monatliche Correspondenz VI, October 1802, p. 394: daily motion'),C('ceres_pallas_222_231.tex',302,228,r"769''7263",'Quoted September letter to Bode, collected earlier than the report at pp. 226–227'),C('ceres_pallas_222_231.tex',304,228,r"42''",'Terminal seconds of the aphelion entry in that separately cited collected September letter')],
'pallas1810dec_sources.tex':[Q('Monatliche Correspondenz XXII, December 1810, p. 594: declination'),C('pallas_dec1810_325b_327a.tex',84,327,r"22^\circ\;58''7")],
'pallas1811jan_sources.tex':[C('pallas_lindenau_jan1811_327b_330a.tex',60,329,r"20^\circ\;58'"),Q('Göttingische gelehrte Anzeigen, 14 January 1811, p. 76: estimated southern declination')],
'pallas1812aug8_sources.tex':[Q('Göttingische gelehrte Anzeigen, 8 August 1812, p. 1258: opposition longitude'),C('pallas_aug8_1812_361b_362a.tex',85,362,r"259^\circ\;37'\;51''7")],
'pallas1814dec_sources.tex':[Q('First-print footnote, Göttingische gelehrte Anzeigen, 12 December 1814, p. 1988, reports a printing error in no. 129'),Q('Same first-print footnote: corrected latitude; this note explicitly belongs to the first printing')],
'pallascorr1815_sources.tex':[Q('Astronomisches Jahrbuch 1818, pp. 167–173: letter perihelion longitude'),C('pallas_correspondence1815_388b_390a.tex',109,390,r"146^\circ\;7\;2"),C('comet_april1815_387b_388a.tex',33,387,r"246^\circ\;7'\;2''",'A separate collected report of 8 April; different passage from the two collected letters')],
'polaris1817jul_sources.tex':[Q('Zeitschrift für Astronomie IV, p. 119: eastward offset'),Q('Same first printing, p. 130: solar result'),C('polarstern_sonne_juli1817_398b_404a.tex',285,404,r"50^\circ\,31'\,45''21")],
'vesta1812dec24_sources.tex':[C('vesta_dec24_1812_366b_369a.tex',167,368,r"249^\circ\;38'\;31.4")],
'vesta1814aug_sources.tex':[C('vesta_august1814_382b_384a.tex',59,383,r"54^{\circ}\,42'\,50''31"),Q('Göttingische gelehrte Anzeigen, 13 August 1814, p. 1282: observatory latitude; later first-print footnote corrects its minutes')],
'vorschriften1802_note.tex':[C('vorschriften_092_098.tex',272,96,r"6^{0}",'Editorial cross-reference to worked calculation 6 in collected p. 91, not the inherited preceding emission leaf; the note also discusses the journal')],
'zach18070310_note.tex':[Q('Monatliche Correspondenz XV, February 1807, p. 159: Carlini observation quoted by Oriani'),C('pallas_vesta_286b_289a.tex',67,287,r"29^\circ\;21'\;29''3",'Gauss letter of 10 March 1807 in the collected volume')]
}
raw=json.loads((CASE/'form_sections.json').read_text())['editorial candidate files']
rows=[]
for row in raw:
 name=Path(row['file']).name
 if name not in M:continue
 p=active(row['file']);data=p.read_bytes();s=data.decode('utf-8')
 specs=M[name];spans=row['exact candidate math spans']
 assert len(specs)==len(spans),(name,len(specs),len(spans))
 classified=[]
 for ordinal,(span,spec) in enumerate(zip(spans,specs),1):
  assert s.count(span)==1,(row['file'],span,s.count(span))
  start=s.index(span);m=dict(spec)
  m.update({'candidate math ordinal':ordinal,'exact note math':span,'note start':start,'note end':start+len(span),'note line':s.count('\n',0,start)+1})
  if m['role']=='collected source quotation':
   sp=active(m['source file']);sd=sp.read_bytes();st=sd.decode('utf-8');line=st.splitlines()[m['source line']-1]
   assert m['exact source component'] in line,(name,m,line)
   m['source file sha256']=hashlib.sha256(sd).hexdigest()
   m['source line exact']=line
   m['source component count on line']=line.count(m['exact source component'])
   m['mapping scope']='Numeral/sign cluster position correspondence only. Exact delimiters, spaces and script grouping are recorded; no claim of equal TeX spacing or visual equivalence is made.'
   m['native reading claimed']=False
   m['propagation']='Requires the actual source-leaf glyph decision; apply only the corresponding verified glyph atoms, preserving this note’s quoted numbers and punctuation.'
  classified.append(m)
 rows.append({'file':row['file'],'edition':row['edition'],'file sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'whole file actually read by':'vi_pages','inherited source leaf at emission':row['inherited source leaf at emission'],'native images opened in this note-mapping task':[],'spans':classified})
assert len(rows)==50
out={'volume':'VI','worker':'vi_pages','scope':'50 complete editorial note files, 25 basenames in both target editions. The two other basenames were assigned to vi_notation.','classification basis':'Complete note prose and exact current collected-source fragments. First-print references are recorded as the notes’ attributions; no first-print image reading or verification is claimed.','no edition mutation':True,'files':rows}
(CASE/'EDITORIAL_NOTE_READINGS_vi_pages.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
md=['# Volume VI editorial quotation mapping','','All 50 listed files were read in full. This receipt locates quotation provenance and exact current source components. It claims no native or first-print image reading. The retained exact spans and hashes are in `EDITORIAL_NOTE_READINGS_vi_pages.json`.','','The inherited `SourceLeaf` names the note’s emission position. Each collected quotation below is instead bound to its identified source passage; each journal/comparator quotation retains its separately stated provenance. The two basenames `bode1812may5_sources.tex` and `bode1815aug_sources.tex` belong to vi_notation’s whole-note receipt.','','| Note basename | Collected source scans, in candidate order | Independently attributed quotations |','|---|---|---|']
for name,specs in M.items():
 collected=', '.join(str(x['source scan']) for x in specs if x['role']=='collected source quotation') or 'None'
 quoted=sum(x['role']!='collected source quotation' for x in specs)
 md.append(f'| `{name}` | {collected} | {quoted} |')
md+=['','## Explicit bounds','','The file attributions supply no new reading of a cited first printing. The exact note/source pairs preserve differences such as `\\circ` versus `0`, `\\,` versus `\\;` or `\\quad`, and apostrophes versus an explicit `\\prime`; the subsequent notation decision must be bound to the corresponding actual printed sign. The cross-reference to calculation \\(6^{0}\\) in the heliocentric rules maps to native scan 96. The two collected values in the October 1802 Pallas note map to the separately cited September letter on scan 228. The two collected perihelion values in the 1815 correspondence note map separately to scan 390 and scan 387.','','The explicit unresolved custom mark discussed in the January 1811 note is already A0009. Other differences stated in these notes remain attributed collected-versus-comparator claims; no source slip or corrected mathematical conclusion is inferred from them.']
(CASE/'EDITORIAL_NOTE_READINGS_vi_pages.md').write_text('\n'.join(md)+'\n')
print({'files':len(rows),'candidate spans':sum(len(x['spans']) for x in rows),'collected source spans':sum(y['role']=='collected source quotation' for x in rows for y in x['spans']),'other attributed spans':sum(y['role']!='collected source quotation' for x in rows for y in x['spans'])})
event('C3-VI-EDITORIAL-NOTE-MAPPING: vi_pages read the complete bodies of 25 notation-bearing editorial-note files in each target (50 files). Exact quoted math spans, whole-file hashes, first-print/comparator attributions and collected-source file/line/scan components are recorded in G030/EDITORIAL_NOTE_READINGS_vi_pages.json. No cited first-print or native image reading is claimed by this textual mapping, and no edition bytes changed.','vi_pages','50 complete files mapped; separately attributed quotations protected','targeted proof check')
