"""Record the bounded VI53 trace doubt; preserve the displayed numerator exactly."""
from pathlib import Path
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json

from c3_records import active_path, add_place, append_markdown, append_tsv, event, read_tsv

O = Path('out')
C = O/'knowledge/CHEATSHEET/cases/G032'
I = json.loads((C/'A0021_independent_vi_pages.json').read_text())
sha = lambda b: hashlib.sha256(b).hexdigest()
before = r'\sin A\;{}^{\prime}'
after = r'\SourceUncertain{\sin A\;{}^{\prime}}{\sin A}'
evidence = (r'In the second numerator of formula 19, both principal and grey copies preserve a short detached high oblique trace well to the right of \(A\). '
            r'The trace is shorter and more remote than the complete adjacent primes. The existing \(\sin A\;{}^{\prime}\) remains displayed, '
            r'with \(\sin A\) recorded as the unselected reading that leaves the detached trace unassigned. The images leave its identity unresolved. '
            r'Two exact evaluations at \((A,A^{\prime},\varphi,\mathrm d\varphi,\mathrm d\lambda)=(0,\pi/2,0,0,-1)\) give '
            r'\(\mathrm dh=0\), \(\mathrm dh^{\prime}=1\); assigning the trace to \(A^{\prime}\) gives formula 19 right side \(1\), '
            r'and evaluating the second numerator as \(\sin A\) gives \(0\). The assigned \(\mathrm d\varphi=0\) and these values are recorded without selecting the trace identity.')

assert not any(r['id']=='A0021' for r in read_tsv('PLACES_ADDED_BY_RUN.tsv'))
assert not (C/'A0021_applied_receipt.json').exists()

# These are exact values at the one stated angle assignment, not floating-point estimates.
sA, cA, sAp, cAp, cphi, den = map(Fraction, (0,1,1,0,1,1))
dphi, dlambda = Fraction(0), Fraction(-1)
dh = -cA*dphi-cphi*sA*dlambda
dhp = -cAp*dphi-cphi*sAp*dlambda
rhs_primed = -sAp/den*dh+sAp/den*dhp
rhs_unprimed = -sAp/den*dh+sA/den*dhp
assert (dh,dhp,rhs_primed,rhs_unprimed,dphi)==(0,1,1,0,0)

prepared = []
for ed, r in zip(('original','english','german'), I['source equations']):
    rel = r['file'].removeprefix('repo/')
    p = active_path(rel)
    raw = p.read_bytes()
    assert sha(raw)==r['SHA-256'], (ed,sha(raw))
    old, new = before.encode(), after.encode()
    assert raw.count(old)==1, ed
    at = raw.index(old)
    current = raw[:at]+new+raw[at+len(old):]
    assert current[:at]+old+current[at+len(new):]==raw
    common = active_path(str(Path(rel).parent.parent/'common.tex')).read_bytes()
    definition = rb'\newcommand{\SourceUncertain}[2]{#1}'
    assert common.count(definition)==1
    # Substitution of #1 in this exact definition returns the complete pre-edit token fragment.
    emitted = after[len(r'\SourceUncertain{'):-(len(r'}{\sin A}'))]
    assert emitted==before
    prepared.append((ed,rel,raw,current,at,common))

append_tsv('PLACES_ADDED_BY_RUN.tsv', {
    'id':'A0021','volume':'VI','scan page':'53',
    'file (under repo/)':prepared[0][1],'line':'66',
    'kind':'detached raised trace qualified during rendered comparison',
    'what the note says':evidence,
    'note file':'out/knowledge/CHEATSHEET/cases/G032/A0021_case.md',
})
rows=[]
for ed,rel,raw,current,at,common in prepared:
    dest=O/'repo'/rel
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(current)
    line=raw[:at].count(b'\n')+1
    ledger={'original':'CHANGES_ORIGINAL.tsv','english':'CHANGES_EN.tsv','german':'CHANGES_DE.tsv'}[ed]
    row={'volume':'VI','scan page':'53','file':'repo/'+rel,'line':str(line),
         'before':before,'after':after,'kind':'explicit retained reading doubt','place':'A0021'}
    row['what the scan shows' if ed=='original' else 'why']=evidence
    append_tsv(ledger,row)
    assert any(r['path'].removeprefix('repo/')==rel for r in read_tsv('CHANGED_FILES.tsv'))
    rows.append({'edition':ed,'file':rel,'line':line,'byte offset':at,
                 'before':before,'after':after,'before SHA-256':sha(raw),'after SHA-256':sha(current),
                 'exact inverse verified':True,'all neighboring bytes unchanged':True,
                 'common.tex SHA-256':sha(common),'exact emitting definition':r'\newcommand{\SourceUncertain}[2]{#1}',
                 'expanded first argument':emitted,'expanded first argument equals complete old fragment':True})

append_tsv('DOUBTS.tsv',{'volume':'VI','scan page':'53','place':'formula 19, second numerator after sin A',
    'the readings the ink allows':after,'why it does not decide':evidence+' Both copies were independently opened by root and vi_pages.',
    'place id':'A0021'})
