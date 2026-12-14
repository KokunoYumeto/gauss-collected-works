"""Apply individually native-scan-read curly beta forms in six marked spans."""
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import append_tsv,append_markdown,add_place,active_path,event,update_row,read_tsv
from c3_i_late_record_helpers import loc
import c3_i_late_context as c
ROOT=Path(__file__).resolve().parents[2]
cases=[
(455,'P0874',8,'mixed equation of degree','gemischte Gleichung vom Grad',
r'Article 360 on scan 455 visibly has eight curled beta signs: the factor list, the term count, the four period labels, the degree clause, and the final exponent. Those eight counterparts are corrected in the original, English and German. The same marked comparison has three explicit wording correspondences: terminum \(e^{\mathrm{tum}}\) to “term in position \(e\)”, \(\varbeta^{\mathrm{ti}}\) gradus to “degree \(\varbeta\)”, and fit in the sum display to the introductory “we have”; the sum terms and equality remain in their printed order.',
r'On scan 455 the progression clause prints raised tum after \(e\), the degree clause prints raised ti after the curled beta, and the sum display prints fit before \(=0\). German supplies these exact functions through “Glied an der Stelle \(e\)”, “vom Grad \(\varbeta\)”, and “hat man” before the unchanged sum. Its eight locally read curly-beta counterparts were repaired under P0874; the remaining comparison differences are those three translated grammatical phrases.',
's0455_ordinal_left.png, s0455_ordinal_right.png, s0455_fit_left.png, s0455_fit_right.png, s0455_beta_left.png, s0455_beta_right.png'),
(456,'P0875',16,'power with exponent','Potenz mit dem Exponenten',
r'The scan 456 setup and point I show sixteen curled betas: five in the period setup, eight through the two power expansions, and three in the final coefficient paragraph. All sixteen are corrected in each edition. The two printed \(\varbeta^{\mathrm{tae}}\) clauses respectively introduce the power of \(t\) and the powers of \(u,u^{\prime}\); English “power with exponent” and “powers with exponent” preserve those two precise beta exponents.',
r'Scan 456 has two raised tae endings after the curled beta: the first before the expansion of \(t\), the second before the joint expansion of \(u\) and \(u^{\prime}\). German translates them respectively as “Potenz mit dem Exponenten \(\varbeta\)” and “Potenzen mit dem Exponenten \(\varbeta\)”. The five setup, eight expansion and three concluding curly-beta glyphs have their corrected German counterparts through P0875; neither exponent value nor its base has been changed.',
's0456_setup_left.png, s0456_setup_right.png, s0456_i_a_left.png, s0456_i_a_right.png, s0456_i_b_left.png, s0456_i_b_right.png, s0456_i_c_left.png, s0456_i_c_right.png'),
(457,'P0876',16,'power lower','niedrigere Potenz',
r'Point II on scan 457 has sixteen curled beta forms, from the exponent of \(x\) in its opening equation through the last \((\varbeta\gamma,1)\). Each is corrected in the original and both counterparts. Its raised ta in the power clause maps to English “the one with exponent \(\varbeta\)”; its italic i. e. before the root equation maps to “that is”. The same bases, exponents, period labels and ordering accompany those translated phrases.',
r'The scan 457 point II power phrase visibly reads \(\varbeta^{\mathrm{ta}}\), and the later explanatory abbreviation i. e. stands immediately before the equation \(x^{\varbeta}-T=0\). German supplies “diejenige mit dem Exponenten \(\varbeta\)” and “d. h.” in those respective locations. Its sixteen looped beta counterparts throughout point II are included in P0876; the remaining flag is the exact linguistic replacement of the Latin ending and abbreviation.',
's0457_ii_a_left.png, s0457_ii_a_right.png, s0457_ii_b_left.png, s0457_ii_b_right.png'),
(458,'P0877',4,'Of the many observations','Von der großen Zahl',
r'The final observation paragraph on scan 458 visibly has four curled betas: the equation exponent, the number of parts, the radical index, and \(\varbeta=3\). All four are corrected in the original, English and German. The printed e. g. just before that final example has its English counterpart “e.g.” in the same position; the following value three and the trisection statement are preserved.',
r'Scan 458 prints e. g. between the statement about angle division and the example \(\varbeta=3\), followed by sola trisectio anguli. German maps that connective to “z. B.” before the same value and “nur die Dreiteilung eines Winkels” after it. P0877 carries the four curly-beta glyphs of this paragraph, including the raised radical index, into German and the other editions; the abbreviation comparison therefore has this precise textual explanation.',
's0458_example_left.png, s0458_example_right.png'),
(459,'P0878',1,'pure power equation of degree','reinen Potenzgleichung vom Grad',
r'Scan 459 opens with a curled beta in \(\varbeta=n-1\); its counterpart is corrected in all three texts. The following \(n-1^{\mathrm{ti}}\) gradus maps to English “degree \(n-1\)” with the identical equation \(x^{n-1}-T=0\). In article 361 the printed i. e. between the question of root assignments and the two cosine-sine examples maps to “that is”, with both displayed example expressions preserved.',
r'At the opening of scan 459 the degree phrase visibly carries ti after \(n-1\), and article 361 later prints i. e. immediately before its two cosine-sine root examples. German gives “vom Grad \(n-1\)” and “d. h.” in the corresponding clauses; its opening curled-beta equation was repaired through P0878. The two residual comparison signatures are thus traced to their exact German degree and explanatory wording.',
's0459_opening_left.png, s0459_opening_right.png, s0459_ie_left.png, s0459_ie_right.png'),
(463,'P0880',2,'the coefficients','die Koeffizienten',
r'Point II on scan 463 prints a curled beta as the coefficient of \(x^{f-2}\) and again in the following coefficient list. Both are corrected in the original and both translations. The source math span \(Y=0\quad i.\ e.\) is followed by the named root quantities; English retains \(Y=0\), the separator and those quantities, translating only i. e. to “that is” in the same span.',
r'The scan 463 coefficient paragraph puts i. e. directly after \(Y=0\), introducing the quantities \(\varphi\omega,\varphi a\omega,\varphi b\omega\). German keeps that equation and ordered list and supplies “d. h.” for the printed Latin abbreviation. Its two locally printed curly-beta coefficients, in the polynomial and coefficient list, were corrected under P0880; the residual flag is fully accounted for by that local connective.',
's0463_ii_left.png, s0463_ii_right.png')]

