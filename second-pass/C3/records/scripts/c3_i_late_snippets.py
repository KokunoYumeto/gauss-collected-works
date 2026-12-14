"""Print exact differing formula contexts for human comparison, never settle them."""
import sys,re
sys.path.insert(0,'out/scripts')
import c3_i_late_context as c
allp={l:c.pages(l) for l in ['original','english','german']}
for arg in sys.argv[1:]:
 p=int(arg); print('\nPAGE',p)
 a=c.cp.formulas(allp['original'][p])
 diffs={l:(a-c.cp.formulas(allp[l][p]), c.cp.formulas(allp[l][p])-a) for l in ['english','german']}
 for l,(gone,new) in diffs.items(): print(l,'missing',gone,'extra',new)
 for l in allp:
  print('\n'+l)
  t=allp[l][p]
  diff=(diffs['english'][0]+diffs['german'][0]) if l=='original' else diffs[l][1]
  intervals=[]
  for m in c.cp.MATH.finditer(t):
   sig=c.cp.drop_words(c.cp.unwrap(re.sub(r'\s+','',m.group())))
   if sig not in diff: continue
   s=max(0,m.start()-160);e=min(len(t),m.end()+190)
   if intervals and s<=intervals[-1][1]: intervals[-1]=(intervals[-1][0],max(e,intervals[-1][1]))
   else: intervals.append((s,e))
  for s,e in intervals: print('...'+t[s:e]+'...')
