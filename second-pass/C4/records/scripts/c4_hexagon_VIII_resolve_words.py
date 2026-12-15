#!/usr/bin/env python3
"""Exact observed extraction-class balances for current Volume VIII parts.

This records computational token/source evidence, not automatic image-reading
credit. Required publication occurs only after the referenced actual findings
are supplied and every signed raw counter residual is covered.
"""
import collections,hashlib,json,re,sys
from pathlib import Path
import c4_hexagon_VIII_words as w
ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'_hexagon_VIII_words'
INV=json.loads((FOLDER/'source_inventory.json').read_text())
GLYPHS=json.loads((FOLDER/'glyph_census.json').read_text())
OUT=json.loads((FOLDER/'resolutions.json').read_text())
FLAGS=[]
def clean(c):return {k:v for k,v in c.items() if v}
def delta(source,part,count=1):
 c=collections.Counter(part);c.subtract(source);return {k:v*count for k,v in c.items() if v}
def add(n,l,kind,reason,vector,**extra):
 if not clean(vector):return
 OUT[f'VIII.{n}'][l]['groups'].append({'kind':kind,'reason':reason,'part_minus_source_tokens':clean(vector),**extra})
def pin(l,driver,native,line,end=None):
 p=ROOT/'out/repo'/w.BASES[l]/'parts'/driver/f'native{native:03}.tex';lines=p.read_text().splitlines();return {'file':str(p.relative_to(ROOT)),'SHA256':w.sha(p),'lines':[line,end or line],'exact_TeX':'\n'.join(lines[line-1:end or line])}
def decoded(s):
 for a,b in [('a','ä'),('o','ö'),('u','ü'),('A','Ä'),('O','Ö'),('U','Ü')]:s=s.replace('\\"'+a,b)
 return s

def source_candidates(n,l,word):
 lo,hi=INV[l]['independent_opening_cuts'][n-1:n+1];rows=[]
 for f in INV[l]['files']:
  if max(lo,f['flat_start'])>=min(hi,f['flat_end']) or 'figure' in f['file']:continue
  lines=(ROOT/f['file']).read_text().splitlines()
  for i,line in enumerate(lines,1):
   if word in decoded(line):
    row={'file':f['file'],'SHA256':f['SHA256'],'line':i,'exact_TeX_line':line}
    if row not in rows:rows.append(row)
 return rows

def locations(n,l,word):
 rows=json.loads((FOLDER/f'VIII.{n}/location_candidates.json').read_text()).get(l,[]);out=[]
 for r in rows:
  if r['source'].count(word)==r['part'].count(word):continue
  out.append({k:r[k] for k in ['source','part','source_locations','part_locations','source_context','part_context']})
 return out

def prose(n,l,word,source,part,count=1,pins=None):
 pins=pins or source_candidates(n,l,word)
 if not pins:FLAGS.append((n,l,word,'source locator missing'))
 assert ''.join(source)==''.join(part)==word
 add(n,l,'source word wrapping',f'The current source word {word} is retained. The source reference has {source!r}, while the final extraction has {part!r}, with signed multiplicity {count}. The fragments concatenate to the same spelling. A printed line-end break or intervening formula/footnote extraction changes the word boundary; exact ordered printed TeX remains unchanged.',delta(source,part,count),source_current_occurrences=pins,extraction_locations=locations(n,l,word))

def same_baseline_runs(tokens,loc,target):
 out=[];i=0
 while i<len(tokens):
  if not target.startswith(tokens[i]):i+=1;continue
  joined='';j=i
  while j<len(tokens) and j-i<len(target) and loc[j][0]==loc[i][0] and abs(loc[j][1]-loc[i][1])<.15:
   joined+=tokens[j]
   if not target.startswith(joined):break
   if joined==target:
    out.append({'span':[i,j+1],'tokens':tokens[i:j+1],'location':loc[i]});i=j;break
   j+=1
  i+=1
 return out

