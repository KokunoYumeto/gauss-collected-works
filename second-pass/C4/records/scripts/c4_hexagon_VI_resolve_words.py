import sys,json,re,collections,hashlib
from pathlib import Path
sys.path.insert(0,'out/scripts');import c4_hexagon_VI_words as w
ROOT=Path('.').resolve();INV=json.loads((ROOT/'_hexagon_VI_words/source_inventory.json').read_text())
OUT={};FLAGS=[]
def clean(c):return {k:v for k,v in c.items() if v}
def delta(source,part,count=1):
 c=collections.Counter(part);c.subtract(source);return {k:v*count for k,v in c.items() if v}
def add(n,l,kind,reason,vector,**extra):
 OUT[f'VI.{n}'][l]['groups'].append({'kind':kind,'reason':reason,'part_minus_source_tokens':vector,**extra})
def source_candidates(n,l,word,pieces):
 lo,hi=INV[l]['independent_opening_cuts'][n-1:n+1]
 patterns=[re.escape(word)]
 if len(pieces)>1:patterns.append(r'(?:[\s{}\\\-]|(?:par|noindent|SourceLeaf|textbf|textit|emph|shortstack|\d+))*'.join(map(re.escape,pieces)))
 matches=[]
 for row in INV[l]['files']:
  if max(lo,row['flat_start'])>=min(hi,row['flat_end']):continue
  text=(ROOT/row['file']).read_text()
  for pat in patterns:
   for m in re.finditer(pat,text):
    line=text[:m.start()].count('\n')+1
    entry={'file':row['file'],'line':line,'SHA256':row['SHA256'],'exact_TeX_line':text.splitlines()[line-1]}
    if entry not in matches:matches.append(entry)
 return matches

def candidates(n,l,source,part):
 p=ROOT/f'_hexagon_VI_words/VI.{n}/location_candidates.json';cs=json.loads(p.read_text()).get(l,[])
 keys=set(source+part);rows=[]
 for c in cs:
  d=collections.Counter(c['part']);d.subtract(c['source'])
  if any(d[k] for k in keys):
   # Keep exact changed token classes and the neighboring words/geometry, not unrelated table reorder payloads.
   rows.append({'source_range':c['source_range'],'part_range':c['part_range'],'source_tokens_in_class':[x for x in c['source'] if x in keys],
    'part_tokens_in_class':[x for x in c['part'] if x in keys],
    'source_locations':sorted(set(tuple(x) for x in c['source_locations'])),'part_locations':sorted(set(tuple(x) for x in c['part_locations'])),
    'source_context':c['source_context'][:10]+c['source_context'][-10:],'part_context':c['part_context'][:10]+c['part_context'][-10:]})
 return rows

def prose(n,l,word,source,part,count=1,kind='word break'):
 matches=source_candidates(n,l,word,source if len(source)>1 else part)
 # Keep a complete bounded current-source candidate list; long repeated words are narrowed by reference native anchor below.
 loc=candidates(n,l,source,part)
 if len(matches)>10:
  pages={v[0] for x in loc for v in x['source_locations']};doc=w.fitz.open(ROOT/f'_hexagon_VI_words/VI.{n}/reference/{l}/reference.pdf');ns=doc.resolve_names()
  natives=[]
  for k,v in ns.items():
   if re.fullmatch(r'native-\d+',k) and v.get('page',-2)+1 in pages:natives.append(int(k[7:]))
  limited=[m for m in matches if any(str(v) in Path(m['file']).name for v in natives)]
  if limited:matches=limited
 if not matches:FLAGS.append((n,l,word,'source locator needs manual completion'))
 text=f'The current source word {word} is retained. The source-reference extraction yields '+repr(source)+', while the final extraction yields '+repr(part)+f' ({count} occurrence'+('s' if count!=1 else '')+'). '
 if kind=='table label':text+='These are line-broken labels within the same source table cells; row/column extraction may interleave adjacent numeric cells. Concatenating only the recorded word fragments yields the identical source spelling.'
 elif kind=='source-notice link label':text+='The visible source-notice word/label is identical; line-end hyphenation and the selected-source lexicon produce the listed split/join. URL targets are nonprinting and are not compared as prose.'
 else:text+='The reported pieces concatenate to the identical source spelling; line-end/page-end hyphenation or intervening formula/footnote flow accounts for the extraction boundary. Exact ordered body TeX is preserved.'
 add(n,l,kind,text,delta(source,part,count),source_word=word,source_current_occurrences=matches,extraction_locations=loc)

