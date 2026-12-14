"""Independent finite coefficient-map check for the printed Article11 count.

No input from the root worker's finite_count.json is used.
"""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import product
import csv
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import OUT, active_path, event

D = OUT / 'knowledge/CHEATSHEET/cases/G026'
VARIABLES = tuple('abcd')
BASIS = ('ab', 'ac', 'ad', 'bc', 'bd', 'cd')
INPUT_SUPPORT = ((1, 1, 0, 0), (0, 0, 1, 1))
VIEWED = [
    'III52_article11_a_left.png', 'III52_article11_a_right.png',
    'III52_article11_b_left.png', 'III52_article11_b_right.png',
    'III52_article11_c_left.png', 'III52_article11_c_right.png',
    'III53_article11_left.png', 'III53_article11_right.png',
]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def image_support(word):
    """Substitute a,b,c,d by word[0:4] in each input exponent vector."""
    result = Counter()
    for exponents in INPUT_SUPPORT:
        output = [0, 0, 0, 0]
        for i, exponent in enumerate(exponents):
            output[VARIABLES.index(word[i])] += exponent
        result[tuple(output)] += 1
    return result


def monomial(exponents):
    return ''.join(v * n for v, n in zip(VARIABLES, exponents)) or '1'


def main():
    rows = []
    # This exhaustive Cartesian enumeration retains exactly the bijections.
    for word in product(VARIABLES, repeat=4):
        if len(set(word)) != 4:
            continue
        support = image_support(word)
        coefficients = {monomial(k): v for k, v in support.items()}
        vector = tuple(coefficients.get(m, 0) for m in BASIS)
        expression = '+'.join(m for m in BASIS if coefficients.get(m) == 1)
        rows.append({
            'input images of (a,b,c,d)': ''.join(word),
            'substitution': dict(zip(VARIABLES, word)),
            'ordered substituted terms': [word[0] + word[1], word[2] + word[3]],
            'monomial support with coefficients': [{'exponent vector (a,b,c,d)': list(k), 'coefficient': v} for k, v in sorted(support.items())],
            'coefficient vector in (ab,ac,ad,bc,bd,cd)': list(vector),
            'polynomial': expression,
        })
    classes = defaultdict(list)
    for row in rows:
        classes[row['polynomial']].append(row['input images of (a,b,c,d)'])
    assert len(rows) == len({r['input images of (a,b,c,d)'] for r in rows}) == 24
    assert dict((k, len(v)) for k, v in classes.items()) == {'ab+cd': 8, 'ac+bd': 8, 'ad+bc': 8}
    assert len({tuple(r['coefficient vector in (ab,ac,ad,bc,bd,cd)']) for r in rows}) == 3
    assert next(r for r in rows if r['input images of (a,b,c,d)'] == 'cdab')['coefficient vector in (ab,ac,ad,bc,bd,cd)'] == [1, 0, 0, 0, 0, 1]
    certificate = {
        'worker': 'iii_pages', 'claim id': 'C2-III-11', 'place': 'P0828',
        'coefficient ring': 'Z[a,b,c,d]', 'input polynomial': 'ab+cd',
        'input monomial exponent vectors': INPUT_SUPPORT,
        'map': 'For a substitution word s=(s0,s1,s2,s3), a maps to s0, b to s1, c to s2, d to s3. Each input exponent vector e maps to e_new[j]=sum(e[i] for i with s[i]=VARIABLES[j]); coefficients of equal exponent vectors are added. This is the explicitly defined variable-substitution homomorphism of Z[a,b,c,d].',
        'equality criterion': 'Polynomials are represented by their integer coefficients on the monomial basis. Equal coefficient functions are equal polynomials; the listed three outputs have different coefficients, already at ab, ac and ad respectively.',
        'listed within-group symmetries': {'swap a,b': 'bacd -> ba+cd -> ab+cd', 'swap c,d': 'abdc -> ab+dc -> ab+cd'},
        'additional demonstrated symmetry': 'cdab -> cd+ab -> coefficient vector (1,0,0,0,0,1), the same vector as abcd',
        'parameters': {'m': 4, 'mu': 4, 'nu': 2, 'nu-prime': 2},
        'printed numerator evaluated': 4 * 3 * 2 * 1,
        'printed denominator evaluated': (1 * 2) * (1 * 2),
        'printed quotient evaluated': (4 * 3 * 2 * 1) // ((1 * 2) * (1 * 2)),
        'actual distinct polynomial count': len(classes),
        'complete substitution map': rows,
        'fibres': dict(classes),
        'scope': 'Finite example only. No replacement general theorem is asserted and no edition text is modified.'
    }
    (D / 'independent_substitution_map.json').write_text(json.dumps(certificate, indent=2) + '\n')
    with (D / 'independent_substitution_map.tsv').open('w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['images of a,b,c,d', 'ordered substituted terms', 'coefficient vector: ab,ac,ad,bc,bd,cd', 'polynomial'])
        for r in rows:
            w.writerow([r['input images of (a,b,c,d)'], '+'.join(r['ordered substituted terms']), ','.join(map(str, r['coefficient vector in (ab,ac,ad,bc,bd,cd)'])), r['polynomial']])
    regions = json.loads((D / 'native_regions.json').read_text())
    evidence = []
    for name in VIEWED:
        r = next(x for x in regions if x['image'] == name)
        assert sha(D / name) == r['SHA-256']
        evidence.append({**r, 'status': 'actually opened and independently read by iii_pages'})
    source = 'original-language/volume-III/sections/second_paper_052_055.tex'
    (D / 'independent_native_read.json').write_text(json.dumps({
        'worker': 'iii_pages', 'place': 'P0828', 'source': source,
        'source SHA-256 at reading': sha(active_path(source)),
        'actually opened images': evidence,
        'scope': 'Article11 from its heading on52 through its last paragraph on53. No whole-leaf credit, no Article12 reading claim.',
        'reading': 'The print defines mu as the number of the selected indeterminates occurring in M, counts substitutions by the falling product m(m-1)...(m-mu+1), describes symmetry in nu variables and nu-prime other variables, and prints division by the product of those factorials after retaining one term from identical repetitions. The read text does not add a clause excluding permutations that exchange the groups.'
    }, indent=2) + '\n')
    table = '\n'.join('| \\((' + ','.join(r['input images of (a,b,c,d)']) + ')\\) | \\(' + '+'.join(r['ordered substituted terms']) + '\\) | \\((' + ','.join(map(str, r['coefficient vector in (ab,ac,ad,bc,bd,cd)'])) + ')\\) | \\(' + r['polynomial'] + '\\) |' for r in rows)
    (D / 'independent_read_iii_pages.md').write_text(r'''# Independent reading and finite count — P0828 / C2-III-11

## Printed passage actually read

Worker iii_pages independently opened all eight Article11 crops named in [independent_native_read.json](independent_native_read.json), with the precise principal-scan rectangles and hashes. The reading extends from the Article11 heading on scan52 through its concluding paragraph on scan53. It does not give either leaf whole-page credit, and it makes no claim to have read Article12.

The printed setup takes a function \(M\) of indeterminates \(a,b,c,\ldots\), and calls the number of the selected indeterminates appearing in it \(\mu\). The first displayed count is the falling product \(m(m-1)\cdots(m-\mu+1)\). The next paragraph describes symmetry with respect to \(\nu\) indeterminates and then \(\nu'\) other indeterminates, followed by further groups. It states the factorial-product multiplicity and then, on scan53, prints the quotient of the falling product by those group factorials as the count after retaining only one of identical terms. The read passage adds no clause excluding a permutation that exchanges two groups. These words and the quotient are present in the supplied original at the marked lines.

## Explicit substitution map

The calculation below uses the finite input \(M=ab+cd\) in \(\mathbb Z[a,b,c,d]\), with \(m=\mu=4\) and the displayed groups \(\{a,b\}\), \(\{c,d\}\). The swaps within those groups give \(ba+cd\) and \(ab+dc\), respectively. Both have coefficient vector \((1,0,0,0,0,1)\) on the ordered monomial list \((ab,ac,ad,bc,bd,cd)\), exactly the vector of \(M\).

A four-letter word in the first table column means the images of \((a,b,c,d)\) in that order. The input support is the pair of exponent vectors \((1,1,0,0)\) and \((0,0,1,1)\). For a word \(s\), the variable-substitution map sends each exponent vector \(e\) to the vector whose coordinate at \(j\) is the sum of \(e_i\) over the indices whose letter \(s_i\) is the \(j\)-th variable. The two resulting monomial coefficient functions are added. This specifies the exact homomorphism used from the written substituted expression to its polynomial coefficient function; term order and factor order are not discarded without that map.

All bijections are enumerated as the length-four words over \(a,b,c,d\) containing each letter once. Their number is \(4\cdot3\cdot2\cdot1=24\). The calculation uses neither the root worker's certificate nor the previously reported count.

| Images of \((a,b,c,d)\) | Ordered substituted expression | Coefficients on \((ab,ac,ad,bc,bd,cd)\) | Output polynomial |
|---|---|---|---|
''' + table + r'''

The complete table yields exactly the three coefficient functions of \(ab+cd\), \(ac+bd\), and \(ad+bc\), eight occurrences each. Their coefficients at the monomials \(ab\), \(ac\), and \(ad\) distinguish the three functions directly. In particular, the substitution word \(cdab\) sends \(ab+cd\) to \(cd+ab\), with the same coefficient function as the input; it exchanges the two displayed groups.

For these exact printed parameters, the displayed fraction evaluates to
\[
\frac{4\cdot3\cdot2\cdot1}{(1\cdot2)(1\cdot2)}=6,
\]
while the explicit output set has cardinality \(3\). Thus the recorded discrepancy is confirmed by this finite input and the actual printed passage. The printed wording and quotient remain in the edition. No replacement general theorem or conditional repair is asserted here.

## Reproducibility and bounds

[independent_substitution_map.json](independent_substitution_map.json) gives every input substitution, both ordered terms, each output exponent vector and coefficient, and the complete fibres. [independent_substitution_map.tsv](independent_substitution_map.tsv) gives the compact table. The authoring program is `out/scripts/c3_iii_article11_independent.py`; it uses an exhaustive Cartesian enumeration and exact integer coefficient maps. Root owns the SOURCE_FINDINGS record; this worker has not edited it or any edition file.
''')
    event('C3-III-11-INDEPENDENT-NATIVE', 'iii_pages',
          'Actually opened the eight Article11 crops on native scans52-53 listed in G026/independent_native_read.json. '
          'The print gives the falling-product numerator and the product of within-group factorials in the denominator after excluding identical repetitions. '
          'The passage adds no exclusion of a permutation exchanging those groups. The marked original wording and quotient agree with the print. '
          'No whole-leaf or Article12 reading credit.', kind='independent re-proof')
    event('C3-III-11-INDEPENDENT-FINITE', 'iii_pages',
          'Exhaustively enumerated the24 bijective substitutions for M=ab+cd in Z[a,b,c,d] through an explicit exponent-vector homomorphism. '
          'The complete input-to-support map gives ab+cd, ac+bd and ad+bc, each8 times; their monomial coefficients distinguish the3 outputs. '
          'Within-pair swaps preserve M, and cdab also preserves M while exchanging the pairs. The printed quotient evaluates to24/4=6. '
          'G026/independent_substitution_map.json and .tsv contain all24 rows; independent_read_iii_pages.md gives the finite proof. '
          'No replacement general theorem and no edition change.', kind='computation or formal certificate')
    print('Independent Article11 native reading and full24-row finite certificate saved.')

if __name__ == '__main__':
    main()