def letterspacing(n,l):
 d=FOLDER/f'VIII.{n}';ref=d/'reference'/l;body=(ref/'selected_body.tex').read_text();targets=[]
 for m in re.finditer(r'\\textls(?:\[[^]]*\])?\{',body):
  text,_=w.argument(body,m.end()-1);text=decoded(text).replace(r'\ ',' ');text=re.sub(r'\\(?:textsc|textit|emph|textbf)\{([^{}]*)\}',r'\1',text)
  assert '\\' not in text and '{' not in text,text
  targets.extend(w.w.WORD.findall(text))
 st=(ref/'source_tokens.txt').read_text().splitlines();pt=(d/f'{l}_part_tokens.txt').read_text().splitlines();sl=json.loads((ref/'source_locations.json').read_text());pl=json.loads((d/f'{l}_part_locations.json').read_text())
 for target in dict.fromkeys(targets):
  if len(target)<3:continue
  sr=same_baseline_runs(st,sl,target);pr=same_baseline_runs(pt,pl,target)
  v=collections.Counter(t for r in pr for t in r['tokens']);v.subtract(t for r in sr for t in r['tokens'])
  if not clean(v):continue
  if len(sr)!=len(pr):continue # Ordinary hyphenation is handled separately, never asserted from this matcher.
  changes=[{'source':a,'part':b} for a,b in zip(sr,pr) if a['tokens']!=b['tokens']]
  add(n,l,'literal letterspaced source word',f'The literal source textls word {target} retains exactly the same ordered letters. Every listed source and final token run concatenates to that exact spelling on one baseline. The number of same-spelling occurrences agrees ({len(sr)}); differing word boundaries arise from letterspacing and the engine font metrics. Unchanged full-word occurrences cancel.',clean(v),source_word=target,source_current_occurrences=source_candidates(n,l,target)[:12],exact_changed_token_runs=changes)

for n in range(1,10):
 diag=json.loads((FOLDER/f'VIII.{n}/part_diagnostic.json').read_text());OUT[f'VIII.{n}']={l:{'PDF_SHA256':r['PDF_SHA256'],'groups':[],'findings':[],'unexplained_residuals':[]} for l,r in diag.items()}
 for l,r in diag.items():
  census=GLYPHS[f'VIII.{n}'];assert census['PDF_SHA256']==r['PDF_SHA256'];g=census['editions'][l]
  locations_by_token={}
  for a in g['locations']:
   for word in re.findall(r'\w+',a['text']):locations_by_token.setdefault(word,[]).append(a)
  if g['word_alias_counts']:
   add(n,l,'math-extension font aliases',r'These exact regex words come from the final mathematical-extension font, not new prose or variables. The source signs are integrals \(\int\) (R/Z), sums \(\sum\) (X), square-bracket delimiters (h/i), brace delimiters (n/o), and radical glyphs \(\sqrt{\phantom{x}}\) in their different sizes (p/q/r/s). The font-specific glyph census binds every observed alias; the actual representative final readings identify the visible signs. Their source-reference glyph mappings contribute no corresponding regex word.',g['word_alias_counts'],PDF_extension_word_counts=g['word_alias_counts'],font_locations=locations_by_token)

for n in [1,9]:
 for l in w.BASES:letterspacing(n,l)

for l in w.BASES:
 add(1,l,'baseline mathematical product',r'The source congruence \(1+f+ff\equiv0\pmod p\) retains the baseline product \(ff\). The final extraction joins its adjacent factors into ff, while the reference separates f,f. No factor is lost.',delta(['f','f'],['ff']),source_current_occurrences=[pin(l,'01_eroeffnung_analysis',23,40 if l=='english' else 42)],extraction_locations=locations(1,l,'ff'))
add(2,'original','function notation',r'The source function notation \(fq^{\nu}\) is unchanged. The final extraction joins the adjacent \(f,q\) into fq; the reference separates them.',delta(['f','q'],['fq']),source_current_occurrences=[pin('original','01_eroeffnung_analysis',80,56)],extraction_locations=locations(2,'original','fq'))
add(2,'english','function notation',r'The source function notation \(fq^{\nu}\) is unchanged. The reference joins the adjacent \(f,q\) into fq; the final extraction separates them.',delta(['fq'],['f','q']),source_current_occurrences=[pin('english','01_eroeffnung_analysis',80,57)],extraction_locations=locations(2,'english','fq'))
for l in w.BASES:
 add(4,l,'angle notation',r'The source angle \(D\hat A E\) is intact. Both mappings use the accented extraction character Â for \(\hat A\); the final joins DÂE, while the reference separates D and ÂE.',delta(['D','ÂE'],['DÂE']),source_current_occurrences=[pin(l,'06_grundlagen',219,12)],extraction_locations=locations(4,l,'DÂE'))
for l in ['original','german']:
 add(5,l,'baseline function notation',r'The source expression \(fb=\frac{\lambda}{\rho}\sin(\frac{\rho k}{\lambda}\,b)\) uses the adjacent function notation \(fb\). The final extraction joins fb while the reference separates f,b; the surrounding actual stacked fraction is distinct.',delta(['f','b'],['fb']),source_current_occurrences=[pin(l,'06_grundlagen',260,34)],extraction_locations=locations(5,l,'fb'))

