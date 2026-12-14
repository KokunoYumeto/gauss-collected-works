"""Apply seventeen additional native-read beta glyphs on the marked scan458."""
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import active_path,append_tsv,append_markdown,update_row,read_tsv,event
import c3_i_late_context as c
ROOT=Path(__file__).resolve().parents[2]
for lang in ['original','english','german']:
 rel='original-language/volume-I/continuation_native362_483/body.tex' if lang=='original' else f'translations/volume_I/{lang}/sections/seventh_section_359_360.tex'
 t=active_path(rel).read_bytes().decode();s=t.index(r'\SourceLeaf{458}')
 key={'original':'Ex magno numero observationum','english':'Of the many observations','german':'Von der großen Zahl'}[lang]
 e=t.index(key,s);scope=t[s:e]
 assert scope.count(r'\beta')==17,(lang,scope.count(r'\beta'))
 assert r'\varbeta' not in scope
 rows=[];ordinal=0
 for m in c.cp.MATH.finditer(scope):
  before=m.group();n=before.count(r'\beta')
  if not n:continue
  ordinal+=n;after=before.replace(r'\beta',r'\varbeta')
  why=f'Native scan458, additional upper-page beta occurrence(s) {ordinal-n+1}–{ordinal} of17: the small looped head and rounded closed lower bowl are visible in the opening continuation and pointIV. The source and both counterparts were read; all existing prime encodings, exponents, coefficients and surrounding text remain exactly in this span.'
  rows.append({'volume':'I','scan page':'458','file':rel,'line':str(t[:s+m.start()].count('\n')+1),'before':before,'after':after,'kind':'source glyph correction' if lang=='original' else 'source-reading counterpart',('what the scan shows' if lang=='original' else 'why'):why,'place':'P0877'})
 assert ordinal==17 and len(rows)==4
 p=ROOT/'out/repo'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((t[:s]+scope.replace(r'\beta',r'\varbeta')+t[e:]).encode())
 append_tsv({'original':'CHANGES_ORIGINAL.tsv','english':'CHANGES_EN.tsv','german':'CHANGES_DE.tsv'}[lang],rows)
 print(lang,'17 glyphs,4 exact math-span edits')
addition=r' A subsequent native reading of the upper part of this marked page finds seventeen more curled betas: three opening period labels, the exponent in \(t^{\varbeta-3}t^{\prime\prime}\), the point IV sum \(t+t^{\prime}+t^{\prime\prime}+\text{etc.}=\varbeta a\), and four beta positions in each of the following three displayed rows. Those seventeen are now corrected in the original and both targets, giving twenty-one corrected beta glyphs on scan458 including the four in the final observation.'
for pid in ['P0877','P0940']:
 r=next(r for r in read_tsv('PLACES_DONE.tsv') if r['id']==pid)
 update_row('PLACES_DONE.tsv','id',pid,{'what the scan shows':r['what the scan shows']+addition,'checked by':''})
event('P0877','i_flags_late',r'Read native s0458_top_left/right and s0458_iv_left/right, with all original and target formula spans. The seventeen additional looped beta signs are recorded as four exact math-span changes in each edition. The earlier four beta repairs in the final observation remain; current total21 on this marked page. Prime encodings and every other term are retained. The upper continuation belongs to article360 pointIII and is followed by pointIV.')
append_markdown('REPORT_EXCEPTIONS.md','\n### P0877 / P0940 — additional upper scan458 beta counterparts\n\n'+addition.strip()+' Native crops: `knowledge/CHEATSHEET/cases/C3_I_late/s0458_top_left.png`, `s0458_top_right.png`, `s0458_iv_left.png`, `s0458_iv_right.png`. The earlier example-abbreviation explanation remains the residual comparison mapping.\n')
