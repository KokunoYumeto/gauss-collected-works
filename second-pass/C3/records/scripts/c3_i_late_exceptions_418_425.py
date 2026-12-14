import sys
sys.path.insert(0,'out/scripts')
from c3_records import add_place,append_markdown,active_path
cases=[
(858,418,'seventh_section_335_340.tex','of degree \\(p\\)','vom Grad \\(p\\)',
r'Three printed instances of \(p^{\mathrm{ti}}\) gradus in article 336 refer successively to the angle equation, the \(\lambda-1\) equations, and the same number of equations; the last example has \(17^{\mathrm{mi}}\) gradus. English gives “of degree \(p\)” at each of those three positions and “of degree \(17\)” for the 289-gon. The printed ti/mi endings supply the Latin ordinal construction, with each degree number preserved.',
r'At the bottom of scan 418, the degree suffix ti is legible after each of the three \(p\) letters, and mi after 17 in the 289-sided polygon example. German carries the four values into “vom Grad \(p\)” three times and “vom Grad \(17\)” once; that construction supplies the grammatical role of the printed \(p^{\mathrm{ti}}\) and \(17^{\mathrm{mi}}\).',
's0418_degrees_left.png, s0418_degrees_right.png'),
(859,419,'seventh_section_335_340.tex','equations of degree \\(n\\)','Gleichungen vom Grad \\(n\\)',
r'The opening of article 337 prints aequationum \(n^{\mathrm{ti}}\) gradus; after equations I–III it prints ad gradum \(m^{\mathrm{tum}}\). English maps those exact phrases to “equations of degree \(n\)” and “to degree \(m\)”; the raised ti/tum endings are accounted for by the degree wording and both variables are retained.',
r'The native scan 419 crops show the raised ti at \(n\) before the line beginning gradus exprimi, and tum at \(m\) in facile ad gradum. German has “Gleichungen vom Grad \(n\)” and “auf den Grad \(m\)” in the corresponding opening and reduction sentences, preserving both degree values and translating their Latin ordinal grammar.',
's0419_nth.png, s0419_degree_context.png, s0419_mth.png'),
(860,420,'seventh_section_335_340.tex','the \\(\\lambda\\)-th powers','die \\(\\lambda\\)-ten Potenzen',
r'Article 338 visibly prints potestates \(\lambda^{tae}\) radicum aequationis \((W)\); the line below names a given positive integer exponent. English “the \(\lambda\)-th powers of the roots of the equation \((W)\)” carries the tae ordinal ending into “-th” and leaves the exponent \(\lambda\) unchanged.',
r'In scan 420 the small italic tae stands raised after \(\lambda\) in the problem statement, followed by radicum aequationis \((W)\). German translates the whole construction as “die \(\lambda\)-ten Potenzen der Wurzeln der Gleichung \((W)\)”; the raised Latin ending corresponds exactly to the German “-ten” attached outside the math span.',
's0420_lambda.png'),
(861,423,'seventh_section_341_344.tex','powers of order \\(n-1\\)','Potenzen mit dem Exponenten \\(n-1\\)',
r'The scan lists quadrata, cubi, biquadrata, then potestates \(n-1^{tae}\) radicum in \(\mathfrak P\); both the minus sign and raised tae are clear across the paired crops. English gives “squares, cubes, fourth powers” followed by “powers of order \(n-1\)”, carrying the final Latin ordinal into the stated power order.',
r'The first paragraph of scan 423 visibly ends the successive-power list with \(n-1^{tae}\), immediately before radicum in \(\mathfrak P\). German “Potenzen mit dem Exponenten \(n-1\)” names that same final exponent after the squares, cubes and fourth powers; the only signature discrepancy is the locally translated tae ending.',
's0423_degree.png, s0423_degree_right.png'),
(862,424,'seventh_section_341_344.tex','an equation of degree \\(\\alpha\\)','eine Gleichung vom Grad \\(\\alpha\\)',
r'Article 342 prints raised ti in the separate \(\alpha\) and beta degree phrases and again on all three letters in the final \(\alpha,\beta,\gamma\) degree list. English has an equation “of degree \(\alpha\)”, an equation “of degree \(\beta\)”, and equations “of degrees \(\alpha,\beta,\gamma\)”; the five printed ordinal endings are carried by those exact degree constructions.',
r'At scan 424 the two individual gradus clauses and the final three-letter gradus list all visibly carry raised ti. German maps them respectively to “vom Grad \(\alpha\)”, “vom Grad \(\beta\)”, and “der Grade \(\alpha,\beta,\gamma\)”; all five degree letters remain in their corresponding positions while the Latin endings are translated in prose.',
's0424_degrees_left.png, s0424_degrees_right.png'),
(863,425,'seventh_section_341_344.tex','\\relax[\\lambda],[\\lambda g]','\\relax[\\lambda],[\\lambda g]',
r'The printed first display is \([\lambda],[\lambda g],[\lambda gg]\ldots[\lambda g^{n-2}]\) cum \(\Omega\); the lower display pairs \([\lambda],[\lambda h],[\lambda hh]\ldots[\lambda h^{f-1}]\) with \([\lambda],[\lambda H],[\lambda H^2]\ldots[\lambda H^{f-1}]\). English preserves every bracket and exponent and translates cum as “with”. Its two additional leading \(\relax\) commands execute without adding a mathematical atom, so deleting just those commands yields the source formulas with that word translated.',
r'The native scan 425 crops show the complete lambda–g list ending in \([\lambda g^{n-2}]\), and the lower lambda–h/lambda–H lists ending in \([\lambda h^{f-1}]\) and \([\lambda H^{f-1}]\). German has those same bracketed terms and translates cum as “mit”. In its two flagged displays the inserted leading \(\relax\) consumes no printed character and contributes no math atom; omitting those tokens leaves precisely the corresponding source expressions and translated word.',
's0425_list_top_left.png, s0425_list_top_right.png, s0425_list_bottom.png'),
]
for num,page,name,enkey,dekey,en,de,crops in cases:
 for num2,lang,key,evidence in [(num,'english',enkey,en),(num+63,'german',dekey,de)]:
  rel=f'translations/volume_I/{lang}/sections/{name}'
  lines=active_path(rel).read_text().splitlines()
  loc=[i+1 for i,s in enumerate(lines) if key in s]
  assert loc,(page,lang,key)
  pid=f'P{num2:04}'
  add_place(pid,evidence,'exception recorded','nothing changed','i_flags_late',file=rel,line=loc[0])
  append_markdown('REPORT_EXCEPTIONS.md',f'\n### {pid} — Volume I, scan {page}, {lang.capitalize()} comparison\n\n{evidence}\n\nNative-resolution crops personally read: '+', '.join('`knowledge/CHEATSHEET/cases/C3_I_late/'+x.strip()+'`' for x in crops.split(','))+'. The counterpart text in both translations was inspected.\n')
print('Recorded',len(cases)*2,'specific exceptions')
