"""Locate page-local formula comparisons in the active Volume I overlay.

This tool locates candidates only; all decisions require native scan readings.
It splits mid-line SourceLeaf markers before assigning spans to scan pages.
Run from the work root, e.g. python out/scripts/c3_i_page_formula_compare.py 87 88.
"""
import sys,re,pathlib,collections
sys.path.insert(0,'tools');import check_parts
R=pathlib.Path('.')
def active(p):
 return R/'out'/p if (R/'out'/p).exists() else R/p

def pages(main):
 top=main.parent;seen=set();flat=[]
 def expand(p):
  if p in seen:return
  seen.add(p)
  for n,line in enumerate(active(p).read_text().splitlines(),1):
   m=re.match(r'\s*\\input\{([^}]+)\}',line)
   if m:
    name=pathlib.Path(m.group(1));name=name if name.suffix else name.with_suffix('.tex')
    p2=next((x for x in [p.parent/name,top/name] if active(x).exists()),None)
    if p2:expand(p2);continue
   flat.append((str(p),n,line))
 expand(main)
 d=collections.defaultdict(list);pg=None
 for p,n,line in flat:
  start=0
  for m in re.finditer(r'\\SourceLeaf\{(\d+)\}',line):
   if pg and m.start()>start:d[pg].append((p,n,line[start:m.start()]))
   pg=int(m.group(1));start=m.end()
  if pg:d[pg].append((p,n,line[start:]))
 return d
mains={'original':pathlib.Path('repo/original-language/volume-I/source.tex'),'English':pathlib.Path('repo/translations/volume_I/english/main.tex'),'German':pathlib.Path('repo/translations/volume_I/german/main.tex')}
D={k:pages(v) for k,v in mains.items()}
def show(pg,full=False):
 texts={k:'\n'.join(x[2] for x in v[pg]) for k,v in D.items()}
 source=texts['original'];fs=check_parts.formulas(source)
 for ed,txt in texts.items():
  print('\nPAGE',pg,ed)
  keys=set()
  if ed=='original':
   for e,t in texts.items():
    if e!='original':keys.update((fs-check_parts.formulas(t)).keys())
  else:keys.update((check_parts.formulas(txt)-fs).keys())
  sel=set()
  for m in check_parts.MATH.finditer(txt):
   key=check_parts.drop_words(check_parts.unwrap(re.sub(r'\s+','',m.group())))
   if key in keys:
    a=txt.count('\n',0,m.start());b=txt.count('\n',0,m.end());sel.update(range(max(0,a-1),min(len(D[ed][pg]),b+2)))
  if full:sel=set(range(len(D[ed][pg])))
  for i in sorted(sel):
   p,n,l=D[ed][pg][i];print(p,n,l)
  if not sel:print('NO CURRENT UNMATCHED FORMULAS')
if __name__=='__main__':
 for n in sys.argv[1:]:show(int(n),False)
