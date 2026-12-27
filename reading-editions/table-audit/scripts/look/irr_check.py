# irr_check.py : second, independent calculation of the exponent of irregularity: composition by forms with coprime first coefficients (Dirichlet), for all determinants in the new rows
import os
import re,math
from math import gcd,isqrt
def red(a,b,c):
    while True:
        k=(a-b)//(2*a); b2=b+2*k*a; c=a*k*k+b*k+c; b=b2
        if a>c or (a==c and b<0): a,b,c=c,-b,a
        else: return a,b,c
def forms(D):
    F=[]
    for b in range(0,isqrt(D//3)+1):
        m=D+b*b
        for a in range(max(1,2*b),isqrt(m)+1):
            if m%a==0 and gcd(gcd(a,2*b),m//a)==1:
                F.append((a,2*b,m//a)); 
                if b and 2*b!=a and a!=m//a: F.append((a,-2*b,m//a))
    return F
def coprime(f,n):
    "an equivalent form with first coefficient prime to n"
    a,b,c=f
    for y in range(0,60):
        for x in range(0,60):
            if gcd(x,y)==1:
                v=a*x*x+b*x*y+c*y*y
                if v>0 and gcd(v,n)==1:
                    # complete (x,y) to a unimodular matrix (x,u;y,w)
                    u,w=next((u,w) for u in range(-abs(x)-1,abs(x)+2) for w in range(-abs(y)-1,abs(y)+2) if x*w-u*y==1); B=2*a*x*u+b*(x*w+u*y)+2*c*y*w; return v,B,(B*B-(b*b-4*a*c))//(4*v)
def dirichlet(f,g,d):
    g=coprime(g,2*f[0]*abs(d)) if gcd(f[0],g[0])>1 else g
    if gcd(f[0],g[0])>1: raise ValueError
    a1,b1,_=f; a2,b2,_=g; k=((b2-b1)//2*pow(a1,-1,a2))%a2 if a2>1 else 0; B=b1+2*a1*k; assert (B-b2)%(2*a2)==0 and (B*B-d)%(4*a1*a2)==0; return red(a1*a2,B,(B*B-d)//(4*a1*a2))
def irr(D):
    d=-4*D; F=forms(D); one=(1,0,D); S={dirichlet(f,f,d) if gcd(f[0],2)==0 or True else 0 for f in F}; ex=1
    for f in S:
        o=1; g=f
        while g!=one: g=dirichlet(g,f,d); o+=1
        ex=ex*o//gcd(ex,o)
    return len(S)//ex
if __name__=='__main__':
    L=[l.split(' | ') for l in open(os.environ.get('GAUSS_WORK', './') + 'look/errata_ii.txt',encoding='utf-8') if l.startswith('gauss-ii-irregular')]; bad=0
    for c in L:
        D=int(c[0].rsplit('-',1)[1])
        pass
        e=irr(D); m=re.search(r'irregularity is (\d+)',c[3]); r=int(m[1]) if m else 1
        if e!=r: bad+=1; print('differs',D,e,r)
    print('rows',len(L),'different',bad)
