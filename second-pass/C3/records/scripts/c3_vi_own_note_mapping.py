#!/usr/bin/env python3
"""Exact provenance of the four editorial note files actually read by vi_notation."""
import hashlib,json
from c3_records import OUT,active_path,event
D=OUT/'knowledge/CHEATSHEET/cases/G030'
B='original-language/volume-VI/edition-20261114/sections/'
M={
 'bode1812may5_sources.tex':[
  {'role':'separate first-print or comparator quotation','exact note math':"$+5''4$",'attribution':'Astronomisches Jahrbuch1815 (Berlin1812), printed193, as explicitly attributed by this note; no first-print image reading claimed.'},
  {'role':'collected source quotation','exact note math':"$+3''4$",'source file':B+'bode_may5_1812_356b_359a.tex','source line':86,'source scan':358,'exact source component':"+3''4"}],
 'bode1815aug_sources.tex':[
  {'role':'collected source quotation','exact note math':r"$83^\circ\,26'\,21''$",'source file':B+'gauss_bode_august1815_392b_394a.tex','source line':96,'source scan':394,'exact source component':r"83^\circ\;26'\;21''"}]
}
rows=[]
for edition in ('english','german'):
 for name,specs in M.items():
  rel=f'translations/volume_VI/{edition}/sections/{name}';raw=active_path(rel).read_bytes();text=raw.decode();spans=[]
  for n,spec in enumerate(specs,1):
   d=dict(spec);v=d['exact note math'];assert text.count(v)==1
   a=text.index(v);d.update({'candidate math ordinal':n,'note start':a,'note end':a+len(v),'note line':text.count('\n',0,a)+1,'native reading claimed':False})
   if d['role']=='collected source quotation':
    p=active_path(d['source file']);b=p.read_bytes();s=b.decode();line=s.splitlines()[d['source line']-1];assert d['exact source component'] in line
    d.update({'source file sha256':hashlib.sha256(b).hexdigest(),'source line exact':line,'source component count on line':line.count(d['exact source component']),'mapping scope':'Same literal numeral and selected sign positions; explicit spacing differences remain in their exact raw spans. Actual collected-source contour evidence is separately linked.'})
   else:d.update({'source scan':None,'propagation':'Preserve the quoted atom and numerals; only the separately proved identical TeX encoding may change. No preceding SourceLeaf contour is inherited.'})
   spans.append(d)
  rows.append({'file':rel,'edition':edition,'file sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'whole file actually read by':'vi_notation','native images opened in this note-mapping task':[],'spans':spans})
out={'volume':'VI','worker':'vi_notation','scope':'The complete English and German bode1812may5_sources and bode1815aug_sources note files, four complete files. All prose, links, attributions and candidate math spans actually read. No cited first-print image was opened in this textual mapping task.','files':rows}
(D/'EDITORIAL_NOTE_READINGS_vi_notation.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
(D/'EDITORIAL_NOTE_READINGS_vi_notation.md').write_text('''# Four Volume VI editorial notes

The complete English and German notes for the letters of5May1812 and9August1815 were read. The exact current-byte spans, hashes and source locators are in `EDITORIAL_NOTE_READINGS_vi_notation.json`.

The1812 note attributes +5 double-prime4 to the first printing and +3 double-prime4 to the collected text. Its first-print attribution is retained without claiming a fresh image reading. The collected quotation maps to source358, within the December9 residual row. The1815 note maps its node83 circle26 prime21 double-prime to collected source394; its separately stated period, declination and right-ascension variants retain their exact numbers. The note-source spacing commands are explicitly recorded and remain unchanged.

An editorial quote does not obtain a contour decision from the nearest preceding SourceLeaf. The final encoding transaction preserves the atom of a separately attributed quotation and uses the exact collected-source map only for the identified collected quotations.
''')
event('C3-VI-FOUR-NOTE-PROVENANCE','vi_notation','Four complete editorial note files read; exact provenance and current-byte source counterparts recorded in G030/EDITORIAL_NOTE_READINGS_vi_notation.json. No first-print image reading claimed.','targeted proof check')
print('recorded',len(rows))
