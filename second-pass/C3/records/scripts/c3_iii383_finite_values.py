#!/usr/bin/env python3
"""Exact rational certificates for the two literal Article 10 expressions on III383."""
from fractions import Fraction as Q
from math import isqrt
from decimal import Decimal, localcontext
import json

from c3_records import OUT, event

D=OUT/'knowledge/CHEATSHEET/cases/G027';D.mkdir(exist_ok=True)
S=10**80
root_bounds=[]
def sqrt_bounds(q):
    k=isqrt(q.numerator*S*S//q.denominator)
    lo,hi=Q(k,S),Q(k+1,S)
    assert lo*lo<=q<hi*hi
    root_bounds.append({'radicand':str(q),'lower':str(lo),'upper':str(hi),
                        'lower square at most radicand':True,'upper square greater than radicand':True})
    return lo,hi

def enc(v):
    with localcontext() as c:
        c.prec=45
        return {'exact':[str(x) for x in v],
                'decimal display':[str(Decimal(x.numerator)/Decimal(x.denominator)) for x in v]}

x=sqrt_bounds(Q(2));y=(Q(1),Q(1));steps=[{'iteration':0,'x':enc(x),'y':enc(y)}]
third=None
for i in range(1,5):
    xn=((x[0]+y[0])/2,(x[1]+y[1])/2)
    yn=(sqrt_bounds(x[0]*y[0])[0],sqrt_bounds(x[1]*y[1])[1])
    x,y=xn,yn
    steps.append({'iteration':i,'x':enc(x),'y':enc(y)})
    if i==3: third=(x,y)
assert third
u,v=third
printed_middle=(4*(u[0]-v[1]),4*(u[1]-v[0]))
actual_left=(16*(x[0]*x[0]-y[1]*y[1]),16*(x[1]*x[1]-y[0]*y[0]))
assert 0<actual_left[0]<=actual_left[1]<printed_middle[0]<=printed_middle[1]
a=Q('7.9868500');b=Q('4.395207');value=a*a-b*b;gap=Q(59)-value
assert value==Q(44471928349651,10**12)
assert gap>0
# Literal decimal rounding cannot bridge this discrepancy: even independent
# changes of at most the last printed unit leave the expression below45.
delta_a=Q(1,10**7);delta_b=Q(1,10**6)
rounded=( (a-delta_a)**2-(b+delta_b)**2,
          (a+delta_a)**2-(b-delta_b)**2 )
assert rounded[1]<45
r={'worker':'root','source':'III383, Article10, first table fourth middle member and second table first right member',
   'initial exact values':r'\(x=\sqrt2,\ y=1\)',
   'finite recurrence':r'Four applications of \((u,v)\mapsto((u+v)/2,\sqrt{uv})\), using the positive real square root. Each rational square-root bracket is checked by exact squaring.',
   'recurrence intervals':steps,'square-root certificates':root_bounds,
   'literal first-table middle':enc(printed_middle),'first-table left':enc(actual_left),
   'strictly separated':True,
   'evaluation map':r'\(\epsilon:\mathbb Q[X,Y]\longrightarrow\mathbb Q,\ \sum c_{ij}X^iY^j\mapsto\sum c_{ij}(798685/100000)^i(4395207/1000000)^j\). Addition follows coefficientwise addition; multiplication follows the finite convolution identity \(\epsilon(X^{i+k}Y^{j+l})=\epsilon(X^iY^j)\epsilon(X^kY^l)\). Constants and the unit are preserved.',
   'second-table value':str(value),'second-table decimal':'44.471928349651',
   'difference from59':str(gap),'last-printed-unit range':enc(rounded),
   'scope':'Only the two encountered literal expressions are certified. The print and all three editions are retained. The final zero/comma and grouped table decimals receive no exact-zero assertion.'}
(D/'root_finite_values.json').write_text(json.dumps(r,indent=2)+'\n')
event('C3-III383-FINITE','root',r'The explicit evaluation map of G027 gives \(xx-y^{\prime}y^{\prime}=44.471928349651\) at the displayed finite decimals, with its exact rational difference from \(59\). Four positive AGM steps from \((\sqrt2,1)\) have exact rational enclosing intervals; the fourth-row left expression and literal unsquared middle expression have strictly disjoint positive intervals. All square-root bounds were checked by integer/rational squaring.','computation or formal certificate')
print(json.dumps({'literal middle':r['literal first-table middle']['decimal display'],'actual left':r['first-table left']['decimal display'],'literal second value':r['second-table decimal']},indent=2))
