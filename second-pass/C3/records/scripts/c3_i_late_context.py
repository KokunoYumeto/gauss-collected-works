"""Locate Volume I C3 flagged formulas; this script does not decide readings."""
from pathlib import Path
import re,sys,importlib.util
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('cp',ROOT/'tools/check_parts.py'); cp=importlib.util.module_from_spec(spec);spec.loader.exec_module(cp)

def active(p):
 p=Path(p); o=ROOT/'out/repo'/p
 return o if o.exists() else ROOT/'repo'/p

def expand(p,seen=None):
 p=Path(p);seen=set() if seen is None else seen
 if p in seen:return ''
 seen.add(p);t=active(p).read_text()
 def f(m):
  q=p.parent/m.group(1)
  if not q.suffix:q=q.with_suffix('.tex')
  return expand(q,seen) if active(q).exists() else m.group(0)
 return re.sub(r'\\input\{([^}]+)\}',f,t)

def pages(lang):
 p='original-language/volume-I/source.tex' if lang=='original' else f'translations/volume_I/{lang}/main.tex'
 t=expand(p); mm=list(cp.LEAFNUM.finditer(t));res={}
 for i,m in enumerate(mm):res.setdefault(int(m.group(1)),[]).append(t[m.start():mm[i+1].start() if i+1<len(mm) else len(t)])
 return {p:'\n'.join(ts) for p,ts in res.items()}

if __name__=='__main__':
 allp={lang:pages(lang) for lang in ['original','english','german']}
 for v in sys.argv[1:]:
  p=int(v); print('\nPAGE',p)
  a=cp.formulas(allp['original'][p])
  for lang in ['english','german']:
   t=cp.formulas(allp[lang][p]);print(lang,'missing',a-t,'extra',t-a)
  for lang in ['original','english','german']:
   print('\n',lang)
   print(allp[lang][p])