for n in range(1,17):
 diag=json.loads((ROOT/f'_hexagon_VI_words/VI.{n}/part_diagnostic.json').read_text());OUT[f'VI.{n}']={l:{'PDF_SHA256':r['PDF_SHA256'],'groups':[],'findings':[],'unexplained_residuals':[]} for l,r in diag.items()}

# All observed nonnumeric prose boundaries, with exact signed counter effects.
P=[
(1,'english','Göttingen',['Göttingen'],['Göt','tingen'],1,'table label'),
(1,'german','Göttinger',['Göttinger'],['Göt','tinger'],1,'table label'),
(1,'german','vorkommen',['vorkom','men'],['vorkommen'],1,'word break'),
(1,'german','Historischer',['Histori','scher'],['Historischer'],1,'source-notice link label'),
(2,'original','10zolligen',['10zol','ligen'],['10zolligen'],1,'word break'),
(2,'original','Differentiale',['Dif','ferentiale'],['Differentiale'],1,'word break'),
(3,'original','Bewegung',['Bewe','gung'],['Bewegung'],3,'table label'),
(3,'original','Unterschied',['Unter','schied'],['Unterschied'],2,'table label'),
(3,'german','Unterschied',['Unterschied'],['Unter','schied'],1,'table label'),
(3,'german','Maskelyne',['Mas','kelyne'],['Maskelyne'],1,'table label'),
(4,'original','multiplicirt',['multipli','cirt'],['multiplicirt'],1,'word break'),
(4,'german','Magazine',['Maga','zine'],['Magazine'],1,'source-notice link label'),
(4,'german','Braunschweigische',['Braunschweigi','sche'],['Braunschweigische'],1,'source-notice link label'),
(5,'original','Abstandes',['Ab','standes'],['Abstan','des'],1,'table label'),
(5,'original','nördliche',['nörd','liche'],['nördliche'],1,'table label'),
(5,'german','Jahrbuchdruck',['Jahr','buchdruck'],['Jahrbuchdruck'],1,'source-notice link label'),
(5,'german','derselben',['dersel','ben'],['derselben'],1,'word break'),
(6,'original','Abweichung',['Abweichung'],['Abwei','chung'],1,'table label'),
(6,'german','Deklination',['Dekli','nation'],['Deklination'],1,'table label'),
(6,'german','Werke',['Wer','ke'],['Werke'],1,'source-notice link label'),
(8,'german','University',['Uni','versity'],['University'],1,'source-notice link label'),
(10,'original','12zolligen',['12zol','ligen'],['12zolligen'],1,'word break'),
(10,'original','Elemente',['Ele','mente'],['Elemente'],1,'word break'),
(10,'english','Goldschmidt',['Gold','schmidt'],['Goldschmidt'],1,'word break'),
(10,'german','Werke',['Wer','ke'],['Werke'],3,'source-notice link label'),
(12,'english','closing',['clos','ing'],['closing'],1,'source-notice link label'),
(12,'german','Koordinatentabelle',['Koordinatentabelle'],['Koordina','tentabelle'],1,'source-notice link label'),
(13,'german','Tatsächlich',['Tatsäch','lich'],['Tatsächlich'],1,'word break'),
(14,'english','Earlier',['Ear','lier'],['Earlier'],1,'source-notice link label'),
(14,'english','Precession',['Pre','cession'],['Precession'],1,'source-notice link label'),
(14,'german','Einlinsenmikrometer',['Einlinsenmikrome','ter'],['Einlinsenmikrometer'],1,'source-notice link label'),
(14,'german','Teleskopvergleich',['Teleskopvergleich'],['Tele','skopvergleich'],1,'source-notice link label'),
(15,'english','Copperplate',['Copperplate'],['Copper','plate'],1,'source-notice link label'),
(16,'original','vollständigen',['voll','ständigen'],['vollständigen'],1,'word break'),
(16,'original','neuerlich',['neuer','lich'],['neuerlich'],1,'word break'),
(16,'german','Korrekturrechnung',['Korrekturrechnung'],['Korrek','turrechnung'],1,'word break'),
(16,'german','Kollimationsfehler',['Kol','limationsfehler'],['Kollimationsfehler'],1,'word break')]
for row in P:prose(*row)

