#!/usr/bin/env python3
"""Record native references actually opened by iv_figures before the IV English review."""
import hashlib,json
from pathlib import Path
from PIL import Image
from c3_records import OUT,event

D=OUT/'knowledge/CHEATSHEET/cases/G028'
raised=json.loads((D/'IV_LATE_RAISED_PRIMARY_iv_figures.json').read_text())
rootbeta=json.loads((D/'root_encountered_beta_readings.json').read_text())
beta=json.loads((D/'beta_primary_selection.json').read_text())
prime=json.loads((D/'primary_prime_readings.json').read_text())
ring_leaves=sorted({r['leaf'] for r in raised['readings'] if r['glyph reading']=='raised ring'})
beta_leaves=sorted(map(int,beta['counts by leaf']))
prime_leaves=sorted(r['source leaf'] for r in prime['leaves'])
leaves=sorted(set(ring_leaves)|set(beta_leaves)|set(prime_leaves)|{209,481})
assert(len(ring_leaves),len(beta_leaves),len(prime_leaves),len(leaves))==(48,17,36,94)

findings={
44:r'The two letters in the second bracket pair of display (V) each have the small upper loop and rounded closed lower bowl. The selected pair is \([\varbeta\varbeta]\).',
45:r'The first-line mixed brackets each have a looped beta, once in \([\alpha\varbeta]\) and once in \([\varbeta\gamma]\).',
46:r'The prose bracket \([\varbeta\varbeta]\) contains two complete looped signs, between the repeated-alpha and repeated-gamma brackets.',
53:r'The second coordinate-error row contains three looped beta signs, unprimed, singly primed, and doubly primed. The adjacent raised zeros on the coordinate letters are upright ovals.',
56:r'Twenty complete looped beta signs are visible across the four opened half-width native contexts: four in the first IV expansion, nine in the following three identities, two in the coefficient equalities, two in the final IV formula, and three in the bottom V formulas. Prime strokes remain attached to the same selected coefficients.',
57:r'Eight complete looped beta signs occur in the bounded contexts: two, one, and one in the top three formulas; two in the displayed expression for \(N\); one in the radical; and one in the opening expression of Article 40. The upper and lower halves together contain each complete selected sign.',
70:r'Formula (8) has six looped beta signs, distributed one in the first row, four in the second row, and one in the third. The right crop completes the shared bracket and formula number.',
251:r'One looped beta multiplies \(dq\) in the substitution for \(dp^{\prime}\), and one occurs in the subsequent four-coefficient prose list.',
259:r'The opening curvature coefficient list contains one looped beta; the lower equality begins with a second looped beta before \(-2f^{0}\).',
261:r'The prose coefficient list has one looped beta, and formulas (11), (12), (13), and (14) each contain one more, giving five selected signs.',
262:r'The leading equality \(\alpha=\varbeta=\gamma\) contains one looped beta. Each of the lower three angle equations has one, giving four selected signs.'}

def image_info(path):
 p=Path(path).resolve();w,h=Image.open(p).size
 return {'file':str(p.relative_to(OUT)),'SHA-256':hashlib.sha256(p.read_bytes()).hexdigest(),'width':w,'height':h,'actually opened by':'iv_figures'}

new=[]
for row in rootbeta['leaves']:
 n=row['leaf'];new.append({'source leaf':n,'scope':'selected bounded beta positions','positions':row['glyphs actually observed'],
                         'finding':findings[n],'images':[image_info(D/name) for name in row['actual images']]})
for n in [54,55]:
 row=next(r for r in prime['leaves'] if r['source leaf']==n)
 im=[image_info(OUT/r['file']) for r in row['images'] if r['use']=='actual selected-glyph reading']
 finding=(r'The biquadratic list visibly gives \(e^{\prime4}\) and \(e^{\prime\prime4}\), preserving one and two prime strokes before the exponent digit.' if n==54 else
          r'The three biquadratic lists show \(m^{\prime4},m^{\prime\prime4}\), \(e^{\prime4},e^{\prime\prime4}\), and \(\varepsilon^{\prime4},\varepsilon^{\prime\prime4}\). Each pair has respectively one and two distinct prime strokes before the digit \(4\).')
 new.append({'source leaf':n,'scope':'selected combined prime/power positions','positions':len(row['selected candidates']),
             'finding':finding,'images':im,'selected candidates':row['selected candidates']})
