import os
# enter.py ITEMS.txt OUT.json : lines "V LEAF OLD => NEW [| why]" -> rows for tool/numfix.py; the cell is found by its figures on the leaf (one to either side)
import sys,re,json
W=os.environ.get('GAUSS_WORK', './'); dig=lambda s: re.sub(r'\D','',s); G={}; R=[]; bad=0
for l in open(W+sys.argv[1],encoding='utf-8'):
    l=l.strip()
    if not l or l[0]=='#': continue
    l,_,why=l.partition(' | '); m=re.fullmatch(r'(\S+) (\d+) (.*?) => (.*)',l); v,n,o,nw=m[1],int(m[2]),m[3],m[4]
    if v not in G: G[v]=json.load(open(W+'digits2/%s_rows.json'%v,encoding='utf-8'))
    H={}
    for i,r in enumerate(G[v]):
        if abs(r['leaf']-n)>2 and abs(r['leaf0']-n)>2: continue
        for k,c in enumerate(r['cells']):
            if dig(c)==dig(o): H.setdefault((r['file'],r['at'],k),(abs(r['leaf']-n),i,c))
    if len(H)>1: q=min(x[0] for x in H.values()); H={a:x for a,x in H.items() if x[0]==q}
    if len(H)!=1: print('NOT ONE PLACE',l,len(H),list(H.values())[:4]); bad+=1; continue
    (f,at,k),(_,i,c)=next(iter(H.items())); a,b=dig(o),dig(nw); assert len(a)==len(b) and a!=b,l
    R.append({'v':v,'file':f,'at':at,'cell':k,'old':a,'new':b,'leaf':n,'why':why or 'figure read wrongly; the print has '+nw})
json.dump(R,open(W+sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=0); print(len(R),'rows, not placed',bad)
