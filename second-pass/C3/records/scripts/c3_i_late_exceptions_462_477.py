"""Record the last ten personally scan-read translation comparisons."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from c3_i_late_record_helpers import pair
cases=[
(879,462,'an equation of degree','eine Gleichung vom Grad',
r'The scan 462 clause about \(Z=0\) prints \(n-1^{\mathrm{ti}}\) ordinis. English gives “an equation of degree \(n-1\)” at that same equation, and preserves the subsequent trigonometric root list and the \(e\) factors of degree \(f\). The raised Latin ending has its exact grammatical counterpart in “of degree”; the numeric expression remains \(n-1\).',
r'At scan 462 the raised ti belongs to the order phrase immediately after the declaration that \(Z=0\) is an equation. German maps the complete phrase \(n-1^{\mathrm{ti}}\) ordinis to “eine Gleichung vom Grad \(n-1\)” and retains the same following sine or trigonometric root description. The comparison therefore traces one ordinal suffix to one explicit degree phrase.',
's0462_degree_left.png, s0462_degree_right.png'),
(881,467,r'\(\text{e.g.}\)',r'\(\text{z.\,B.}\)',
r'Scan 467 shows two italic example abbreviations: e. g. after Ita before \(n=17\), and e.g. before the list of divisions into 7, 11, 13, 19 parts. English places “e.g.” at each corresponding location. Both surrounding examples, including the first cosine expression and the final four integer values, retain their original roles and order; only the abbreviation typography in the math spans is replaced.',
r'The two scan 467 example markers have different printed spacing: the upper e. g. precedes the \(n=17\) cosine example, while the lower e.g. introduces 7, 11, 13, 19 parts. German uses “z. B.” before those same two examples. This gives a separate, local correspondence for each source abbreviation without changing either mathematical example.',
's0467_eg_top_left.png, s0467_eg_top_right.png, s0467_eg_bottom_left.png, s0467_eg_bottom_right.png'),
(882,468,'further equations of degree','weitere Gleichungen vom Grad',
r'Scan 468 has three raised ti degree endings: one after \(a\) in the clause counting \(\alpha-1\) further equations, and one after each of \(p,p^{\prime}\) later. English gives “further equations of degree \(a\)” and “equations of degree \(p,p^{\prime}\)”, preserving the degree values, their order, and the count \(\alpha-1\). Those two degree constructions carry all three Latin suffixes.',
r'The first scan 468 gradus clause visibly reads \(a^{\mathrm{ti}}\), while the later pair reads \(p^{\mathrm{ti}},p^{\prime\mathrm{ti}}\). German supplies “weitere Gleichungen vom Grad \(a\)” in the first location and “Gleichungen vom Grad \(p,p^{\prime}\)” in the second. The prime remains attached to the second degree value, and the translated Grad wording supplies each raised ordinal ending.',
's0468_degree_a_left.png, s0468_degree_a_right.png, s0468_degree_p_left.png, s0468_degree_p_right.png'),
(883,470,r'\(17\)th century',r'\(17\). Jahrhunderts',
r'The Additamenta entry for article 28 on scan 470 visibly prints \(17^{\mathrm{mi}}\) saeculi before Bachet de Meziriac. English gives “\(17\)th century” before the same name. The raised Latin ordinal ending mi corresponds exactly to the English suffix th, while the century number and its attribution remain at the same local place.',
r'Scan 470 places the superscript mi after 17 in the century phrase attached to Bachet de Meziriac. German renders that phrase as “des \(17\). Jahrhunderts”, using its ordinal point after the same number. The raised mi and the German point have this explicit grammatical correspondence within the retained century statement.',
's0470_century_left.png, s0470_century_right.png'),
(884,477,r'\(\surd(bb-ac)\)',r'\(\surd(bb-ac)\)',
r'The scan 477 contents entry for article 155 visibly has a bare radical followed by \((bb-ac)\), with no top rule. The original form \(\BareRoot{(bb-ac)}\) expands, with its empty optional index, to \(\mathord{\surd}{(bb-ac)}\). English writes \(\surd(bb-ac)\). The explicit atom correspondence is the same radical glyph followed by the opening parenthesis, b, b, minus, a, c, and closing parenthesis, with the same internal binary-minus spacing; the outer ordinary groups insert no inter-atom space at this position. The local formula therefore represents the same visible expression.',
r'In the scan 477 line “Valores expr.”, the radical sign has no horizontal vinculum and immediately precedes the parenthesized expression \(bb-ac\). German preserves precisely that sequence as \(\surd(bb-ac)\). The source helper takes its empty-index branch: \(\BareRoot{(bb-ac)}\) becomes \(\mathord{\surd}{(bb-ac)}\); removing these two ordinary grouping wrappers at the boundary before the opening parenthesis and at the end of the math span preserves every printed glyph and its inter-atom spacing. This expansion supplies the exact local correspondence.',
's0477_barless_left.png, s0477_barless_right.png')]
for args in cases:pair(*args)
