"""Finite substitution certificate for the printed Article11 count, m=mu=4."""
import collections
import hashlib
import itertools
import json
from pathlib import Path
from c3_records import OUT, event

letters='abcd'
perms=list(itertools.permutations(range(4)))
def compose(p,q):
    return tuple(p[q[j]] for j in range(4))
def monomial(*indices):
    return tuple(indices.count(j) for j in range(4))
M={monomial(0,1):1,monomial(2,3):1}
def image(poly,p):
    out=collections.Counter()
    for exponents,c in poly.items():
        new=[0]*4
        for j,e in enumerate(exponents):new[p[j]]+=e
        out[tuple(new)]+=c
    return dict(out)
def key(poly):
    return tuple(sorted(poly.items()))
def show(poly):
    terms=[]
    for e,c in sorted(poly.items(),reverse=True):
        term=''.join(letters[j] for j,n in enumerate(e) for _ in range(n))
        terms.append((str(c) if c!=1 else '')+term)
    return '+'.join(terms)

groups=collections.defaultdict(list)
for p in perms:groups[key(image(M,p))].append(p)
assert len(perms)==24 and len(groups)==3
assert sorted(len(v) for v in groups.values())==[8,8,8]
assert {show(dict(k)) for k in groups}=={'ab+cd','ac+bd','ad+bc'}
identity=tuple(range(4))
H=[identity,(1,0,2,3),(0,1,3,2),(1,0,3,2)]
assert all(image(M,h)==M for h in H)
stabilizer=[p for p in perms if image(M,p)==M]
assert len(stabilizer)==8
assert (2,3,0,1) in stabilizer and (2,3,0,1) not in H
for p,q in itertools.product(perms,repeat=2):
    assert image(image(M,q),p)==image(M,compose(p,q))
cosets={tuple(sorted(compose(p,h) for h in H)) for p in perms}
assert len(cosets)==6 and all(len(c)==4 for c in cosets)
coset_images=collections.Counter(key(image(M,c[0])) for c in cosets)
assert sorted(coset_images.values())==[2,2,2]

# The six Article12 factors for four named variables have distinct ab/ac/ad/bc/bd/cd constant monomials.
pairs=list(itertools.combinations(range(4),2))
factors=[r'u-('+letters[a]+'+'+letters[b]+r')x+'+letters[a]+letters[b] for a,b in pairs]
assert len({monomial(a,b) for a,b in pairs})==6
result={
 'parameters':{'m':4,'mu':4,'nu':2,'nu-prime':2},
 'ring':r'\(\mathbb Z[a,b,c,d]\)',
 'exact substitution map':r'\(\rho_\sigma(\sum_e c_e\prod_{j=1}^{4}a_j^{e_j})=\sum_e c_e\prod_{j=1}^{4}a_{\sigma(j)}^{e_j}\), with \((a_1,a_2,a_3,a_4)=(a,b,c,d)\).',
 'input polynomial':r'\(M=ab+cd\)',
 'permutations':len(perms),'printed quotient':24//(2*2),'distinct polynomial images':len(groups),
 'images':[{'polynomial':r'\('+show(dict(k))+r'\)','coefficient vectors':[[list(e),c] for e,c in k],
            'multiplicity':len(v),'permutations':[[letters[i] for i in p] for p in v]} for k,v in sorted(groups.items())],
 'within-block permutations':[[letters[i] for i in p] for p in H],
 'full stabilizer':[[letters[i] for i in p] for p in stabilizer],
 'six within-block cosets':[[[letters[i] for i in p] for p in c] for c in sorted(cosets)],
 'cosets per polynomial image':sorted(coset_images.values()),
 'composition checks':len(perms)**2,
 'Article12 finite four-variable factors':[r'\('+f+r'\)' for f in factors],
 'scope':'Only the explicit four-variable Article11 counterexample and the six displayed Article12 factor forms at four variables. No repaired general theorem is asserted.'}
case=OUT/'knowledge/CHEATSHEET/cases/G026'
(case/'finite_count.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
event('C3-III11-FINITE','root',r'Enumerated all \(24\) substitutions of \(M=ab+cd\) in \(\mathbb Z[a,b,c,d]\) with the explicit exponent-vector map. They produce exactly \(ab+cd,ac+bd,ad+bc\), each eight times. The four within-block substitutions give six cosets, paired two-to-one over these three polynomial images; all \(576\) composition checks agree. The printed denominator \(2!2!\) gives \(6\). The six named Article12 factors at four variables have six distinct constant monomials. Full finite output: G026/finite_count.json.','computation or formal certificate')
print('Article11:24 substitutions,3 coefficient-distinct images,8 each; printed quotient6.')
print('Within-block quotient:6 classes mapping two-to-one to the3 polynomial images.')
print('Article12 four-variable instance:6 distinct factors, exact constant monomials recorded.')
