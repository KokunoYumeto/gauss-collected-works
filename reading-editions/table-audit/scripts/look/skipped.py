# skipped.py : tables and rows with figures that the comparison with the scan (digits_img.rows) leaves out, by volume and leaf; numbers in arrays of formulas and in lists outside tables are counted apart
import re,os,sys,json,bisect,collections
sys.path.insert(0,os.environ.get('GAUSS_WORK', './') + 'tool'); import digits_img as A, coltest as ct
if __name__=='__main__':
    tot=collections.Counter(); res=[]
    for v in sys.argv[1:]:
        for f in ct.src(v):
            t=open(f,encoding='utf-8').read(); L=[(m.start(),next(x for x in m.groups() if x)) for m in re.finditer(r'\\SourceLeaf\{([^}]*)\}|\\Xleaf\{[^}]*\}\{[^}]*\}\{(\d+)\}',t)]; P=[a for a,_ in L]
            leaf=lambda p:(L[bisect.bisect_right(P,p)-1][1] if bisect.bisect_right(P,p) else '?')
            for p,body in ct.tables(t):
                nest=bool(re.search(r'\\begin\{(?:tabular|array|aligned|matrix)',body)) and body.count('\\begin{tabular')+body.count('\\begin{array')>1 and len(body)>4000
                for r in ct.split(body):
                    c=[ct.clean(re.sub(A.LEN,'',re.sub(r'\\(?:SourceLeaf|Xleaf)(?:\{[^}]*\})+','',x))) for a,x in r]; n=sum(len(re.findall(r'\d',re.sub(r'\\[A-Za-z]+',' ',x))) for x in c)
                    if n<2: continue
                    k='nested' if nest else 'long' if n>110 else 'done'; tot[(v,k)]+=n
                    if k!='done': res.append((v,leaf(p+r[0][0]),k,n))
    B=collections.defaultdict(collections.Counter)
    for v,l,k,n in res: B[(v,k)][l]+=n
    for (v,k),c in sorted(B.items()): print(v,k,'figures',sum(c.values()),'leaves',len(c),'|',' '.join('%s:%d'%x for x in sorted(c.items(),key=lambda x:(len(x[0]),x[0]))))
    print({v:{k:n for (w,k),n in tot.items() if w==v} for v in sys.argv[1:]})
