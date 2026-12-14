import sys
sys.path.insert(0,'out/scripts')
from c3_i_late_record_helpers import pair
pair(864,429,'power with exponent','Potenz mit dem Exponenten',
r'The two-line passage after equation I visibly reads valores potestatum ipsius \(p\) usque ad \(e-1^{\mathrm{tam}}\), followed by \(e-2\) further equations. English renders that precise endpoint as “the power with exponent \(e-1\)”; the raised tam supplies the Latin ordinal ending and the exponent and following equation count are both retained.',
r'On scan 429 the raised tam follows the final 1 of \(e-1\) in the clause concerning powers of \(p\). German has “die Werte der Potenzen von \(p\) bis zur Potenz mit dem Exponenten \(e-1\)”, followed by the same \(e-2\) further equations. The wording gives the exact power order expressed by the Latin ending.',
's0429_power_left.png, s0429_power_right.png')
pair(865,430,'degree certainly does not exceed','über den Grad',
r'At the top of scan 430 the polynomial \(\mathfrak Mp^{e-1}+\mathrm{etc.}+\mathfrak Bp+\mathfrak A=0\) is followed by ultra gradum \(e-1^{\mathrm{tum}}\); later in that sentence the distinct-value count is printed as plain \(e-1\). English “its degree certainly does not exceed \(e-1\)” maps the first occurrence and retains the later plain count. Only the degree phrase carries the translated tum ending.',
r'The scan 430 opening paragraph prints gradum \(e-1^{\mathrm{tum}}\), with tum raised, before plures quam \(e-1\) valores. German supplies “nicht über den Grad \(e-1\) hinausgeht” and then “nicht mehr als \(e-1\) verschiedene Werte”. Each occurrence corresponds to its own printed role; the degree wording accounts for the suffix on the former.',
's0430_degree_left.png, s0430_degree_right.png')
pair(866,432,'replacing \\((f,g)\\)','\\((f,g)\\) durch',
r'The printed substitution sentence reads pro \((f,1)\) substituitur \((f,k)\); pro \((f,g),(f,kg)\) et generaliter pro \((f,p),(f,kp)\). English explicitly repeats the inherited substitution with “replacing \((f,g)\) by \((f,kg)\)” and “\((f,p)\) by \((f,kp)\)”. Splitting each source comma-pair at that comma and inserting the translated connector gives exactly the two target math spans, with every coordinate retained.',
r'Native scan 432 shows the pairs \((f,g),(f,kg)\) and \((f,p),(f,kp)\) after the earlier word substituitur. German renders them “\((f,g)\) durch \((f,kg)\)” and “\((f,p)\) durch \((f,kp)\)”. The exact correspondence separates each printed comma-pair into its two ordered terms and carries the repeated substitution relation with “durch”; no coordinate changes.',
's0432_pairs_left.png, s0432_pairs_right.png, s0432_pairs_full_left.png, s0432_pairs_full_right.png')
pair(867,434,'positions \\(\\alpha+1','\\(\\alpha+1,\\allowbreak',
r'The coefficient-comparison paragraph on scan 434 visibly gives \(\alpha+1^{\mathrm{to}},\alpha+2^{\mathrm{to}},\alpha+3^{\mathrm{to}}\), then \(\mu+1^{\mathrm{tus}},\alpha+\mu+1^{\mathrm{tus}},2\alpha+\mu+1^{\mathrm{tus}}\ldots\nu\alpha+\mu+1^{\mathrm{tus}}\). English retains all seven indexed expressions and introduces them as “positions” in the two corresponding clauses. That word carries the ordinal function of the printed to/tus endings.',
r'In scan 434 the first three coefficient positions carry raised to and the later four displayed positions carry raised tus. German keeps the exact lists \(\alpha+1,\alpha+2,\alpha+3\) and \(\mu+1,\alpha+\mu+1,2\alpha+\mu+1\ldots\nu\alpha+\mu+1\), attaching them to “Stelle” and “Stellen”. Those translated nouns account for each printed ordinal suffix while preserving the ordered positions.',
's0434_ordinals_left.png, s0434_ordinals_right.png')
pair(871,439,'other equations of degree','weiteren Gleichungen vom Grad',
r'The opening lines of scan 439 show \(\frac{n-1}{\zeta}-1\) aliarum aequationum \(\zeta^{\mathrm{ti}}\) gradus; ti is visibly raised above the zeta. English gives the same number of “other equations of degree \(\zeta\)”, transferring the Latin ordinal construction into the degree phrase and retaining both zeta occurrences.',
r'The native scan 439 crop joins the count \(\frac{n-1}{\zeta}-1\) to aequationum \(\zeta^{\mathrm{ti}}\) gradus. German has “\(\frac{n-1}{\zeta}-1\) weiteren Gleichungen vom Grad \(\zeta\)”. The printed ti belongs to that degree construction, which the German wording supplies without changing the displayed count or degree.',
's0439_ordinal_left.png, s0439_ordinal_right.png')
print('Recorded ten individually read exceptions')
