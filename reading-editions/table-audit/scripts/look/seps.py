# seps.py V ... : columns of tables in which nearly all numbers have one decimal sign and a few the other
import sys,re,collections,os
sys.path.insert(0,os.environ.get('GAUSS_WORK', './') + 'tool'); import coltest as c
sys.stdout.reconfigure(encoding='utf-8'); N=collections.Counter()
for v in sys.argv[1:]:
    for f in c.src(v):
        t=open(f,encoding='utf-8').read()
        for p,b in c.tables(t):
            if len(b)>4000 and b.count('\\begin{tabular')+b.count('\\begin{array')>1: pass
            rows=c.split(b); K=collections.defaultdict(list)
            for r in rows:
                for k,(a,x) in enumerate(r):
                    y=re.sub(r'\{,\}',',',x); y=re.sub(r'\\[A-Za-z]+|[\\${}()\s]|\^\S','',y); m=re.search(r'(?<![\d.,])\d+([.,])\d+(?![\d.,])',y)
                    if m: K[(len(r),k)].append((m[1],a,m[0],r))
            for (w,k),L in K.items():
                C=collections.Counter(s for s,*_ in L)
                if len(C)<2 or min(C.values())>.25*sum(C.values()): continue
                s=min(C,key=C.get)
                for z,a,m,r in L:
                    if z==s: N[v]+=1; print(v,c.leafof(t,p+a),m,'in a column with',C.most_common(1)[0][0],C.most_common(1)[0][1],'|',' & '.join(re.sub(r'\s+',' ',c.clean(x[1]))[:16] for x in r)[:110],sep='\t')
print(dict(N))