add_place('A0021',evidence,'doubt kept','carried into English and German','root',checked='vi_pages')

receipt={'place':'A0021','volume':'VI','source leaf':53,'reader':'root','independent reader':'vi_pages',
    'native finding':evidence,'actual native images':I['actual images'],
    'principal equation17':r'\mathrm dh=-\cos A\,\mathrm d\varphi-\cos\varphi\sin A\,\mathrm d\lambda',
    'principal equation18':r'\mathrm dh^{\prime}=-\cos A^{\prime}\,\mathrm d\varphi-\cos\varphi\sin A^{\prime}\,\mathrm d\lambda',
    'exact angle and differential assignment':r'(A,A^{\prime},\varphi,\mathrm d\varphi,\mathrm d\lambda)=(0,\pi/2,0,0,-1)',
    'exact sine and cosine values':{'sin A':'0','cos A':'1','sin A prime':'1','cos A prime':'0','cos phi':'1','sin(A prime-A)':'1'},
    'finite evaluations':{'dh':str(dh),'dh prime':str(dhp),'RHS assigning trace to A prime':str(rhs_primed),
                          'RHS evaluating unprimed sin A':str(rhs_unprimed),'assigned dphi':str(dphi)},
    'semantic map for primed evaluation':r'The displayed empty-base prime in \sin A\;{}^{\prime} is assigned to the adjacent A, evaluating that numerator as \sin(A^{\prime}).',
    'semantic map for unprimed evaluation':r'The second numerator is evaluated as \sin A; the short detached trace has no assigned variable-changing role in that evaluation.',
    'changes':rows,'display preservation':'Each current SourceUncertain definition expands to its first argument #1, whose exact token sequence is the complete old fragment; the unselected alternative is not emitted.',
    'source after-check':'pending independent inspection of all three current counterparts',
    'new rendered comparison':'pending final rebuild; old emitted tokens are preserved exactly',
    'recorded UTC':datetime.now(timezone.utc).isoformat(timespec='seconds')}
(C/'A0021_applied_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
case=r'''# A0021 — VI scan 53, detached trace in formula 19

The principal and matched grey copies both retain a short, remote, high oblique trace to the right of the second numerator \(A\). Root and vi_pages independently opened the native regions. The displayed numerator remains \(\sin A\;{}^{\prime}\). The source now wraps it as `\SourceUncertain{\sin A\;{}^{\prime}}{\sin A}`. The current macro definition is `\newcommand{\SourceUncertain}[2]{#1}` in each edition. Substitution of its first argument returns exactly the complete old token sequence, preserving the displayed trace and spacing.

## The finite calculation

At \((A,A^{\prime},\varphi,\mathrm d\varphi,\mathrm d\lambda)=(0,\pi/2,0,0,-1)\), the read equations 17 and 18 give
\[
\mathrm dh=-1\cdot0-1\cdot0\cdot(-1)=0,
\qquad
\mathrm dh^{\prime}=-0\cdot0-1\cdot1\cdot(-1)=1.
\]
Also \(\sin(A^{\prime}-A)=1\). Assigning the displayed empty-base prime to the adjacent \(A\) makes the second numerator \(\sin(A^{\prime})=1\); equation 19 then evaluates to \(-1\cdot0+1\cdot1=1\), while the assigned \(\mathrm d\varphi=0\). Evaluating that numerator as \(\sin A=0\) gives \(-1\cdot0+0\cdot1=0\). These two concrete evaluations are recorded separately from the contour reading. The retained mark remains an explicit doubt.

## Evidence and source map

`A0021_applied_receipt.json` binds the five actually opened principal/grey regions, exact equations, finite arithmetic and three current source fragments. Each whole-file inverse returns the independently recorded preimage hash. `A0021_independent_vi_pages.json` and its Markdown companion preserve the second reader's prior independent reading and calculation. The finite mismatch supplies no replacement for the unresolved ink; no trace was erased and no repaired formula was installed. Whole-page credit is unchanged.
'''
(C/'A0021_case.md').write_text(case)
append_markdown('knowledge/CHEATSHEET/cases/G032/case.md','\n\n## Added trace doubt A0021\n\nSee `A0021_case.md` and `A0021_applied_receipt.json` for scan53 formula19: the displayed detached mark is preserved by an identity-expanding uncertainty wrapper in all three editions, with two exact finite evaluations recorded separately from its unresolved identity.\n')
event('C3-VI53-A0021-ROOT-FINITE','root',evidence+' Exact rational arithmetic, the five actually opened image hashes and both semantic maps are in knowledge/CHEATSHEET/cases/G032/A0021_applied_receipt.json.','computation or formal certificate')
event('C3-VI53-A0021-DISPLAY-PRESERVATION','root','Three exact uncertainty-wrapper substitutions applied. Each current SourceUncertain definition expands to #1 and reproduces the complete pre-edit numerator tokens, including the detached prime and spacing. Whole-file inverse hashes agree. Independent source after-check and final PDF reconciliation remain separately pending.')
print({'place':'A0021','source fragments':len(rows),'dh':str(dh),'dh prime':str(dhp),'two RHS values':[str(rhs_primed),str(rhs_unprimed)]})
