# gap_rows.py DIR V : rows of the tables that digits_img.rows leaves out (long tables with small tables inside): the outer rows with the inner tables blanked, and the rows of the inner tables -> DIR/V_rows.json, DIR/V_raw.npz (figures of those pages)
import re,os,sys,json,bisect,numpy as np
W=os.environ.get('GAUSS_WORK', './'); sys.path.insert(0,W+'tool'); import digits_img as A, coltest as ct, digits_img2 as B
from concurrent.futures import ProcessPoolExecutor
def blank(b):
    "inner tables replaced by blanks of the same length; their places"
    I=[]; o=b
    for m in re.finditer(r'\\begin\{(tabular|array)\}',b):
        if I and m.start()<I[-1][1]: continue
        d=1; j=m.end(); 
        while d:
            x=b.find('\\end{'+m[1]+'}',j); y=b.find('\\begin{'+m[1]+'}',j)
            if x<0: break
            if 0<=y<x: d+=1; j=y+8
            else: d-=1; j=x+len('\\end{'+m[1]+'}')
        I.append((m.start(),j,m.end(),x)); o=o[:m.start()]+' '*(j-m.start())+o[j:]
    return o,I
def rows(v):
    out=[]; tn=0
    for f in ct.src(v):
        t=open(f,encoding='utf-8').read(); L=[(m.start(),int(re.sub(r'\D','',next(x for x in m.groups() if x)) or 0)) for m in re.finditer(r'\\SourceLeaf\{([^}]*)\}|\\Xleaf\{[^}]*\}\{[^}]*\}\{(\d+)\}',t)]; P=[a for a,_ in L]
        def put(p,body):
            for r in ct.split(body):
                c=[(a,ct.clean(re.sub(A.LEN,'',re.sub(r'\\(?:SourceLeaf|Xleaf)(?:\{[^}]*\})+','',x)))) for a,x in r]; s=''; own=[]
                for k,(a,x) in enumerate(c):
                    for ch in re.findall(r'\d',re.sub(r'\\[A-Za-z]+',' ',x)): s+=ch; own.append(k)
                if len(s)>=2:
                    k=bisect.bisect_right(P,p+r[-1][0])-1; k0=bisect.bisect_right(P,p+r[0][0])-1; out.append({'leaf':L[k][1],'leaf0':L[max(k0,0)][1],'table':tn,'file':os.path.basename(f),'at':p+r[0][0],'digits':s,'own':own,'cells':[x for _,x in c]})
        def deep(p,body):
            nonlocal tn
            o,I=blank(body); tn+=1; put(p,o)
            for a,b,x,y in I: deep(p+x,re.sub(r'^\s*(?:\[[^\]]*\])?\{(?:[^{}]|\{[^{}]*\})*\}',lambda m:' '*len(m.group(0)),body[x:y]))
        for p,body in ct.tables(t):
            if '\\GaussVIIcolumn' in body:            # VII, leaf 583: the columns stand one after the other; rows made from them
                tn+=1; C=[]
                for m in re.finditer(r'\\GaussVIIcolumn\{',body):
                    j=m.end(); d=1
                    while d: d+=(body[j]=='{')-(body[j]=='}'); j+=1
                    C.append([re.sub(r'\{,\}',',',re.sub(r'\\(?!quad)[A-Za-z]+|\[3pt\]|\^0',' ',r)) for r in re.split(r'\\\\(?:\[[^\]]*\])?',body[m.end():j-1]) if re.search(r'\d',r)])
                k=bisect.bisect_right(P,p+body.index('\\GaussVIIcolumn'))-1
                for part in (C[:9],C[9:]):
                    for row in zip(*part):
                        c=[re.sub(r'\\quad|[^\d, ]',' ',x).strip() for x in row]; s=''; own=[]
                        for q,x in enumerate(c):
                            for ch in re.findall(r'\d',x): s+=ch; own.append(q)
                        out.append({'leaf':L[k][1],'leaf0':L[k][1],'table':tn,'file':os.path.basename(f),'at':p,'digits':s,'own':own,'cells':c})
                continue
            if re.search(r'\\begin\{(?:tabular|array|aligned|matrix)',body) and body.count('\\begin{tabular')+body.count('\\begin{array')>1 and len(body)>4000: deep(p,body)
    return out
if __name__=='__main__':
    DIR,v=sys.argv[1:3]; os.makedirs(W+DIR,exist_ok=True); R=rows(v); json.dump(R,open(W+DIR+'/%s_rows.json'%v,'w',encoding='utf-8'),ensure_ascii=False); L=sorted({r['leaf'] for r in R}|{r['leaf0'] for r in R}); print(v,'rows',len(R),'figures',sum(len(r['digits']) for r in R),'leaves',L)
    with ProcessPoolExecutor(6) as ex: Q=[q for q in ex.map(B.page,[(v,n) for n in L]) if q]
    o=np.cumsum([0]+[len(q[1]) for q in Q])[:-1]
    np.savez(W+DIR+'/%s_raw.npz'%v,im=np.concatenate([q[1] for q in Q]),box=np.concatenate([q[2] for q in Q]),parent=np.concatenate([np.where(q[3]<0,-1,q[3]+a) for q,a in zip(Q,o)]),cut=np.concatenate([q[4] for q in Q]),page=np.concatenate([np.full(len(q[1]),q[0],np.int32) for q in Q]),angle=np.array([[q[0],q[5]] for q in Q]))
