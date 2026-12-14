#!/usr/bin/env python3
"""Root's bounded VI live-binding and concrete node morphism checks."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
from c3_records import ROOT, OUT, active_path, event
from c3_tex_env import environment
from c3_vi_notation import EDITIONS, inventory
from c3_iv_prime_proof import BINDINGS, COMPARE, transform

D = OUT/'knowledge/CHEATSHEET/cases/G030'
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
prior_path = OUT/'knowledge/CHEATSHEET/cases/G028/prime_morphism_receipt.json'
prior = json.loads(prior_path.read_text())
expected = prior['live current preambles']['original']['bindings']
cases = [('h-square',r"h'^2"),('r-cube',r"r'^3"),('R-cube',r"R'^3"),
         ('beta-square',r"\beta'^2"),('theta-cube',r"\theta'^3"),
         ('phantom476-ring',r"\phantom{13^\circ\ }")]
override_pattern = re.compile(r'\\(?:def|gdef|edef|xdef|let)\s*\\(?:prime|prim@s|pr@@@t|active@math@prime|phantom|ph@nt|mathph@nt|finph@nt)(?![A-Za-z@])|\\(?:re)?newcommand\s*\{\\(?:prime|phantom)\}|\\(?:mathcode|catcode|Umathcode)')
records = {}
for edition,(base,_,_) in EDITIONS.items():
    files,items,_ = inventory(edition)
    hits = [{'file':p,'line':t.count('\n',0,m.start())+1,'text':m.group()}
            for p,t in files.items() for m in override_pattern.finditer(t)]
    assert not hits,hits
    combined = [{k:x[k] for k in ('file','page','line','old')}
                for x in items if x['combined superscript']]
    assert len(combined)==12,(edition,len(combined))
    common = active_path(base+'/common.tex')
    name = 'root_vi_bindings_'+edition
    tex = D/(name+'.tex')
    body = '\n'.join(r'\CompareMath{'+key+'}{'+old+'}{'+transform(old)+'}'
                     for key,old in cases) if edition=='original' else r'\null'
    tex.write_text(r'\input{'+str(common)+'}\n'+r'\pagestyle{empty}'+'\n'
                   +(COMPARE if edition=='original' else '')
                   +r'\begin{document}'+'\n'+BINDINGS+'\n'+body+'\n'
                   +r'\end{document}'+'\n')
    env=environment();env['max_print_line']='10000'
    run=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error',tex.name],
                       cwd=D,env=env,capture_output=True,text=True)
    (D/(name+'_console.txt')).write_text(run.stdout+run.stderr)
    assert run.returncode==0,(edition,run.stdout[-3000:])
    log=(D/(name+'.log')).read_text(errors='replace')
    bindings=re.findall(r'^C3BIND (.*)$',log,re.M)
    assert len(bindings)==16 and bindings==expected,(edition,bindings,expected)
    contexts={key:[{'file':p,'count':t.count(old)} for p,t in files.items() if old in t]
              for key,old in cases}
    assert all(contexts.values()),(edition,contexts)
    records[edition]={'common path':str(common.relative_to(ROOT)),
        'common SHA-256':digest(common),'bindings':bindings,
        'exact context occurrences':contexts,'combined occurrences':combined,
        'active source override hits':hits,
        'artifacts':{p.name:digest(p) for p in (tex,D/(name+'.log'),D/(name+'.pdf'))}}
log=(D/'root_vi_bindings_original.log').read_text(errors='replace')
chunks=re.split(r'^C3NODES ([\w-]+) (OLD|NEW)\n',log,flags=re.M)
nodes={}
for j in range(1,len(chunks),3):
    key,side,body=chunks[j:j+3];lines=body.splitlines()
    a=[k for k,l in enumerate(lines) if l.endswith('\\mathon')]
    b=[k for k,l in enumerate(lines) if l.endswith('\\mathoff')]
    assert len(a)==len(b)==1,(key,side)
    nodes[key,side]=lines[a[0]+1:b[0]]
dims={(key,side):value for key,side,value in re.findall(r'^C3BOX ([\w-]+) (OLD|NEW) (.*)$',log,re.M)}
pairs=[]
for key,old in cases:
    assert nodes[key,'OLD']==nodes[key,'NEW']
    assert dims[key,'OLD']==dims[key,'NEW']
    if key.startswith('phantom'):
        assert len(nodes[key,'OLD'])==1 and '\\hbox(' in nodes[key,'OLD'][0]
    pairs.append({'id':key,'old':old,'new':transform(old),
        'identical actual inner node lines':nodes[key,'OLD'],
        'identical dimensions':dims[key,'OLD']})
kernel=Path(prior['kernel']['path'])
assert digest(kernel)==prior['kernel']['SHA-256']
receipt={'worker':'root','volume':'VI','live current preambles':records,'pairs':pairs,
    'prior G028 receipt SHA-256':digest(prior_path),'kernel SHA-256':digest(kernel),
    'atom map':'The active apostrophe opens one superscript group. prim@s adds one prime atom per apostrophe; pr@@@t appends the immediately following explicit superscript argument to that same group. The five concrete VI combined forms here have identical math node lines and dimensions before and after the established mapper.',
    'phantom map':'The actual VI 476 wrapper produces one empty hbox with the same width, height and depth for the two spellings. Neither hidden ring receives native-ink reading credit.',
    'prior concrete forms reused':'G025 records one through six primes, empty-base primes, an explicit prime, zero and ring braces, prime followed by 2, 3, 4 and ti, scriptstyle and subscript cases. The sixteen actual VI bindings equal the checked G028 bindings, whose kernel hash is unchanged.',
    'scope':'Three live VI preambles and six concrete node pairs. No native-image, whole-page, or edition-build credit.'}
(D/'root_vi_binding_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
event('C3-VI-NODE-MORPHISM-ROOT','root','Three live VI preambles have the same sixteen prime/phantom meanings, apostrophe codes and math-font bindings as the checked G028 kernel. Five actual VI prime-plus-power forms and the exact native476 hidden-ring wrapper each produce identical old/new node lines and dimensions. Twelve combined source occurrences per edition and exact file contexts are in G030/root_vi_binding_receipt.json. No native reading credit.','independent re-proof')
print('VI: three current preambles agree with G028; six exact node pairs agree; twelve combined occurrences per edition.')
