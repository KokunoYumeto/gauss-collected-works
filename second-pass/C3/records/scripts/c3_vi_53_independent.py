from pathlib import Path
import hashlib,json,sys
from datetime import datetime,timezone
import sympy as s
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import event
B=Path(__file__).resolve().parents[2];O=B/'out';C=O/'knowledge/CHEATSHEET/cases/G032'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
A=s.Integer(0);Ap=s.pi/2;phi=s.Integer(0);dphi=s.Integer(0);dlam=s.Integer(-1)
dh=-s.cos(A)*dphi-s.cos(phi)*s.sin(A)*dlam
dhp=-s.cos(Ap)*dphi-s.cos(phi)*s.sin(Ap)*dlam
den=s.sin(Ap-A)
rhs_prime=-s.sin(Ap)/den*dh+s.sin(Ap)/den*dhp
rhs_unprimed=-s.sin(Ap)/den*dh+s.sin(A)/den*dhp
assert (dh,dhp,den,rhs_prime,rhs_unprimed)==(0,1,1,1,0)
images=[f'knowledge/CHEATSHEET/cases/G030/VI053-native-locator-{k}-{side}.png'for k in (1,2)for side in ('left','right')]+['knowledge/CHEATSHEET/cases/G030/VI053-grey-formula-region.png']
files=[]
for base in ['original-language/volume-VI/edition-20261114','translations/volume_VI/english','translations/volume_VI/german']:
 p=O/'repo'/base/'sections/poli_052_054.tex'
 rows=[{'line':i,'exact text':l}for i,l in enumerate(p.read_text().splitlines(),1)if any('{' +str(n)+'}'in l for n in (17,18,19))and 'GaussVIPoli' in l]
 assert len(rows)==3
 files.append({'file':p.relative_to(O).as_posix(),'SHA-256':sha(p),'equations':rows})
data={'place id':'A0021','reader':'vi_pages','scope':'Native scan 53, equations 17–19 and the detached trace to the right of the second numerator A. No edition mutation.','actual images':[{'image':p,'SHA-256':sha(O/p)}for p in images],'native finding':'Both principal and grey images show a small detached high oblique trace well to the right of A in the second numerator. It is shorter and more remote than the complete adjacent primes. Grey surrounding speckling remains visible. The observed trace is retained as visual evidence; its identity is unresolved by these images.','source equations':files,'exact finite assignment':{'A':'0',"A'":'pi/2','phi':'0','dphi':'0','dlambda':'-1'},'exact values':{'sin A':'0','cos A':'1',"sin A'":'1',"cos A'":'0','cos phi':'1',"sin(A'-A)":str(den),'dh from equation17':str(dh),"dh' from equation18":str(dhp),'equation19 RHS under trace-as-A-prime reading':str(rhs_prime),'equation19 RHS under unprimed-A reading':str(rhs_unprimed),'assigned dphi':str(dphi)},'semantic mapping':{'current exact numerator':r'\sin A\;{}^{\prime}','trace-as-A-prime evaluation':'The empty-base raised prime is assigned to the adjacent A, so the evaluated numerator is sin(A\u2032). This explicit interpretation gives RHS 1.','unprimed-A evaluation':'Only sin(A) is evaluated as the numerator and the detached mark is not assigned a variable-changing role. This explicit interpretation gives RHS 0.'},'limit':'This finite witness evaluates the two stated readings of the detached mark. It does not determine the historical intent or justify erasing the trace. No general theorem or repaired formula is asserted.','prior record check':'The carried C2 body files already contain the spaced apostrophe form. The exact prior searches and carried excerpts are retained in resolved_appearance_54_vi_pages.json; no place-specific prior doubt was located in those searched records.','recorded UTC':datetime.now(timezone.utc).isoformat(timespec='seconds')}
(C/'A0021_independent_vi_pages.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
(C/'A0021_independent_vi_pages.md').write_text(r'''# Scan 53: independent bounded reading and finite calculation

The principal and grey crops both retain a small detached high oblique trace to the right of the second numerator \(A\) in formula 19. Its short, remote contour is visible; these images leave its identity unresolved. Equations 17 and 18 were read in the principal native halves before this calculation.

For the exact assignment
\[
(A,A',\varphi,\mathrm d\varphi,\mathrm d\lambda)
=(0,\pi/2,0,0,-1),
\]
the native equations give
\[
\mathrm dh=-1\cdot0-1\cdot0\cdot(-1)=0,
\qquad
\mathrm dh'=-0\cdot0-1\cdot1\cdot(-1)=1.
\]
Also \(\sin(A'-A)=1\). Assigning the detached prime to the adjacent second numerator \(A\) evaluates the current numerator as \(\sin A'=1\), and formula 19 then has right side \(-1\cdot0+1\cdot1=1\), while the assigned \(\mathrm d\varphi=0\). Evaluating that numerator as \(\sin A=0\) gives \(-1\cdot0+0\cdot1=0\).

These are two explicit evaluations of the disputed mark. The finite mismatch does not determine the print's intent. No edition text was changed. The accompanying JSON binds the actual image hashes, all three current equation fragments, the exact semantic assignments, and the computation results.
''')
event('C3-VI53-A0021-INDEPENDENT-FINITE','vi_pages','Actually opened four principal native halves and matched grey formula crop; independently evaluated the exact finite assignment against read equations 17 and 18. Trace-as-A-prime gives equation19 RHS1 versus assigned dphi0; unprimed-A evaluation gives0. Trace identity remains unresolved; no edition mutation. Receipt knowledge/CHEATSHEET/cases/G032/A0021_independent_vi_pages.json.','computation or formal certificate')
print({'receipt':'A0021_independent_vi_pages.json','dh':str(dh),'dh_prime':str(dhp),'RHS_prime':str(rhs_prime),'RHS_unprimed':str(rhs_unprimed)})
