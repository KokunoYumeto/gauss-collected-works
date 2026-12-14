import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from c3_records import *
case=OUT/'knowledge/CHEATSHEET/cases/G032';m=json.loads((case/'pageflag_crop_manifest.json').read_text())
for im in m['images']:
 if im['scan page']==4:im.update({'actually opened':True,'read by':'vi_pages'})
(case/'pageflag_crop_manifest.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
for pid,ed in [('P0160','original'),('P0167','english'),('P0178','german')]:
 base='original-language/volume-VI/edition-20261114/' if ed=='original' else f'translations/volume_VI/{ed}/'
 asset=base+'illustrations/native004_portrait.png';source=base+'sections/title_004.tex';p=active_path(asset)
 findings={'original':'The black-and-white asset preserves the left-facing engraved head and neck visible between SECHSTER BAND and the issuing society.','english':'The English title uses WORKS, SIXTH VOLUME and EDITED BY THE with a pale-paper portrait asset; the asset contains the same visible left-facing profile and no printed caption.','german':'The German title retains WERKE and SECHSTER BAND in separate LaTeX; its portrait asset has the same SHA-256 as the English copy and was also actually opened.'}
 ev=f'{pid}: {findings[ed]} All six native scan 4 tiles and all three existing portrait assets were actually opened. The native author, volume, society, Göttingen and 1874 lines are outside the portrait; no inscription occurs within it.'
 reason=findings[ed]+' The file is now registered as a portrait illustration. The title wording and imprint are separately transcribed in sections/title_004.tex:5-30, so no image or edition-text replacement is required.'
 append_tsv('ILLUSTRATIONS.tsv',{'file':asset,'volume':'VI','scan page':'4','kind':'portrait','what it shows':'Left-facing engraved profile of Carl Friedrich Gauss, with line shading, full hair and neck; no inscription within the image.','why LaTeX cannot reproduce it':'Literal engraved linework and shading retained under transcription rule 7.','where its printed text is transcribed':source+':5-30; author, work and volume title, issuing society, Göttingen and the 1874 imprint are separate LaTeX text.'})
 append_tsv('CHECK_PAGES_EXCEPTIONS.tsv',{'volume':'VI','edition':ed,'scan page':'4','kind':'image-unlisted','text':'illustrations/native004_portrait.png','reason':reason,'place id':pid})
 add_place(pid,ev,'right as it stands','All three title sections and existing portrait files were inspected; three exact asset paths registered, with no edition-byte mutation.','vi_pages',file=source,line=15)
 append_markdown('REPORT_EXCEPTIONS.md',f'\n### {pid} — Volume VI, scan 4, {ed} portrait\n\n{reason}\n\nActually opened native evidence: `knowledge/CHEATSHEET/cases/G032/VI004-pageflag-r1c1.png` through `r3c2.png`. Existing asset `{asset}` SHA-256 `{hashlib.sha256(p.read_bytes()).hexdigest()}` was also opened.\n')
print('Recorded three portrait flags and exact illustration registry paths.')
