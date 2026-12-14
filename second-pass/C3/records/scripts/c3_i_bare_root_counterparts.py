"""Carry nine native-read existing original BareRoot forms into each target."""
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import active_path,append_tsv,append_markdown,update_row,read_tsv,event
ROOT=Path(__file__).resolve().parents[2]
macro=next(x for x in active_path('original-language/volume-I/common.tex').read_bytes().decode().splitlines() if x.startswith(r'\newcommand{\BareRoot}'))
assert macro==r'\newcommand{\BareRoot}[2][]{\mathord{\if\relax\detokenize{#1}\relax\surd\else{}^{#1}\!\surd\fi}{#2}}'
cases=[
(127,'P0848','P0904','sections/fifth_section_153_158.tex','original-language/volume-I/sections/source/physical122_131.tex',r'\surd(bb-ac)',r'\BareRoot{(bb-ac)}',4,['italic heading','display after the opening formula','first inline expression in the value paragraph','second inline expression defining the represented value']),
(152,'P0849','P0909','sections/fifth_section_171_176.tex','original-language/volume-I/sections/source/physical152_161.tex',r'\surd{\frac43 D}',r'\BareRoot{\frac43 D}',4,['end of point III','definition of reduced forms','individual coefficient bound','following product bound, retained as printed']),
(477,'P0884','P0947','sections/historical_contents.tex','original-language/volume-I/continuation_native362_483/body.tex',r'\surd(bb-ac)',r'\BareRoot{(bb-ac)}',1,['contents entry for article 155'])]
def bounds(t,page):
 s=t.index(r'\SourceLeaf{'+str(page)+'}');m=re.search(r'\\SourceLeaf\{',t[s+1:]);e=s+1+m.start() if m else len(t)
 return s,e
def write(rel,t):
 p=ROOT/'out/repo'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.encode())
for lang,table in [('english','CHANGES_EN.tsv'),('german','CHANGES_DE.tsv')]:
 rel=f'translations/volume_I/{lang}/common.tex';t=active_path(rel).read_bytes().decode();assert r'\newcommand{\BareRoot}' not in t
 anchor=next(x for x in t.splitlines() if x.startswith(r'\newcommand{\varbeta}'))
 sep='\r\n' if '\r\n' in t else '\n';after=anchor+sep+macro
 line=t[:t.index(anchor)].count('\n')+1;write(rel,t.replace(anchor,after,1))
 append_tsv(table,{'volume':'I','scan page':'127','file':rel,'line':str(line),'before':anchor,'after':after,'kind':'notation counterpart support','why':r'Copy the active original BareRoot definition exactly so the four already-read scan127 bare radicals, and the bounded scan152/477 counterparts, use the standard N241 macro with the same argument contract.','place':'P0848'})
 for page,pid,mate,part,source,before,after,expected,positions in cases:
  src=active_path(source).read_bytes().decode();a,b=bounds(src,page);assert src[a:b].count(after)==expected,(page,'original')
  rel=f'translations/volume_I/{lang}/{part}';t=active_path(rel).read_bytes().decode();s,e=bounds(t,page);scope=t[s:e]
  matches=list(re.finditer(re.escape(before),scope));assert len(matches)==expected,(page,lang,len(matches))
  rows=[]
  for k,m in enumerate(matches):
   rows.append({'volume':'I','scan page':str(page),'file':rel,'line':str(t[:s+m.start()].count('\n')+1),'before':before,'after':after,'kind':'notation counterpart','why':f'Native scan {page}, {positions[k]}: the printed radical has no extending overbar. Carry the exact active original N241 form and complete radicand into this corresponding occurrence ({k+1} of {expected}), retaining all neighboring signs and the recorded source slips.','place':pid})
  write(rel,t[:s]+scope.replace(before,after)+t[e:]);append_tsv(table,rows)
  append_tsv('NOTATION_APPLIED.tsv',{'volume':'I','edition':lang,'section':rel+f' — scan {page}, bounded existing-original counterparts','printed sign':'bare radical with its printed radicand','the scan pages looked at':str(page),'the LaTeX form':after,'the row of NOTATION.tsv':'N241','occurrences changed':str(expected),'place ids':pid+', '+mate})
  print(lang,page,expected,'BareRoot counterparts')

