import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from c3_records import *
case=OUT/'knowledge/CHEATSHEET/cases/G032';m=json.loads((case/'titleflag_crop_manifest.json').read_text())
for r in m:r.update({'actually opened':True,'read by':'vi_pages','scope':'title, attribution and immediate boundary context; no table or whole-page credit'})
(case/'titleflag_crop_manifest.json').write_text(json.dumps(m,indent=2)+'\n')
items=[('P0184',407,'comet1818zaa_sources.tex','Auszug aus einem Briefe des Herrn Hofrath Ritter Gauß','Native scan 407 has COMET and the Lindenau/Bohnenberger journal citation for March and April 1818; the German body has KOMET and a modern German opening. The flagged Hofrath occurs in the editorial note’s explicitly attributed first-print title, not in that body passage.','VI407-titleflag-left.png; VI407-titleflag-right.png',4),('P0185',450,'wire1823_sources.tex','Hofrath und Ritter','Native scan 450 has FADENINTERVALLE, the November 1823 Astronomische Nachrichten citation and the method subtitle. The German body retains the heading and gives Meridianfernrohren in the subtitle. Hofrath und Ritter is quoted in the editorial note as the first printing’s attribution of Gauss; its historical wording is deliberate.','VI450-titleflag-left.png; VI450-titleflag-right.png',5),('P0186',455,'bodeaug1825_sources.tex','Meridian-Beobachtungen der Pallas und Ceres im Jahr 1825 vom Herrn Hofrath Ritter Gauss in Göttingen','The note is emitted after the scan 455 material, but the cited letter begins on native scan 456 with GAUSS AN BODE and Göttingen, den 5. August 1825. That heading/date and the following modern German opening are present in gauss_bode1825_456a.tex. Hofrath belongs to the editorial note’s attributed Yearbook title, not to the translated letter prose.','VI455-titleflag-left.png; VI455-titleflag-right.png; VI456-titleflag-left.png; VI456-titleflag-right.png',4)]
receipt=[]
for pid,pg,name,quote,ev,crops,line in items:
 paths=[f'translations/volume_VI/{ed}/sections/{name}' for ed in ['english','german']]
 for rel in paths:
  s=active_path(rel).read_text();assert s.count(quote)==1
 evidence=f'{pid}: {ev} Both complete editorial-note files were read; each preserves the exact quoted string `{quote}`. Actual native views: {crops}.'
 reason='Translation rule 4 preserves quoted historical titles and attributions. '+ev+' This is an exception to the language detector, not a new verification of the cited first printing; no first-print image reading is claimed here.'
 append_tsv('CHECK_PAGES_EXCEPTIONS.tsv',{'volume':'VI','edition':'german','scan page':str(pg),'kind':'not-translated','text':'old spelling kept: Hofrath','reason':reason,'place id':pid})
 add_place(pid,evidence,'right as it stands','English and German editorial quotations match exactly; the native collected-source heading and reached translated-body context were checked. No edition mutation.','vi_pages',file=paths[1],line=line)
 append_markdown('REPORT_EXCEPTIONS.md',f'\n### {pid} — Volume VI, inherited scan {pg}, German historical quotation\n\n{reason}\n\nExact quotation: “{quote}”. Native context files under `knowledge/CHEATSHEET/cases/G032/`: {crops}.\n')
 receipt.append({'id':pid,'scan page':pg,'finding':evidence,'whole note files':[{'file':r,'sha256':hashlib.sha256(active_path(r).read_bytes()).hexdigest()} for r in paths]})
(case/'titleflag_receipt.json').write_text(json.dumps({'worker':'vi_pages','places':receipt,'first-print reading claimed':False},indent=2,ensure_ascii=False)+'\n')
print('Recorded three historical-quotation flags.')
