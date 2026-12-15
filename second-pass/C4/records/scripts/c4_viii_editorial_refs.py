#!/usr/bin/env python3
"""Install the C4-001 VIII References drivers, keeping eleven historical parts.

The verified localized reference bodies are maintained separately. This installer
adds only their driver/configuration and four static labels per translated notice.
It does not compile, mutate historical text, or include appendices in Hexagon cuts.
"""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'out/scripts'))
import c3_records as r
r.WHO='GPT-6 Astra (OpenAI), ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '
BASES={'original':'original-language/volume-VIII','english':'translations/volume_VIII/english','german':'translations/volume_VIII/german'}
def digest(b):return hashlib.sha256(b).hexdigest()
def active(rel):
 p=ROOT/'out/repo'/rel
 return p if p.exists() else ROOT/'repo'/rel
def save(rel,data,reason):
 p=ROOT/'out/repo'/rel;old=active(rel)
 before=old.read_bytes() if old.exists() else None
 if before==data:return None
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 r.append_tsv('CHANGED_FILES.tsv',{'path':str(rel),'new or changed':'changed' if before is not None else 'new','why':reason})
 return {'path':str(p.relative_to(ROOT)),'before_sha256':digest(before) if before else None,'after_sha256':digest(data)}
def install():
 changes=[]
 for ed,base in BASES.items():
  base=Path(base);body=active(base/'editorial_references/references.tex')
  assert body.exists(),body
  text=body.read_text();assert r'\begin{document}' not in text and r'\end{document}' not in text
  title='References' if ed=='english' else 'Literaturverzeichnis'
  lang='english' if ed=='english' else 'ngerman'
  driver=r'''\documentclass[11pt,oneside]{article}
\usepackage[paperwidth=6.5in,paperheight=9.5in,margin=.72in]{geometry}
\usepackage{fontspec}
\setmainfont{lmroman10-regular.otf}[BoldFont=lmroman10-bold.otf,ItalicFont=lmroman10-italic.otf,BoldItalicFont=lmroman10-bolditalic.otf]
\usepackage[LANGUAGE]{babel}
\usepackage{microtype}
\usepackage[unicode,hidelinks]{hyperref}
\urlstyle{same}
\hypersetup{pdftitle={Carl Friedrich Gauss, Werke VIII: HEADING},pdfauthor={Carl Friedrich Gauss}}
\setlength{\parindent}{0pt}
\setlength{\emergencystretch}{2em}
\raggedbottom
\begin{document}
\phantomsection\hypertarget{editorial-references}{}
\section*{HEADING}
\input{references.tex}
\end{document}
'''.replace('LANGUAGE',lang).replace('HEADING',title)
  x=save(base/'editorial_references/source.tex',driver.encode(),'C4-001: separate whole-volume References appendix driver, outside all eleven historical components.')
  if x:changes.append(x)
  config=active(base/'volume.json');old=config.read_bytes();vol=json.loads(old);historical=json.dumps(vol['parts'],sort_keys=True)
  expected={'id':'c4_editorial_references','directory':'editorial_references','title':title,'main':'source.tex','pdf':'build/source.pdf'}
  assert len(vol['parts'])==11
  assert not vol.get('editorial_appendices') or vol['editorial_appendices']==[expected]
  vol['editorial_appendices']=[expected]
  assert historical==json.dumps(vol['parts'],sort_keys=True)
  newline='\r\n' if b'\r\n' in old else '\n'
  x=save(base/'volume.json',(json.dumps(vol,ensure_ascii=False,indent=2)+'\n').replace('\n',newline).encode(),'C4-001: append separately configured editorial References; historical eleven-part array, anchors and folio policy unchanged.')
  if x:changes.append(x)
  if ed=='original':continue
  rel=base/'parts/01_eroeffnung_analysis/edition_note.tex';raw=active(rel).read_bytes();oldtext=raw.decode()
  pairs=([
   ('Volume VIII, Göttingen, 1900.','Volume VIII, Göttingen, 1900. [W8]'),
   (r'{1870 second printing of \textit{Werke} I}',r'{1870 second printing of \textit{Werke} I} [W1]'),
   ('{1900 Göttingen title leaf}','{1900 Göttingen title leaf} [W8]'),
   ('{Public Domain Mark 1.0}','{Public Domain Mark 1.0} [PDM]')
  ] if ed=='english' else [
   ('Band VIII, Göttingen 1900.','Band VIII, Göttingen 1900. [W8]'),
   (r'{zweiten Abdruck der \textit{Werke} I von 1870}',r'{zweiten Abdruck der \textit{Werke} I von 1870} [W1]'),
   ('{Göttinger Titelblatt von 1900}','{Göttinger Titelblatt von 1900} [W8]'),
   ('{Public Domain Mark 1.0}','{Public Domain Mark 1.0} [PDM]')
  ])
  new=oldtext;newrows=[]
  for before,after in pairs:
   if after in new:continue
   assert new.count(before)==1,(ed,before)
   lineno=new[:new.index(before)].count('\n')+1
   new=new.replace(before,after,1)
   newrows.append({'volume':'VIII','scan page':'new editorial notice','file':str(rel),'line':str(lineno),'before':before,'after':after,'kind':'editorial bibliography citation','why':'C4-001: static label for verified whole-volume and part References; no historical wording or URL changed.','place':''})
  if new!=oldtext:
   assert new.count('\r\n')==oldtext.count('\r\n')
   x=save(rel,new.encode(),'C4-001: four static bibliography labels in the existing added edition notice; words, links and historical text retained.')
   changes.append(x);r.append_tsv('CHANGES_EN.tsv' if ed=='english' else 'CHANGES_DE.tsv',newrows)
 if changes:
  r.event('C4-001-VIII-APPENDIX-INSTALL','restore','Installed three separate editorial References drivers/configurations and four static citation labels in each translated component01 notice. Historical parts remains exactly eleven; native anchors and folio policy unchanged. Bibliography body data supplied by vi_english. Changed-source identities: '+json.dumps(changes,ensure_ascii=False), 'computation or formal certificate')
 print(json.dumps({'changes':changes,'historical_components_per_edition':11,'editorial_appendices_per_edition':1},ensure_ascii=False,indent=2))
if __name__=='__main__':install()