def page_bounds(t,page):
 s=t.index(r'\SourceLeaf{'+str(page)+'}')
 m=re.search(r'\\SourceLeaf\{',t[s+1:]);e=s+1+m.start() if m else len(t)
 return s,e

def scope_bounds(t,page,lang):
 s,e=page_bounds(t,page)
 if page==455:s=t.index(r'\Article{360}',s,e)
 elif page==457:
  s=t.index('II. ',s,e);e=t.index('III. ',s,e)
 elif page==458:
  key={'original':'Ex magno numero observationum','english':'Of the many observations','german':'Von der großen Zahl'}[lang]
  s=t.index(key,s,e);e=t.index('\r\n\r\n' if '\r\n' in t else '\n\n',s,e)
 elif page==459:
  s=t.index(r'\(\beta=n-1\)',s,e);e=s+len(r'\(\beta=n-1\)')
 elif page==463:s=t.index('II. ',s,e)
 return s,e

def fix_beta(s):
 return s.replace(r'^\beta',r'^{\varbeta}').replace(r'\beta',r'\varbeta')

def apply(page,pid,expected,lang,rel,bounds,offset=0):
 t=active_path(rel).read_bytes().decode('utf-8');s,e=bounds(t)
 scope=t[s:e];assert scope.count(r'\beta')==expected,(page,lang,scope.count(r'\beta'),expected)
 rows=[];ordinal=0
 for m in c.cp.MATH.finditer(scope):
  before=m.group();n=before.count(r'\beta')
  if not n:continue
  ordinal+=n;after=fix_beta(before)
  why=f'Native scan {page}, personally read curled beta occurrence(s) {offset+ordinal-n+1}–{offset+ordinal}: the looped head and rounded lower bowl are visible in the bounded passage. The exact surrounding formula is retained; braces around a formerly bare superscript contain the replacement macro without adding printed matter.'
  rows.append({'volume':'I','scan page':str(page),'file':rel,'line':str(t[:s+m.start()].count('\n')+1),'before':before,'after':after,'kind':'source glyph correction' if lang=='original' else 'source-reading counterpart',('what the scan shows' if lang=='original' else 'why'):why,'place':pid})
 assert ordinal==expected
 new=t[:s]+fix_beta(scope)+t[e:]
 dest=ROOT/'out/repo'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(new.encode('utf-8'))
 append_tsv({'original':'CHANGES_ORIGINAL.tsv','english':'CHANGES_EN.tsv','german':'CHANGES_DE.tsv'}[lang],rows)
 print(page,lang,expected,'glyphs',len(rows),'exact span edits')

