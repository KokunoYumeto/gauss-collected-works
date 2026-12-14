import sys,json,re,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from c3_records import *
case=OUT/'knowledge/CHEATSHEET/cases/G032'
m=json.loads((case/'pageflag_crop_manifest.json').read_text())
for image in m['images']:
 image['actually opened']=True;image['read by']='vi_pages'
(case/'pageflag_crop_manifest.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
observations={3:'All six native regions are blank of printed words or figures.',5:'The six native regions show only an oval library ownership stamp on an otherwise unprinted verso.',7:'The six native regions contain no printed text, figure, heading or page numeral.',31:'A handwritten 26 is the only legible marking in the six native regions; there is no printed body text.',43:'The adjoining top native regions show handwritten 38, and the remaining regions contain no printed body text.',57:'Handwritten 52 occupies the upper native regions; the other viewed regions contain no printed passage.',75:'The two upper native regions jointly show handwritten 70; all six regions contain no printed body text.',127:'The upper native regions jointly show handwritten 122 on a leaf without printed edition text.',487:'The upper native regions jointly show handwritten 482; no printed edition text appears in any of the six regions.'}
files={3:'title_002',5:'title_004',7:'title_006',31:'title_030',43:'title_042',57:'title_056',75:'title_076',127:'zodiacus_124_126',487:'reviews_rohde_486_490a'}
entries=[('P0159','original',3),('P0166','english',3),('P0177','german',3),('P0161','original',5),('P0162','original',7),('P0168','english',7),('P0179','german',7),('P0169','english',31),('P0180','german',31),('P0170','english',43),('P0181','german',43),('P0171','english',57),('P0182','german',57),('P0163','original',75),('P0172','english',75),('P0183','german',75),('P0164','original',127),('P0165','original',487)]
receipt=[]
for pid,ed,pg in entries:
 base='original-language/volume-VI/edition-20261114/' if ed=='original' else f'translations/volume_VI/{ed}/'
 rel=base+'sections/'+files[pg]+'.tex';p=active_path(rel);s=p.read_text();needle=f'\\SourceLeaf{{{pg}}}\\null\\par';assert needle in s
 line=s.count('\n',0,s.index(needle))+1
 ev=f'{pid}: {observations[pg]} The {ed} section {files[pg]}.tex:{line} retains the exact empty emission {needle}. Native evidence: G032/VI{pg:03d}-pageflag-r1c1 through r3c2, all actually opened.'
 reason=f'{observations[pg]} The {ed} source marker deliberately emits no work text at scan {pg}. Its null body agrees with this native evidence; the existing PAGE_RECORD entries and edition bytes are retained.'
 append_tsv('CHECK_PAGES_EXCEPTIONS.tsv',{'volume':'VI','edition':ed,'scan page':str(pg),'kind':'no-text','text':'nothing on the page but its marker','reason':reason,'place id':pid})
 add_place(pid,ev,'right as it stands','Original, English and German marker blocks were inspected; all three preserve the empty work-text emission at this native leaf. No translation edit.', 'vi_pages',file=rel,line=line)
 append_markdown('REPORT_EXCEPTIONS.md',f'\n### {pid} — Volume VI, scan {pg}, {ed}\n\n{reason}\n\nNative evidence: `knowledge/CHEATSHEET/cases/G032/VI{pg:03d}-pageflag-r1c1.png` through `r3c2.png`; the six unscaled tiles were actually opened. No new whole-page credit.\n')
 receipt.append({'id':pid,'edition':ed,'scan page':pg,'file':rel,'line':line,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'finding':ev})
(case/'blank_page_flag_receipt.json').write_text(json.dumps({'worker':'vi_pages','scope':'18 no-text flags; 54 actual native tile views; no PAGE_RECORD credit','places':receipt},indent=2,ensure_ascii=False)+'\n')
print('Recorded',len(entries),'no-text flags; marked all 54 actually opened native tiles.')
