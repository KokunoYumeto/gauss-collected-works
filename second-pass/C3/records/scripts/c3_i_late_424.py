"""Apply local scan-424 glyph readings in the article-342 paragraph."""
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import append_tsv,append_markdown,event,active_path
ROOT=Path(__file__).resolve().parents[2]
for lang,rel,table in [('original','original-language/volume-I/continuation_native362_483/body.tex','CHANGES_ORIGINAL.tsv')]+[(l,f'translations/volume_I/{l}/sections/seventh_section_341_344.tex',t) for l,t in [('english','CHANGES_EN.tsv'),('german','CHANGES_DE.tsv')]]:
 a=active_path(rel);t=a.read_bytes().decode('utf-8')
 s=t.index(r'\Article{342}')
 e=t.index('\r\n\r\n' if '\r\n' in t else '\n\n',s)
 para=t[s:e]
 if lang=='original':
  assert para.count(r'\varbeta')==6 and r'\beta' not in para
  para=para.replace(r'\varbeta',r'\beta') # recover exact just-applied six-token preimage for records
 matches=[m for m in re.finditer(r'\\\((.*?)\\\)',para) if r'\beta' in m.group()]
 assert len(matches)==6,(lang,len(matches))
 assert para.count(r'\beta')==6
 rows=[]
 for i,m in enumerate(matches,1):
  before=m.group();after=before.replace(r'\beta',r'\varbeta')
  rows.append({'volume':'I','scan page':'424','file':rel,'line':str(t[:s+m.start()].count('\n')+1),'before':before,'after':after,'kind':'source glyph correction' if lang=='original' else 'source-reading counterpart',('what the scan shows' if lang=='original' else 'why'):f'Article 342, beta occurrence {i} of six in the locally read paragraph: the native scan shows the curled head and closed lower bowl. Preserve all surrounding letters, suffixes and operations.','place':'P0862'})
 new=t[:s]+para.replace(r'\beta',r'\varbeta')+t[e:]
 dest=ROOT/'out/repo'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(new.encode('utf-8'))
 append_tsv(table,rows)
 print(lang,rel,len(rows))
append_markdown('REPORT_EXCEPTIONS.md',r'''

#### Subsequent glyph correction for P0862 / P0925

The ordinal-ending explanations above remain applicable. Further native reading of the whole article 342 paragraph established six curled beta glyphs: in the first factor list, the number of subsidiary factors, the denominator \(\alpha\varbeta\), the individual beta degree, the second factor list, and the final degree list. P0862 carries their local correction from \(\beta\) to \(\varbeta\) in the original and both translations. The source suffixes and the translated degree wording remain as stated in the earlier exception. The two upper native crops `s0424_beta_upper_left.png` and `s0424_beta_upper_right.png`, together with `s0424_degrees_left.png` and `s0424_degrees_right.png`, cover all six occurrences.
''')
event('P0862','i_flags_late','Native paragraph reading identified six curled beta forms on scan 424. Corrected the six exact math spans in the original and both translations; previous ordinal-ending exception remains the explanation of the comparison signature. Independent scan check requested from root.')