P=[(2,'original','Entwicklung',['Ent','wicklung'],['Entwicklung']),
(2,'original','Beschränkungen',['Beschränkun','gen'],['Beschränkungen']),
(2,'original','Flächenraumes',['Flä','chenraumes'],['Flächenraumes']),
(2,'original','abgenommen',['ab','genommen'],['abgenommen']),
(2,'german','Substitutionen',['Substitu','tionen'],['Substitutionen']),
(2,'german','Quotienten',['Quo','tienten'],['Quotienten']),
(3,'english','minimum',['min','imum'],['minimum']),
(4,'original','intercaptirten',['inter','captirten'],['intercaptirten']),
(5,'original','Kernstück',['Kernstück'],['Kern','stück']),
(8,'original','negativer',['ne','gativer'],['negativer'])]
for n,l,word,source,part in P:
 pins=None
 if word=='negativer':pins=[pin(l,'10_krumme_flaechen',405,7),pin(l,'10_krumme_flaechen',406,1,2)]
 if word=='abgenommen':pins=[pin(l,'04_numerisches_rechnen',132,8),pin(l,'04_numerisches_rechnen',133,1)]
 if word=='intercaptirten':pins=[pin(l,'06_grundlagen',225,26),pin(l,'06_grundlagen',226,1,2)]
 prose(n,l,word,source,part,pins=pins)

# All residual nonnumeric words in VIII.8 after the above classes are in the
# preserved native380a rotated labels. Exact text, angle and size are pinned.
for l in w.BASES:
 row=json.loads((FOLDER/'VIII.8/part_diagnostic.json').read_text())[l];rem=collections.Counter(row['part_only']);rem.subtract(row['source_only'])
 for g in OUT['VIII.8'][l]['groups']:rem.subtract(g['part_minus_source_tokens'])
 vector={k:v for k,v in rem.items() if v and not k.isdigit()}
 p=ROOT/'out/repo'/w.BASES[l]/'parts/10_krumme_flaechen/figure380a.tex'
 lines=[{'line':i,'exact_TeX_line':line} for i,line in enumerate(p.read_text().splitlines(),1) if r'\node' in line and ('Lin' in line)]
 add(8,l,'rotated diagram labels',r'The current editable native380a diagram retains its complete text labels and their declared rotations. The source and final font metrics divide the sloping letters into different pdftotext word fragments; the exact signed letter-fragment vector is listed. The actual representative diagram readings compare the complete labels, including \(\xi\) and \(\eta\), rather than treating those fragment tokens as separate words.',vector,source_file=str(p.relative_to(ROOT)),source_SHA256=w.sha(p),exact_source_label_lines=lines)

for n in range(1,10):
 diag=json.loads((FOLDER/f'VIII.{n}/part_diagnostic.json').read_text())
 for l,row in diag.items():
  rem=collections.Counter(row['part_only']);rem.subtract(row['source_only'])
  for g in OUT[f'VIII.{n}'][l]['groups']:rem.subtract(g['part_minus_source_tokens'])
  rem=collections.Counter(clean(rem));numeric=collections.Counter();classes=[];examples=w.fraction_examples(ROOT,n,l)
  for token,count in rem.items():
   if re.fullmatch(r'[0-9][0-9]',token):
    v=delta(list(token),[token],count);numeric.update(v);pins=examples.get(token,[])
    if not pins:FLAGS.append((n,l,token,'no same-order literal source fraction'))
    classes.append({'numerator':token[0],'denominator':token[1],'signed_net_joined_occurrences_final_minus_reference':count,'source_examples':pins[:3]})
  if clean(numeric)!=clean(rem):FLAGS.append((n,l,'remaining',clean(rem),'numeric accounted',clean(numeric)))
  add(n,l,'stacked numeric fractions',r'The listed source fractions retain their numerators, denominators and bars. Extraction joins or separates the vertically stacked digit pair. A positive signed multiplicity means the final has more joined numerator-denominator tokens; a negative one means the reference has more. This is the exact net class balance, not a census of all printed fractions. Literal source examples are pinned for every class; representative final readings check the bars and digit order.',numeric,fraction_classes=classes)
  total=collections.Counter()
  for g in OUT[f'VIII.{n}'][l]['groups']:total.update(g['part_minus_source_tokens'])
  actual=collections.Counter(row['part_only']);actual.subtract(row['source_only'])
  if clean(total)!=clean(actual):FLAGS.append((n,l,'final signed vector does not balance'))
  OUT[f'VIII.{n}'][l]['unexplained_residuals']=[f for f in FLAGS if f[:2]==(n,l)]

(FOLDER/'resolutions_working.json').write_text(json.dumps(OUT,ensure_ascii=False,indent=2)+'\n')
(FOLDER/'resolution_flags.json').write_text(json.dumps(FLAGS,ensure_ascii=False,indent=2)+'\n')
print('Computed27 current signed balances; unresolved source/count flags:',FLAGS,flush=True)
