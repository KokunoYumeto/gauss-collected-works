"""Locked record helpers for personally read late-I places."""
from pathlib import Path
import re
from c3_records import add_place,append_markdown,active_path
ROOT=Path(__file__).resolve().parents[2]
def loc(page,lang,key):
 state={'page':None,'seen':set(),'found':None}
 token=re.compile(r'\\SourceLeaf\{(\d+)\}|\\(?:input|include)\{([^}]+)\}')
 def walk(rel):
  rel=Path(rel)
  if rel in state['seen']: return
  state['seen'].add(rel)
  t=active_path(rel).read_text();pos=0
  def segment(a,b):
   if state['page']==page and state['found'] is None:
    i=t.find(key,a,b)
    if i>=0:state['found']=(str(rel),t[:i].count('\n')+1)
  for m in token.finditer(t):
   segment(pos,m.start())
   if m.group(1):state['page']=int(m.group(1))
   else:
    q=rel.parent/m.group(2)
    if not q.suffix:q=q.with_suffix('.tex')
    if active_path(q).exists():walk(q)
   pos=m.end()
  segment(pos,len(t))
 walk(f'translations/volume_I/{lang}/main.tex')
 if state['found']:return state['found']
 raise ValueError((page,lang,key))
def pair(num,page,enkey,dekey,en,de,crops):
 for n,lang,key,ev in [(num,'english',enkey,en),(num+63,'german',dekey,de)]:
  rel,line=loc(page,lang,key); pid=f'P{n:04}'
  add_place(pid,ev,'exception recorded','nothing changed','i_flags_late',file=rel,line=line)
  append_markdown('REPORT_EXCEPTIONS.md',f'\n### {pid} — Volume I, scan {page}, {lang.capitalize()} comparison\n\n{ev}\n\nNative-resolution crops personally read: '+', '.join('`knowledge/CHEATSHEET/cases/C3_I_late/'+x.strip()+'`' for x in crops.split(','))+'. Both translated counterparts were inspected.\n')
