# unver.py V ... : cells that neither way confirmed
import json,sys,collections,re
sys.stdout.reconfigure(encoding='utf-8'); W='<GAUSS_WORK>/'
def left(v): return [c for c in json.load(open(W+'geo_%s.json'%v,encoding='utf-8')) if c['old']!='same' and not (c['state'] in ('same','more') and None not in c['f'] and all(x[0]==x[1] or x[2]>.3 for x in c['f'])) and c.get('first')!='same' and re.search(r'\d',c['text'])]
if __name__=='__main__':
    for v in sys.argv[1:]:
        L=left(v); print(v,len(L),dict(collections.Counter(c['state'] for c in L)),'long',sum(len(re.sub(r'\D','',c['text']))>=4 for c in L),'| leaves',collections.Counter(c['leaf'] for c in L).most_common(12))
