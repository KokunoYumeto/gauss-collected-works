"""XeLaTeX box comparison for the two bounded N241 radicand forms."""
from pathlib import Path
import sys,subprocess,re
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import active_path
from c3_tex_env import environment
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'out/knowledge/CHEATSHEET/cases/G018';D.mkdir(parents=True,exist_ok=True)
common=active_path('translations/volume_I/english/common.tex').read_text()
cases=[
('parenthesized-alone',r'\surd(bb-ac)',r'\BareRoot{(bb-ac)}'),
('parenthesized-heading',r'\surd(bb-ac)(\mathit{mod.}\,M)',r'\BareRoot{(bb-ac)}(\mathit{mod.}\,M)'),
('parenthesized-inline-modulus',r'\surd(bb-ac)\ (\mathrm{mod.}\,M)',r'\BareRoot{(bb-ac)}\ (\mathrm{mod.}\,M)'),
('parenthesized-display-modulus',r'\displaystyle\surd(bb-ac)\ (\mathrm{mod.}\,M)',r'\displaystyle\BareRoot{(bb-ac)}\ (\mathrm{mod.}\,M)'),
('fraction-bound',r'>\surd{\frac43 D}',r'>\BareRoot{\frac43 D}'),
('fraction-before-comma',r'\surd{\frac43 D},C',r'\BareRoot{\frac43 D},C')]
head=r'''
\pagestyle{empty}
\newbox\OldMath
\newbox\NewMath
\showboxbreadth=1000
\showboxdepth=1000
\tracingoutput=1
\newcommand{\CompareMath}[3]{%
\setbox\OldMath=\hbox{$#2$}%
\setbox\NewMath=\hbox{$#3$}%
\typeout{C3BOX #1 OLD wd=\the\wd\OldMath; ht=\the\ht\OldMath; dp=\the\dp\OldMath}%
\typeout{C3BOX #1 NEW wd=\the\wd\NewMath; ht=\the\ht\NewMath; dp=\the\dp\NewMath}%
\dimen0=\wd\NewMath\advance\dimen0 by -\wd\OldMath
\dimen2=\ht\NewMath\advance\dimen2 by -\ht\OldMath
\dimen4=\dp\NewMath\advance\dimen4 by -\dp\OldMath
\typeout{C3DIFF #1 wd=\the\dimen0; ht=\the\dimen2; dp=\the\dimen4}%
\typeout{C3NODES #1 OLD}%
\shipout\vbox{\hbox{\box\OldMath}}%
\typeout{C3NODES #1 NEW}%
\shipout\vbox{\hbox{\box\NewMath}}%
}
\begin{document}
'''
body='\n'.join(r'\CompareMath{'+name+'}{'+old+'}{'+new+'}' for name,old,new in cases)
(D/'bare_root_box_proof.tex').write_text(common+head+body+'\n'+r'\end{document}'+'\n')
p=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','bare_root_box_proof.tex'],cwd=D,env=environment(),text=True,capture_output=True)
(D/'bare_root_box_console.txt').write_text(p.stdout+p.stderr)
log=(D/'bare_root_box_proof.log').read_text(errors='replace')
for line in log.splitlines():
 if line.startswith(('C3BOX','C3DIFF','C3NODES')):print(line)
print('xelatex exit',p.returncode)
if p.returncode:print((p.stdout+p.stderr)[-3000:]);sys.exit(p.returncode)
assert len(re.findall(r'^C3DIFF ',log,re.M))==len(cases)
assert all(line.endswith('wd=0.0pt; ht=0.0pt; dp=0.0pt') for line in log.splitlines() if line.startswith('C3DIFF '))
for name,old,new in cases:
 def math_nodes(which):
  a=log.index('C3NODES '+name+' '+which)
  b=log.find('C3NODES ',a+1);b=len(log) if b<0 else b
  segment=log[a:b];u=segment.index('....\\mathon\n')+len('....\\mathon\n');v=segment.index('....\\mathoff',u)
  return segment[u:v].splitlines()
 old_nodes=math_nodes('OLD');new_nodes=math_nodes('NEW')
 if name.startswith('fraction-'):
  assert old_nodes==new_nodes,(name,'fraction node list differs')
  result='Every node, nesting depth, box dimension, glyph, rule, kern and glue entry is identical.'
 else:
  a=old_nodes.index(r'....\OT1/cmr/m/n/10.95 (')
  b=old_nodes.index(r'....\OT1/cmr/m/n/10.95 )',a)+1
  # The only added box encloses these same parenthesized nodes, with no shift or kern.
  group=r'....\hbox(8.2125+2.73749)x41.82544'
  mapped=old_nodes[:a]+[group]+['.'+line for line in old_nodes[a:b]]+old_nodes[b:]
  assert mapped==new_nodes,(name,'parenthesis-wrapper mapping differs')
  result='Exactly one unshifted hbox encloses the same parenthesized nodes; every child node and all surrounding nodes are identical.'
 print('C3NODEMAP',name,result)
with (D/'bare_root_box_console.txt').open('a') as f:
 f.write('\nExplicit node-list correspondence checked for all six contexts by c3_bare_root_box_proof.py.\n')
