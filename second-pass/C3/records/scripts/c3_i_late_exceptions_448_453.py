import sys
sys.path.insert(0,'out/scripts')
from c3_i_late_record_helpers import pair
pair(872,448,'equation of degree','Gleichung vom Grad',
r'The opening of article 357 visibly reads Sit aequatio \(m^{\mathrm{ti}}\) gradus and then names \(m\) roots in \((m,1)\). English “equation of degree \(m\)” carries the raised ti into the degree construction, while the subsequent root count and period remain \(m\) and \((m,1)\). The single signature difference has this exact local counterpart.',
r'At scan 448 the raised ti is attached to the first \(m\) in article 357; the second \(m\), the root count, has no suffix. German gives “Die Gleichung vom Grad \(m\)” and then “die \(m\) Wurzeln in der Periode \((m,1)\)”. The two grammatical roles and both values are preserved at their own printed positions.',
's0448_degree_left.png, s0448_degree_right.png')
pair(873,453,'times a square','-Fache eines Quadrats',
r'Two native scan 453 passages visibly print quadratum \(27^{\mathrm{plex}}\): the first just before the displayed decomposition, the second after the equality of the two squared pairs. English renders each as “\(27\) times a square”. The raised plex is the multiplicative ending attached to 27; the exact local translation replaces that suffix with “times” and preserves the square and multiplier in both occurrences.',
r'Scan 453 has raised plex after 27 twice, once in the initial decomposition statement and once when that decomposition is assumed known. German gives “das \(27\)-Fache eines Quadrats” in both corresponding passages. Thus plex maps to “-Fache”, and the same number 27 modifies the same square at each location; both reported superscript signatures have explicit counterparts.',
's0453_first_left.png, s0453_first_right.png, s0453_second_left.png, s0453_second_right.png')
print('Recorded four specific exceptions')