evidence={
'P0848':r'The four scan127 occurrences show a bare radical followed by \((bb-ac)\): the italic heading, the display, and two later inline expressions. Both targets now carry the exact original \(\BareRoot{(bb-ac)}\) form at all four positions, with each following modulus retained. N241 is applied locally, using the active original macro definition copied into both preambles. Its empty-index expansion keeps the radical glyph and the same parenthesized atoms; the boundary before the following modulus parenthesis introduces no additional inter-atom glue.',
'P0904':r'The scan127 heading, display and two value-definition expressions each visibly contain an unbarred radical and \((bb-ac)\). German now uses the original N241 form \(\BareRoot{(bb-ac)}\) at each of those four positions through the paired repair recorded under P0848, retaining both kinds of existing modulus formatting. This German counterpart is right as it stands after that bounded notation application.',
'P0884':r'The scan477 contents entry for article155 has a bare radical immediately followed by \((bb-ac)\). Both targets now use the exact original \(\BareRoot{(bb-ac)}\) form under N241. The empty-index expansion \(\mathord{\surd}{(bb-ac)}\) preserves the radical and all seven parenthesized radicand atoms. The original and former target have the same internal binary-minus spacing and zero automatic glue at the radical-to-opening-parenthesis boundary; the change carries the standard macro and argument structure into both targets.',
'P0947':r'At scan477 the article155 contents line visibly has the unbarred radical followed by the parenthesized expression \(bb-ac\). German now carries the exact source \(\BareRoot{(bb-ac)}\) call, with the original macro supplied in its preamble, through the N241 repair recorded under P0884. Its expression, following modulus and article reference retain their printed counterparts.'}
for pid in ['P0848','P0884']:
 update_row('PLACES_DONE.tsv','id',pid,{'what the scan shows':evidence[pid],'outcome':'notation applied','translations':'carried into English and German','checked by':''})
for pid in ['P0904','P0947']:
 update_row('PLACES_DONE.tsv','id',pid,{'what the scan shows':evidence[pid],'outcome':'right as it stands','translations':'nothing changed','checked by':''})
for pid in ['P0849','P0909']:
 r=next(r for r in read_tsv('PLACES_DONE.tsv') if r['id']==pid)
 a=r'The four bare radicals are now additionally carried as the exact original N241 form \(\BareRoot{\frac43 D}\), at the end of point III, in the reduced-form definition, in the individual coefficient bound and in the following product bound. The complete radicand and the separately recorded product-bound slip are retained. The former target already grouped \(\frac43 D\); the standard macro adds an ordinary wrapper around the same radical atom, with no additional inter-atom glue.'
 # Earlier glyph and comma observations remain; append the subsequent local notation disposition.
 update_row('PLACES_DONE.tsv','id',pid,{'what the scan shows':r['what the scan shows']+' Subsequent N241 application: '+a,'checked by':''})
for page,pid,mate,part,source,before,after,expected,positions in cases:
 outcome=f'Applied N241 to the {expected} exact existing-original bare-radical counterparts at scan{page} in each translation. The original radicand and surrounding source text remain. See G018 for the explicit atom and spacing correspondence of the two argument forms.'
 event(pid,'i_flags_late',outcome)
 append_markdown('REPORT_EXCEPTIONS.md',f'\n### {pid} / {mate} — subsequent local N241 counterpart application on scan {page}\n\n'+outcome+' The earlier atom-equivalence explanation remains the reason the former formula represented the printed radical; the current target now also carries the standard macro and source argument structure. This is the current disposition of these comparison places.\n')