# Engine glyph mappings and positioned or rotated mathematical/diagram text.
for l in w.BASES:
 add(1,l,'brace glyph aliases',r'One visible brace pair in the Easter century rule for \(M,N\) extracts as n/o from the final math-extension font; the source-reference delimiters map to nonword characters. No variables are added.',{'n':1,'o':1})
 add(2,l,'brace glyph aliases',r'Two source brace pairs enclose the stacked \(0,180^{0}\) and sign alternatives for \(x\). The final font maps one more pair to n/o word aliases than the reference. All delimiters are visibly present.',{'n':1,'o':1})
 add(14,l,'integral glyph alias',r'The Laplace integral sign \(\int\) extracts as R from the final math-extension font and as a nonword integral glyph from the source reference; the printed integral and factors remain intact.',{'R':1})
add(1,'german','baseline mathematical product',r'The baseline product \(M\rho\) is intact; the final extraction joins its adjacent factors into one token, while the reference separates them.',{'Mρ':1,'M':-1,'ρ':-1})
add(11,'original','rotated diagram label','The single literal Spiegel label in the source rotatebox at 45 degrees is complete in both actual views. The final extraction groups its middle letters as ieg; the reference separates i and eg. Other Sp/el fragments are unchanged.',{'ieg':1,'i':-1,'eg':-1})
add(11,'german','rotated diagram label','The single literal Spiegel label in the source rotatebox at 45 degrees is complete in both actual views. The final extraction splits the reference el fragment into e and l; other label fragments are unchanged.',{'e':1,'l':1,'el':-1})

# Sixty coefficient/differential-factor concatenations in the ten original Pallas rows.
d=json.loads((ROOT/'_hexagon_VI_words/VI.1/part_diagnostic.json').read_text())['original'];vector=collections.Counter();mapping=[]
for token,count in d['part_only'].items():
 m=re.fullmatch(r'(\d+)(d)(L|7|Π|φ|i)?',token)
 if not m:continue
 pieces=[x for x in m.groups() if x];mapping.append({'part_token':token,'source_tokens':pieces,'occurrences':count});vector.update(delta(pieces,[token],count))
assert len(mapping)==60 and sum(vector.values())==-110
add(1,'original','ten differential rows',r'All ten source differential equations (five oppositions, two equations each) remain intact. The final PDF joins each coefficient with its adjacent differential factor; the reference separates them. The 60 exact concatenations below account for a net 110 fewer regex words. The source mean-motion glyph \(7\), Latin factors and Greek \(\Pi,\varphi\) are preserved distinctly.',clean(vector),exact_concatenations=mapping)

HEADINGS={'original': [('theoretica',['t','h','eo','re','t','i','ca']),('practica',['p','ra','c','t','i','ca'])], 'english':[('Theoretical',['T','h','eo','re','t','i','ca','l']),('Practical',['P','ra','c','t','i','ca','l'])], 'german':[('Theoretische',['T','heore','t','i','s','c','h','e']),('praktische',['p','ra','k','t','is','c','h','e'])]}
for l,cases in HEADINGS.items():
 for word,pieces in cases:
  add(13,l,'letterspaced work-title words',f'The current source title word {word} is unchanged. XeLaTeX LetterSpace=10 splits the reference extraction into {pieces!r}; the supplied pdfLaTeX lsstyle equivalent extracts the final complete word. Exact style conversion and ordered printed letters are preserved.',delta(pieces,[word]),source_current_occurrences=source_candidates(13,l,word,pieces),extraction_locations=candidates(13,l,pieces,[word]))

# Remaining numeric counter classes are exact stacked-fraction joins/splits.
for n in range(1,17):
 diag=json.loads((ROOT/f'_hexagon_VI_words/VI.{n}/part_diagnostic.json').read_text())
 for l,r in diag.items():
  rem=collections.Counter(r['part_only']);rem.subtract(r['source_only'])
  for g in OUT[f'VI.{n}'][l]['groups']:
   rem.subtract(g['part_minus_source_tokens'])
  rem=collections.Counter(clean(rem));examples=w.fraction_examples(ROOT,n,l);numeric=collections.Counter();classes=[]
  for token,count in rem.items():
   if re.fullmatch(r'[1-9][1-9]',token):
    effect=delta(list(token),[token],count);numeric.update(effect)
    pins=examples.get(token,[])
    if not pins:FLAGS.append((n,l,token,'no same-order literal fraction source example'))
    classes.append({'numerator':token[0],'denominator':token[1],'net_joined_occurrences_final_minus_reference':count,'source_examples':pins[:3]})
  if clean(numeric)!=clean(rem):FLAGS.append((n,l,'remaining',clean(rem),'numeric accounted',clean(numeric)))
  if numeric:
   add(n,l,'stacked numeric fractions',r'The listed source fractions retain their numerators, denominators and bars. PDF extraction joins or separates the vertically stacked digit pair, changing regex word counts. A positive signed occurrence count means the final extraction has that many more joined numerator-denominator tokens; a negative count means the reference has more. This is a net class balance, not a count of all physical occurrences. Exact source fraction examples are listed for every class.',clean(numeric),fraction_classes=classes)
  total=collections.Counter()
  for g in OUT[f'VI.{n}'][l]['groups']:total.update(g['part_minus_source_tokens'])
  actual=collections.Counter(r['part_only']);actual.subtract(r['source_only'])
  assert clean(total)==clean(actual),(n,l,clean(total),clean(actual))