# Two additional forms immediately above Article 351, independently noted by root.
for lang in ['original','english','german']:
 rel='original-language/volume-I/continuation_native362_483/body.tex' if lang=='original' else f'translations/volume_I/{lang}/sections/seventh_section_347_350.tex'
 def before351(t):
  s,e=page_bounds(t,435);a=t.find(r'\Article{351}',s,e)
  return s,(a if a>=0 else e)
 apply(435,'P0868',2,lang,rel,before351,15)
addition=r' The immediately preceding paragraph on the same scan also visibly prints the curled beta in \(\varbeta\gamma=n-1\) and \(A+a(\varbeta\gamma,1)\). These two additional local forms have now been corrected in all three editions, bringing this place to seventeen curly-beta glyphs per edition.'
for pid in ['P0868','P0931']:
 row=next(r for r in read_tsv('PLACES_DONE.tsv') if r['id']==pid)
 update_row('PLACES_DONE.tsv','id',pid,{'what the scan shows':row['what the scan shows']+addition})
event('P0868','i_flags_late',r'Read the preceding scan435 paragraph in s0435_a_left/right at native resolution and inspected its three textual counterparts. Added two exact beta-form repairs per edition: \(\varbeta\gamma=n-1\) and \(A+a(\varbeta\gamma,1)\). The earlier article351 repair remains; total17 glyphs per edition.')
append_markdown('REPORT_EXCEPTIONS.md','\n### P0868 / P0931 — two additional scan435 forms\n\n'+addition.strip()+' Native crops: `knowledge/CHEATSHEET/cases/C3_I_late/s0435_a_left.png` and `knowledge/CHEATSHEET/cases/C3_I_late/s0435_a_right.png`. The earlier ordinal explanation remains applicable.\n')

for page,pid,expected,enkey,dekey,en,de,crops in cases:
 for lang in ['original','english','german']:
  rel='original-language/volume-I/continuation_native362_483/body.tex' if lang=='original' else loc(page,lang,enkey if lang=='english' else dekey)[0]
  apply(page,pid,expected,lang,rel,lambda t:scope_bounds(t,page,lang))
 for place,lang,key,ev,status,tr in [(pid,'english',enkey,en,'corrected','carried into English and German'),(f'P{int(pid[1:])+63:04}','german',dekey,de,'exception recorded','nothing changed')]:
  rel,line=loc(page,lang,key)
  add_place(place,ev,status,tr,'i_flags_late',file=rel,line=line)
  append_markdown('REPORT_EXCEPTIONS.md',f'\n### {place} — Volume I, scan {page}, {lang.capitalize()} comparison\n\n{ev}\n\nNative-resolution crops personally read: '+', '.join('`knowledge/CHEATSHEET/cases/C3_I_late/'+x.strip()+'`' for x in crops.split(','))+'. Both translated counterparts were inspected. The glyph repair is recorded separately from the precise linguistic correspondence described here.\n')
