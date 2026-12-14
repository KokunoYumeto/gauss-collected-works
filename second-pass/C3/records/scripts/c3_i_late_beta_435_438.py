"""Apply 28 individually scan-read curled beta glyphs in marked passages."""
from pathlib import Path
import sys,re,csv
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import append_tsv,append_markdown,add_place,active_path
from c3_i_late_record_helpers import loc
import c3_i_late_context as c
ROOT=Path(__file__).resolve().parents[2]
cases=[
(435,'P0868',15,'equation of degree','Gleichung vom Grad',
r'The article 351 paragraph visibly has fifteen curled beta letters: the root count, the three-term coefficient display, the period counts and replacements, the degree clause, its following coefficient and equality, the two later period lengths, and the final smallness clause. Those exact occurrences are now \(\varbeta\) in the original and both translations. The raised ti in \(\varbeta^{\mathrm{ti}}\) gradus maps locally to English “degree \(\varbeta\)” and German “Grad \(\varbeta\)”; that ordinal comparison remains a justified wording exception.',
r'The scan 435 degree phrase shows a curled beta followed by raised ti, with the same curled letter in the fourteen other positions of article 351’s first paragraph. German now carries all fifteen glyph counterparts through the corrections recorded under P0868. Its “Gleichung vom Grad \(\varbeta\)” supplies the grammatical degree construction of \(\varbeta^{\mathrm{ti}}\) gradus, so the residual comparison signature is accounted for exactly.',
's0435_article_start_left.png, s0435_article_start_right.png, s0435_b_left.png, s0435_b_right.png, s0435_article_end_left.png, s0435_article_end_right.png'),
(437,'P0869',6,'equation of degree','Gleichung vom Grad',
r'Scan 437 prints raised ti in the \(\alpha\) degree of equation \((A)\) and the curly-beta degree of \((B)\). The first paragraph has curly beta in the factor list, both displayed factorization positions, and the period count; the final paragraph has it in the degree and root count. All six glyphs are corrected to \(\varbeta\) in the three editions. English “degree \(\alpha\)” and “degree \(\varbeta\)”, with German “Grad” in the same clauses, carry the two Latin ordinal endings.',
r'The two scan 437 ordinal clauses are \(\alpha^{\mathrm{ti}}\) gradus \((A)\) above and \((B)\) \(\varbeta^{\mathrm{ti}}\) gradus below. German preserves those degree values as “Grad \(\alpha\)” and “Grad \(\varbeta\)”. The curled beta shape in the lower clause and its root count, plus the four upper occurrences, has been carried into German together with the original and English under P0869; only the explicitly translated ordinal endings remain in this comparison.',
's0437_a_left.png, s0437_a_right.png, s0437_last_left.png, s0437_last_right.png'),
(438,'P0870',7,'other equations of degree','weitere Gleichungen vom Grad',
r'The scan 438 passages show seven curled betas: in \(a=\varbeta b\), the degree and root-count clauses, \(\varbeta=2\), and the three later products containing \(\alpha\varbeta\). Their glyphs are corrected in all three texts. Five visible degree suffixes remain accounted for locally: one \(\varbeta^{\mathrm{ti}}\), three \(\gamma^{\mathrm{ti}}\), and one \(\zeta^{\mathrm{ti}}\) each maps to the corresponding English “degree” and German “Grad” phrase without changing its degree letter.',
r'Scan 438 visibly carries ti after the curly-beta degree once, after gamma in three successive degree clauses, and after zeta in the final paragraph. German names precisely those five values after “Grad”: \(\varbeta,\gamma,\gamma,\gamma,\zeta\). Its seven curled beta counterparts in the surrounding marked passages were repaired under P0870. The remaining five source superscript signatures correspond exactly to the five translated degree constructions.',
's0438_a_left.png, s0438_a_right.png, s0438_b_left.png, s0438_b_right.png, s0438_c_left.png, s0438_c_right.png')]
for page,pid,expected,enkey,dekey,en,de,crops in cases:
 for lang in ['original','english','german']:
  rel='original-language/volume-I/continuation_native362_483/body.tex' if lang=='original' else loc(page,lang,enkey if lang=='english' else dekey)[0]
  t=active_path(rel).read_bytes().decode('utf-8')
  if page==435:
   s=t.index(r'\Article{351}');e=t.index('\r\n\r\n' if '\r\n' in t else '\n\n',s)
  else:
   s=t.index(r'\SourceLeaf{'+str(page)+'}')
   m=re.search(r'\\SourceLeaf\{',t[s+1:]);e=s+1+m.start() if m else len(t)
  scope=t[s:e]
  if page==435 and lang=='original':
   assert scope.count(r'\varbeta')==15 and r'\beta' not in scope
   print('435 original already applied and recorded before locator repair');continue
  assert scope.count(r'\beta')==expected,(page,lang,scope.count(r'\beta'))
  rows=[];ordinal=0
  for m in c.cp.MATH.finditer(scope):
   before=m.group();n=before.count(r'\beta')
   if not n:continue
   after=before.replace(r'\beta',r'\varbeta');ordinal+=n
   why=f'Native scan {page}, curled beta occurrence(s) {ordinal-n+1}–{ordinal} of {expected} in the personally read marked passage: each has a curled head and rounded closed lower bowl. All surrounding letters, suffixes and operations are retained.'
   rows.append({'volume':'I','scan page':str(page),'file':rel,'line':str(t[:s+m.start()].count('\n')+1),'before':before,'after':after,'kind':'source glyph correction' if lang=='original' else 'source-reading counterpart',('what the scan shows' if lang=='original' else 'why'):why,'place':pid})
  assert ordinal==expected
  new=t[:s]+scope.replace(r'\beta',r'\varbeta')+t[e:]
  dest=ROOT/'out/repo'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(new.encode('utf-8'))
  append_tsv({'original':'CHANGES_ORIGINAL.tsv','english':'CHANGES_EN.tsv','german':'CHANGES_DE.tsv'}[lang],rows)
  print(page,lang,'glyphs',expected,'exact span edits',len(rows))
 for place,lang,key,ev,status,tr in [(pid,'english',enkey,en,'corrected','carried into English and German'),(f'P{int(pid[1:])+63:04}','german',dekey,de,'exception recorded','nothing changed')]:
  rel,line=loc(page,lang,key)
  add_place(place,ev,status,tr,'i_flags_late',file=rel,line=line)
  append_markdown('REPORT_EXCEPTIONS.md',f'\n### {place} — Volume I, scan {page}, {lang.capitalize()} comparison\n\n{ev}\n\nNative-resolution crops personally read: '+', '.join('`knowledge/CHEATSHEET/cases/C3_I_late/'+x.strip()+'`' for x in crops.split(','))+'. The source and both translated phrases were inspected; the Latin ordinal endings retain the specific counterparts explained here.\n')
