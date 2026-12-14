#!/usr/bin/env python3
"""Finite Volume III TeX-node proof of actual simple and combined prime forms."""
import collections
import hashlib
import json
import pathlib
import re
import subprocess

from c3_records import ROOT, OUT, active_path
from c3_tex_env import environment
from c3_iii_notation import inventory, lexical_candidates, disjoint_replacements

D = OUT / 'knowledge/CHEATSHEET/cases/G025'
D.mkdir(parents=True, exist_ok=True)
files, occurrences, definitions = inventory('original')
combined = [r for r in occurrences if r['combined superscript']]
forms = sorted(set(r['old'] for r in combined))
cases = []
for n in range(1, 7):
    cases.append((f'right-{n}', 'x'+"'"*n, 'x^{' + r'\prime'*n + '}'))
    cases.append((f'left-{n}', '{}'+"'"*n+'f', '{}^{' + r'\prime'*n + '}f'))
cases.append(('explicit-prime-brace', r'x^\prime', r'x^{\prime}'))
cases.extend([('zero-brace', 'x^0', 'x^{0}'), ('ring-brace', r'1^\circ', r'1^{\circ}')])
for k, old in enumerate(forms, 1):
    expression = '$x'+old+'$'
    selected = lexical_candidates(expression)
    new = expression
    for r in reversed(disjoint_replacements(expression, selected)):
        new = new[:r['start']] + r['new'] + new[r['end']:]
    cases.append((f'combined-{k:02}', expression[1:-1], new[1:-1]))
cases += [('script-three', r'\scriptstyle x'+"'''", r'\scriptstyle x^{\prime\prime\prime}'),
          ('subscript-two', "x_i''", r'x_i^{\prime\prime}')]
common_path = active_path('original-language/volume-III/common.tex')
common = common_path.read_bytes()
head = r'''
\def\BookRunningTitle{Volume III exact prime encoding proof}
\input{''' + str(common_path) + r'''}
\pagestyle{empty}
\newbox\OldMath
\newbox\NewMath
\showboxbreadth=10000
\showboxdepth=1000
\tracingoutput=1
\newcommand{\CompareMath}[3]{%
\setbox\OldMath=\hbox{$#2$}%
\setbox\NewMath=\hbox{$#3$}%
\typeout{C3BOX #1 OLD wd=\the\wd\OldMath; ht=\the\ht\OldMath; dp=\the\dp\OldMath}%
\typeout{C3BOX #1 NEW wd=\the\wd\NewMath; ht=\the\ht\NewMath; dp=\the\dp\NewMath}%
\typeout{C3NODES #1 OLD}%
\shipout\vbox{\hbox{\box\OldMath}}%
\typeout{C3NODES #1 NEW}%
\shipout\vbox{\hbox{\box\NewMath}}%
}
\begin{document}
'''
body = '\n'.join(r'\CompareMath{'+name+'}{'+old+'}{'+new+'}' for name, old, new in cases)
tex = D / 'prime_morphism.tex'
tex.write_text(head + body + '\n' + r'\end{document}'+'\n')
run = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', tex.name],
                     cwd=D, env=environment(), capture_output=True, text=True)
(D / 'prime_morphism_console.txt').write_text(run.stdout + run.stderr)
if run.returncode:
    raise RuntimeError(run.stdout[-4000:] + run.stderr[-1000:])
log = (D / 'prime_morphism.log').read_text(errors='replace')
results = []
for name, old, new in cases:
    def nodes(which):
        start = log.index('C3NODES ' + name + ' ' + which)
        end = log.find('C3NODES ', start + 1)
        segment = log[start:end if end >= 0 else len(log)]
        a = segment.index('....\\mathon\n') + len('....\\mathon\n')
        b = segment.index('....\\mathoff', a)
        return segment[a:b].splitlines()
    old_nodes, new_nodes = nodes('OLD'), nodes('NEW')
    if old_nodes != new_nodes:
        raise ValueError('Node-list mismatch: ' + name + '\n' + repr((old_nodes, new_nodes)))
    dims = [re.search(r'^C3BOX '+re.escape(name)+' '+which+r' (.*)$', log, re.M)[1]
            for which in ('OLD', 'NEW')]
    assert dims[0] == dims[1], (name, dims)
    results.append({'id': name, 'old': old, 'new': new, 'dimensions': dims[0],
                    'node lines': len(old_nodes), 'identical node lists': True})
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
receipt = {'scope': 'Volume III actual prime syntax; no glyph identity asserted by this TeX proof',
           'actual combined occurrences': len(combined), 'unique combined forms': len(forms),
           'pair count': len(cases), 'common path': str(common_path.relative_to(ROOT)),
           'common sha256': hashlib.sha256(common).hexdigest(),
           'pairs': results,
           'artifacts': {p.name: sha(p) for p in (tex, D/'prime_morphism.pdf', D/'prime_morphism.log')},
           'source occurrences': [{k:r[k] for k in ('file','page','line','old')} for r in combined]}
(D/'prime_morphism_receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps({k:receipt[k] for k in ('actual combined occurrences','unique combined forms','pair count','artifacts')}, indent=2))
