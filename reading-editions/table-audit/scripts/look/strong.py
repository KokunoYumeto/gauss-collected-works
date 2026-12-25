# strong.py NAME V ... : sheets of the cells that stand at their place in the scan and differ in one or two figures there (the likely errors), without those already looked at
import sys,json,re,os,collections
sys.stdout.reconfigure(encoding='utf-8'); W=os.environ.get('GAUSS_WORK', './'); sys.path.insert(0,W+'look'); sys.path.insert(0,W+'tool'); import unver
def strong(v):
    S=[]
    for c in unver.left(v):
        if c['state'] not in ('other','part') or not c.get('box') or re.search(r'frac|alpha|beta|sin|cos|log|surd|gamma|[A-Za-z]{4,}',c['text']): continue
        f=c['f']; k=[x for x in f if x is not None]; bad=[x for x in k if x[0]!=x[1] and x[2]<.3]; good=[x for x in k if x[0]==x[1] or x[2]>=.3]
        if not bad or len(k)<max(2,.6*len(f)): continue
        if len(bad)<=2 and len(good)>=max(2 if len(f)>2 else 1,1.5*len(bad)): c['show']=c['box']; c['read']=''.join('.' if x is None else str(x[1]) for x in f); c['nb']=len(bad); S.append(c)
    return S
if __name__=='__main__':
    name=sys.argv[1]; A=[]
    for v in sys.argv[2:]:
        S=strong(v); print(v,len(S),collections.Counter(c['leaf'] for c in S).most_common(6))
        for c in S: c['v']=v
        json.dump(S,open(W+'look/strong_%s.json'%v,'w',encoding='utf-8'),ensure_ascii=False)
