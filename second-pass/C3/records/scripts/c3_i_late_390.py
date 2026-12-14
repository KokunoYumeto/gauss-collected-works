"""Apply independently scan-read counterparts of C2 Volume I scan 390 readings."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import append_tsv,add_place,active_path
ROOT=Path(__file__).resolve().parents[2]
P='P0857'
rows={'english':[],'german':[]}

def edit(lang,fn,before,after,why):
 rel=f'translations/volume_I/{lang}/{fn}'
 a=active_path(rel);t=a.read_bytes().decode('utf-8');n=t.count(before)
 assert n==1,(rel,before,n)
 line=t[:t.index(before)].count('\n')+1
 new=t.replace(before,after,1)
 dest=ROOT/'out/repo'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(new.encode('utf-8'))
 rows[lang].append({'volume':'I','scan page':'390','file':rel,'line':str(line),'before':before,'after':after,'kind':'source-reading counterpart','why':why,'place':P})

for lang in rows:
 edit(lang,'common.tex',r'\newcommand{\SourceUncertain}[2]{#1}',r'\newcommand{\SourceUncertain}[2]{#1}'+'\r\n'+r'\newfontfamily\GaussBetaFont{Noto Serif Italic}'+'\r\n'+r'\newcommand{\varbeta}{\mathord{\text{\GaussBetaFont\symbol{"03D0}}}}',r'Provide the original edition macro for the scan-390 beta glyph; the scan shows the curled head and rounded lower body in \(i=\alpha f+\varbeta\).')
 edit(lang,'sections/sixth_section_312_315.tex',r'1,r,rr,r^3\ldots r^{f-1}',r'1,r,rr,r^3\GaussFourDots r^{f-1}',r'Four separate baseline dots follow \(r^3\) in the scan, matching the C2 original correction.')
 for before,after in [(r'i=\alpha f+\beta',r'i=\alpha f+\varbeta'),(r'\alpha,\beta',r'\alpha,\varbeta'),(r'\beta<f',r'\varbeta<f'),(r'r^\beta',r'r^{\varbeta}'),(r'\beta=0',r'\varbeta=0')]:
  edit(lang,'sections/sixth_section_312_315.tex',before,after,r'Carry the C2 original beta glyph into this corresponding occurrence; native scan crops show the same curled-head form in the remainder definition and its uses.')
 edit(lang,'sections/sixth_section_316_318.tex',r'7,17,19,23,29,47,59,61,97',r'7,17,19,23\SourceUncertain{,}{.}29,47,59,61,97',r'Carry the existing C2 doubt about the punctuation after \(23\) into the identical translated list. This preserves that settled doubt and its displayed comma.')
 append_tsv('CHANGES_EN.tsv' if lang=='english' else 'CHANGES_DE.tsv',rows[lang])
for lang in rows:
 for fn in ['common.tex','sections/sixth_section_312_315.tex','sections/sixth_section_316_318.tex']:
  # CHANGED_FILES rows are merged by root; do not duplicate earlier common.tex inventory rows here.
  pass
add_place('P0857',r'At printed p. 385 the numerator sequence has four baseline dots after \(r^3\). The remainder letter in \(i=\alpha f+\varbeta\), \(\alpha,\varbeta\), \(\varbeta<f\), \(r^{\varbeta}\), and \(\varbeta=0\) has the curled-head beta shape retained by the C2 original. Both translated counterparts now use those exact forms, and both carry the original existing uncertainty mark after \(23\).','corrected','carried into English and German','i_flags_late',file='translations/volume_I/english/sections/sixth_section_312_315.tex',line=36)
add_place('P0920',r'The German counterpart now prints the four dots following \(r^3\) and the curly beta of the five remainder expressions visible on printed p. 385. Its denominator list also retains the C2 uncertainty after \(23\). These counterparts were repaired together with English under P0857, whose change rows record the exact edits.','right as it stands','nothing changed','i_flags_late',file='translations/volume_I/german/sections/sixth_section_312_315.tex',line=36)
print('Applied',sum(map(len,rows.values())),'counterpart changes; P0857 awaiting independent scan check.')