new.append({'source leaf':209,'scope':'listed notation exemplar','positions':1,
            'finding':r'The mark after \(90\) in \(90^{0}-u\) is an upright closed oval, visibly taller than its width; the native exemplar retains the numeral-zero atom.',
            'images':[image_info(D/'IV209-zero-prose-root.png')]})
assert sum(r['positions'] for r in new if r['scope']=='selected bounded beta positions')==56

refs=[]
for n in leaves:
 row={'source leaf':n,'categories':[],'prior personally read native receipts':[],'exact raised-ring ordinals':[],
      'bounded beta count':int(beta['counts by leaf'].get(str(n),0)),'selected prime positions':0}
 if n in ring_leaves:
  rr=[r for r in raised['readings'] if r['leaf']==n and r['glyph reading']=='raised ring']
  row['categories'].append('changed raised rings');row['exact raised-ring ordinals']=[r['ordinal'] for r in rr]
  row['prior personally read native receipts'].append('IV_LATE_RAISED_PRIMARY_iv_figures.json')
  row['ring native images']= [image_info(Path(p)) for p in sorted({p for r in rr for p in r.get('native crops actually opened',r.get('native crop group actually opened',[]))})]
 if n in beta_leaves:
  row['categories'].append('bounded looped beta correction')
  row['exact beta source spans']=[r for r in beta['source spans'] if r['leaf']==n]
  if n==253:row['prior personally read native receipts'].append('SECOND_PRIME_READ_iv_figures.json')
  elif n in [314,315,316,337,338]:row['prior personally read native receipts'].append('IV_ENCOUNTERED_BETA_iv_figures.json')
  else:row['new native preparation entry']=n
 if n in prime_leaves:
  pr=next(r for r in prime['leaves'] if r['source leaf']==n)
  row['categories'].append('selected prime witnesses');row['selected prime positions']=len(pr['selected candidates'])
  row['exact prime candidates']=pr['selected candidates']
  if n in [54,55]:row['new native preparation entry']=n
  else:row['prior personally read native receipts'].append('SECOND_PRIME_READ_iv_figures.json')
 if n==209:
  row['categories'].append('listed raised-zero exemplar');row['new native preparation entry']=209
 if n==481:
  row['categories'].append('absent native superscript at ordinal8')
  row['blank-position native images']=[image_info(D/'IV481-right-ordinal8-iv-figures.png'),image_info(D/'IV481-grey-ordinal8-iv-figures.png')]
  row['prior personally read native receipts'].append('IV_LATE_RAISED_PRIMARY_iv_figures.json')
 refs.append(row)

result={'worker':'iv_figures','volume':'IV','target edition':'english','status':'native preparation complete; PDF comparison has not started',
        'scope':'Actual marked-region review only. The 94-leaf union is derived from the exact native receipts; no whole-page certification.',
        'ring leaves':ring_leaves,'beta leaves':beta_leaves,'prime leaves':prime_leaves,'review leaves':leaves,
        'newly opened native contexts':new,'new native images actually opened':len({im['file'] for r in new for im in r['images']}),
        'source leaf references':refs}
(D/'ENGLISH_NATIVE_PREPARATION_iv_figures.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
lines=['# Volume IV English review — native preparation','',result['scope'],'',
       'The review set has 94 leaves: the union of 48 raised-ring leaves, 17 bounded beta leaves, 36 selected prime-witness leaves, and the explicit examples on 209 and 481. No PDF comparison is claimed by this preparation.','',
       'Previously recorded personal native readings supply the late ring positions, thirteen late beta positions, five beta positions on 253, and the other 34 prime witness leaves. The following contexts were additionally opened for this English review.','']
for r in new:
 lines += [f"## Source leaf {r['source leaf']}",'',r['finding'],'']
 for im in r['images']:lines.append(f"- `{Path(im['file']).name}` — SHA-256 `{im['SHA-256']}`; {im['width']} × {im['height']} pixels.")
 lines.append('')
(D/'ENGLISH_NATIVE_PREPARATION_iv_figures.md').write_text('\n'.join(lines)+'\n')
print({'review leaves':len(leaves),'new native images actually opened':result['new native images actually opened'],'newly opened contexts':len(new)})
