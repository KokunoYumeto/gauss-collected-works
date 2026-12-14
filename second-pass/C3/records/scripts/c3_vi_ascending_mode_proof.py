#!/usr/bin/env python3
"""Finite diagnostic of the actual AscendingNode call inside text on VI269."""
import collections,hashlib,json,re,subprocess
from pathlib import Path
import c3_vi_notation as N
from c3_records import OUT,ROOT,active_path,event
from c3_tex_env import environment
from c3_iv_prime_proof import COMPARE
from c3_i_notation import group_end
from tex_math_spans import scan

D=N.CASE
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel='original-language/volume-VI/edition-20261114/sections/juno_comets_268b_271.tex'
current=active_path(rel).read_bytes().decode()
line=current.splitlines()[65]
assert line==(ROOT/'repo'/rel).read_bytes().decode().splitlines()[65]
common=active_path(N.EDITIONS['original'][0]+'/common.tex')
before_hash=digest(common)
old=r'\newcommand{\AscendingNode}{\mathord{\text{\mdseries\AstroSymbols\symbol{"260A}}}}'
replacement=r'\renewcommand{\AscendingNode}{\ensuremath{\mathord{\text{\mdseries\AstroSymbols\symbol{"260A}}}}}'
assert old in common.read_bytes().decode()
context='\n'+r'\begin{center}\begin{tabular}{lr}'+'\n'+line+'\n'+r'\end{tabular}\end{center}'+'\n'
pre=r'\input{'+str(common)+'}\n'+r'\pagestyle{empty}'+'\n'
specimens={
 'vi_ascending_textmode_failure':pre+r'\begin{document}'+'\n'+context+r'\end{document}'+'\n',
 'vi_ascending_ensuremath_proof':pre+COMPARE+'\n'+r'\let\AscendingNodeBefore\AscendingNode'+'\n'+replacement+'\n'+r'\begin{document}'+'\n'+r'\CompareMath{ascending-node}{\AscendingNodeBefore}{\AscendingNode}'+'\n'+context+r'\end{document}'+'\n'}
builds={}
for name,text in specimens.items():
 tex=D/(name+'.tex');tex.write_text(text)
 env=environment();env['max_print_line']='10000'
 run=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error',tex.name],cwd=D,env=env,capture_output=True,text=True)
 (D/(name+'_console.txt')).write_text(run.stdout+run.stderr)
 builds[name]={'return code':run.returncode,'artifacts':{p.name:digest(p) for p in (tex,D/(name+'.log'),D/(name+'.pdf')) if p.exists()}}
assert builds['vi_ascending_textmode_failure']['return code']!=0
failure=(D/'vi_ascending_textmode_failure.log').read_text(errors='replace')
assert 'Missing $ inserted' in failure
assert builds['vi_ascending_ensuremath_proof']['return code']==0
log=(D/'vi_ascending_ensuremath_proof.log').read_text(errors='replace')
chunks=re.split(r'^C3NODES ([\w-]+) (OLD|NEW)\n',log,flags=re.M);nodes={}
for j in range(1,len(chunks),3):
 key,side,body=chunks[j:j+3];ls=body.splitlines()
 a=[k for k,l in enumerate(ls) if l=='....\\mathon'];b=[k for k,l in enumerate(ls) if l=='....\\mathoff']
 assert len(a)==len(b)==1,(key,side)
 nodes[side]=ls[a[0]+1:b[0]]
dims={side:value for _,side,value in re.findall(r'^C3BOX ([\w-]+) (OLD|NEW) (.*)$',log,re.M)}
assert nodes['OLD']==nodes['NEW'] and dims['OLD']==dims['NEW']
assert digest(common)==before_hash
names=['AscendingNode','DescendingNode','Opposition','MoonLeft','Mercury','Earth','Jupiter','Taurus','Virgo','Aquarius','Ceres','Pallas','Juno','CeresReversed','varbeta']
word=re.compile(r'\\('+'|'.join(names)+r')(?![A-Za-z@])')
sites=[]
for ed in N.EDITIONS:
 files,_,_=N.inventory(ed)
 for path,text in files.items():
  if path.endswith('/common.tex'):continue
  for box in re.finditer(r'\\(?:text|mbox|hbox|textrm|textnormal)\s*\{',text):
   end=group_end(text,box.end()-1)
   body=text[box.end():end-1]
   nested=scan(body)[0]
   for m in word.finditer(body):
    # Explicit math inside the text argument remains a math-mode call.
    if any(s.start()<=m.start()<s.end() for s in nested):continue
    at=box.end()+m.start()
    sites.append({'edition':ed,'file':path,'line':text.count('\n',0,at)+1,'macro':m[1],'exact enclosing text box':text[box.start():end],'file SHA-256':hashlib.sha256(text.encode()).hexdigest()})
receipt={'volume':'VI','worker':'vi_notation','observed failure file':rel,'line':66,'exact failing line':line,'line identical to supplied original':True,'notation token map touches failing line':False,'common path':str(common.relative_to(ROOT)),'common SHA-256 before source repair':before_hash,'current exact definition':old,'proposed exact local definition':replacement.replace(r'\renewcommand',r'\newcommand',1),'actual failed current text-mode specimen':builds['vi_ascending_textmode_failure'],'actual successful mode-safe specimen':builds['vi_ascending_ensuremath_proof'],'actual identical math inner nodes':nodes['OLD'],'actual identical dimensions':dims['OLD'],'concrete text-box call sites':sites,'text-box call counts by macro':dict(collections.Counter(s['macro'] for s in sites)),'scope':'One actual macro boundary repair. Exact text-box calls in the active VI input graphs were inspected mechanically; the entries supply concrete call sites. This diagnostic does not change an edition file or assert a new native reading.'}
(D/'ascending_node_mode_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
event('C3-VI-ASCENDING-NODE-MODE-PROOF','vi_notation','The supplied unchanged line66 fails with the current mathord-first AscendingNode macro inside text. The proposed ensuremath wrapper compiles that exact line, and its actual math-mode inner nodes and dimensions equal the current definition. Concrete current text-box call sites are in G030/ascending_node_mode_receipt.json. No edition mutation.','computation or formal certificate')
print('Mode proof complete',receipt['text-box call counts by macro'],dims['OLD'])