Path('_hexagon_VI_words/resolutions_working.json').write_text(json.dumps(OUT,ensure_ascii=False,indent=2)+'\n')
Path('_hexagon_VI_words/resolution_flags.json').write_text(json.dumps(FLAGS,ensure_ascii=False,indent=2)+'\n')
print('All48 exact counter balances generated. Remaining source-locator flags:',FLAGS)

# Bind the substantive actual-view records without duplicating complete review ledgers.
def receipt(path):
 p=ROOT/path
 if not p.exists():return None
 x=json.loads(p.read_text());return {'path':path,'SHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'data':x}
def digest_record(r,**extra):return {'record':r['path'],'SHA256':r['SHA256'],**extra}
def compact_actual(v):
 return {k:v[k] for k in ('page','pdf_page','PDF_page','what_was_seen','render_sha256','PNG_sha256','dpi','image_SHA256','clip','matrix') if k in v}
def page(v):return v.get('page',v.get('pdf_page',v.get('PDF_page')))
PENDING=[]
for n in range(1,17):
 paths=[f'out/hexagon/VI_evidence/VI{n}_root_actual_contexts.json',f'out/hexagon/VI_evidence/VI{n}_vi_german_actual_contexts.json',f'out/hexagon/VI_evidence/VI{n}_vi_english_actual_contexts.json',f'out/hexagon/VI.{n}/ACTUAL_REVIEW_RESTORE.json']
 records=[r for p in paths if (r:=receipt(p))]
 for r in records:
  x=r['data'];identity=x.get('PDF_SHA256',x.get('PDF_sha256'))
  if identity!=OUT[f'VI.{n}']['original']['PDF_SHA256']:continue
  views=x.get('contexts',x.get('actual_full_pages',x.get('views',[])))
  diag=json.loads((ROOT/f'_hexagon_VI_words/VI.{n}/part_diagnostic.json').read_text())
  for l,rr in OUT[f'VI.{n}'].items():
   low,high=diag[l]['body_PDF_pages'];local=[v for v in views if low<=page(v)<=high]
   math=[v for v in local if re.search(r'fraction|numerator|denominator|half|quarter|tfrac|dfrac|rational|stacked',v.get('what_was_seen',''),re.I)]
   if local:rr['findings'].append(digest_record(r,reviewer=x.get('reviewer',x.get('worker')),scope='Actual final-PDF observations by the named reviewer; this word-comparison worker does not claim additional page views.',representative_mathematical_contexts=[compact_actual(v) for v in math[:3]]))
   for g in rr['groups']:
    if g['kind']=='stacked numeric fractions' and math:g['actual_representative_views']=digest_record(r,pages=[page(v) for v in math[:3]])
    if n==1 and g['kind']=='ten differential rows':g['actual_final_reading']=digest_record(r,contexts=[compact_actual(v) for v in local if page(v)==30])
    if n==1 and g['kind']=='baseline mathematical product':g['actual_final_reading']=digest_record(r,contexts=[compact_actual(v) for v in local if page(v)==204])
    if n==1 and g['kind']=='brace glyph aliases':g['actual_final_reading']=digest_record(r,contexts=[compact_actual(v) for v in local if page(v) in (89,168,249)])
    if n==13 and g['kind']=='letterspaced work-title words':g['actual_final_reading']=digest_record(r,contexts=[compact_actual(v) for v in local if page(v) in (44,113,178)])
# Specific glyph and diagram findings carry the precise source and region mapping.
for n,filename,kind in [(2,'vi_german_VI2_extraction_findings.json','brace glyph aliases'),(14,'vi_german_VI14_extraction_findings.json','integral glyph alias'),(11,'VI11_spiegel_aliases.json','rotated diagram label')]:
 r=receipt('out/hexagon/VI_evidence/'+filename)
 if not r:PENDING.append((n,filename));continue
 x=r['data'];identity=x.get('PDF_SHA256',x.get('PDF_sha256',x.get('final_render_carry',{}).get('final_PDF_sha256')))
 if identity!=OUT[f'VI.{n}']['original']['PDF_SHA256']:
  PENDING.append((n,filename,'await final PDF binding'));continue
 for l,rr in OUT[f'VI.{n}'].items():
  for g in rr['groups']:
   if g['kind']!=kind:continue
   if n==2:items=[b for b in x.get('bands',[]) if b['language']==l];details={'finding':x.get('finding'),'regions':items}
   elif n==14:
    details={'historical_actually_viewed_PDF_SHA256':x['actually_viewed_PDF_sha256'],'finding':x['extraction_class'],
      'actually_viewed_regions':[b for b in x['actual_bounded_views'] if b['language']==l],
      'final_render_carry':{'PDF_SHA256':identity,'method':x['final_render_carry']['method'],'contexts':[b for b in x['final_render_carry']['contexts'] if b['language']==l]}}
   else:details={'findings':[b for b in x['findings'] if b['edition']==l]}
   g['actual_final_reading']=digest_record(r,**details)
# Only exceptional glyph/diagram/title classes require their specific final view at this stage.
for part,langs in OUT.items():
 for l,rr in langs.items():
  for g in rr['groups']:
   if g['kind'] in ('brace glyph aliases','integral glyph alias','rotated diagram label','ten differential rows','baseline mathematical product','letterspaced work-title words') and not g.get('actual_final_reading'):
    PENDING.append((part,l,g['kind']))
Path('_hexagon_VI_words/resolutions_working.json').write_text(json.dumps(OUT,ensure_ascii=False,indent=2)+'\n')
print('Specific actual-view bindings still pending:',PENDING)

# Whole/source-reference bridge: exact source-pinned findings from the named readers.
bridge=json.loads((ROOT/'_hexagon_VI_coverage/whole_reference_diagnostic.json').read_text())
en_de=receipt('out/hexagon/VI_evidence/en_de_bridge_findings.json')
original_prose=receipt('out/hexagon/VI_evidence/vi_german_original_prose_bridge.json')
original_math=receipt('out/hexagon/VI_evidence/root_bridge_findings.json')
whole_reference={}
for l in ['english','german']:
 rr=dict(en_de['data']['whole_reference'][l]);rr['findings']=[digest_record(en_de,scope=en_de['data']['scope'],actual_regions_opened=en_de['data']['actual_regions_opened'])];whole_reference[l]=rr
og=[]
for row in original_prose['data']['rows']:
 if row['class']=='angekommen-schliessen':continue
 source=row['source']
 og.append({'id':row['class'],'reason':row['finding']+' Both actual PDF layouts retain the same source spelling. The whole-source and selected-source lexicons produce the reported line-end split/join; no prose is added or omitted.',
  'reference_minus_whole_tokens':{k:-v for k,v in row['signed_counter_whole_minus_reference_raw_before'].items()},
  'source_locator':{k:v for k,v in source.items() if k!='exact_TeX_lines'},'actual_evidence':digest_record(original_prose,case=row['class'])})
math=original_math['data']['remaining_bridge_class']
og.append({'id':'original_delimiter_and_integral_glyph_aliases','reason':math['reason'],'reference_minus_whole_tokens':math['reference_minus_whole_tokens'],
 'actual_evidence':digest_record(original_math,cases=math['evidence_cases'])})
whole_reference['original']={'whole_PDF_SHA256':bridge['original']['whole_PDF_SHA256'],'groups':og,'findings':[digest_record(original_prose,scope=original_prose['data']['scope']),digest_record(original_math,scope=original_math['data']['scope'])],'unexplained_residuals':[]}
for l,rr in whole_reference.items():
 expected=collections.Counter()
 for g in rr['groups']:expected.update(g['reference_minus_whole_tokens'])
 actual=collections.Counter(bridge[l]['references_only']);actual.subtract(bridge[l]['whole_only'])
 assert clean(expected)==clean(actual),(l,'whole/reference evidence residual',clean(expected),clean(actual))
 assert rr['whole_PDF_SHA256']==bridge[l]['whole_PDF_SHA256'],(l,'bridge receipt needs current PDF binding')
OUT['whole_reference']=whole_reference
Path('_hexagon_VI_words/resolutions_working.json').write_text(json.dumps(OUT,ensure_ascii=False,indent=2)+'\n')
print('Whole/reference exact signed counter balances integrated.')
