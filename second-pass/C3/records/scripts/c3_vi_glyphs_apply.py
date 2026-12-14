#!/usr/bin/env python3
"""Bounded VI glyph map from the actual G031 native/font readings.

This changes only the inventoried glyph sites and their explicit definitions.
The ordinary math beta binding and all prime/raised tokens are preserved.
"""
import argparse,collections,csv,hashlib,json,re
from pathlib import Path
from c3_records import ROOT,OUT,active_path,append_tsv,event
from c3_vi_glyph_inventory import inventory as glyph_inventory
from c3_vi_notation import inventory as notation_inventory

CASE=OUT/'knowledge/CHEATSHEET/cases/G031'
ASTRO={'☊':'AscendingNode','☋':'DescendingNode','☍':'Opposition','☽':'MoonLeft','☿':'Mercury','♁':'Earth','♃':'Jupiter','♉':'Taurus','♍':'Virgo','♒':'Aquarius','⚳':'Ceres','⚴':'Pallas','⚵':'Juno'}
ROW={'β':'N101','ϐ':'N102','☊':'N314','☋':'N315','☍':'N317','☽':'N301','☿':'N304','♁':'N303','♃':'N307','♉':'N319','♍':'N320','♒':'N321','⚳':'N310','⚴':'N311','⚵':'N312'}
PRIMARY={'β':'P0329','ϐ':'P0400','☊':'P0417','☋':'P0424','☍':'P0430','☽':'P0436','☿':'P0442','♁':'P0454','♃':'P0463','♉':'P0478','♍':'P0481','♒':'P0484','⚳':'P0489','⚴':'P0498','⚵':'P0508'}
ALIAS={r'\ApproxBeta':r'\beta',r'\ObservedBeta':r'\varbeta',r'\EarthSymbol':r'\Earth',r'\CeresSymbol':r'\Ceres',r'\PallasSymbol':r'\Pallas',r'\JupiterSymbol':r'\Jupiter',r'\MercurySymbol':r'\Mercury',r'\JunoSymbol':r'\Juno',r'\SeebergMoon':r'\MoonLeft'}

def sha(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()
def canonical(r):
 c=r['literal glyph payload'][0]
 if c=='β' or (c=='ϐ' and r['source leaf']==109): return r'\beta'
 if c=='ϐ': return r'\varbeta'
 if c=='⚳' and r['source leaf']==338: return r'\CeresReversed'
 return '\\'+ASTRO[c] if c in ASTRO else r['token']

def raw_formula(row,files):
 t=files[row['file']];s,e=row['start'],row['end'];m=row['math span']
 if m and '\n' not in m and m.startswith('$') and m.endswith('$'):
  a=t.rfind(m,0,s+len(m)); assert a>=0 and a<=s<a+len(m)
  raw=m[1:-1];p=s-a-1
 else:
  a=t.rfind('\n',0,s)+1;b=t.find('\n',e);b=len(t)if b<0 else b
  raw=t[a:b].strip(); trim=len(t[a:b])-len(t[a:b].lstrip());p=s-a-trim
  assert raw.startswith('&'),raw
  raw=raw[1:];p-=1
  if raw.endswith('\\\\'):raw=raw[:-2]
 # The projection explicitly erases only horizontal glue commands and spaces.
 tokens=[]; glyph_index=0; target_index=None
 for m in re.finditer(r'\\[A-Za-z]+|\\.|[^\s]',raw):
  tok=m.group()
  if tok in (r'\quad',r'\;',r'\,',r'\ '): continue
  if m.start()==p: target_index=len(tokens)
  tokens.append(tok)
 assert target_index is not None,(row,raw,p)
 return raw,tuple(tokens),target_index

def counterpart_map(data,files):
 result=[]
 grouped={ed:collections.defaultdict(list)for ed in data}
 for ed,d in data.items():
  for r in d['emitting locations']:grouped[ed][r['source leaf']].append(r)
 for leaf,original in grouped['original'].items():
  for ed in ['english','german']:
   target=grouped[ed][leaf];assert len(original)==len(target),(ed,leaf,len(original),len(target))
   if leaf not in (233,234):
    pairs=list(zip(original,target));assert [x['literal glyph payload']for x in original]==[x['literal glyph payload']for x in target],(ed,leaf)
    for ordinal,(a,b)in enumerate(pairs,1):
     assert canonical(a)==canonical(b)
     result.append({'edition':ed,'source leaf':leaf,'original ordinal':ordinal,'target ordinal':ordinal,'original file':a['file'],'original range':[a['start'],a['end']],'target file':b['file'],'target range':[b['start'],b['end']],'payload':a['literal glyph payload'],'new canonical atom':canonical(a),'map':'ordered per-leaf emitting-glyph sequence'})
   else:
    queues=collections.defaultdict(list)
    for j,b in enumerate(target,1):
     raw,tokens,k=raw_formula(b,files[ed]);queues[(tokens,k)].append((j,b,raw))
    for i,a in enumerate(original,1):
     ar,at,k=raw_formula(a,files['original']);assert queues[(at,k)],(ed,leaf,ar,k)
     j,b,br=queues[(at,k)].pop(0);assert a['literal glyph payload']==b['literal glyph payload'];assert canonical(a)==canonical(b)
     result.append({'edition':ed,'source leaf':leaf,'original ordinal':i,'target ordinal':j,'original file':a['file'],'original range':[a['start'],a['end']],'target file':b['file'],'target range':[b['start'],b['end']],'payload':a['literal glyph payload'],'new canonical atom':canonical(a),'map':'exact formula atom sequence and position; row-major/column-major cell permutation','original raw formula':ar,'target raw formula':br,'shared atom sequence':list(at),'glyph atom index':k})
    assert all(not q for q in queues.values())
 return result

def build():
 data={e:glyph_inventory(e)for e in ['original','english','german']}
 files={e:notation_inventory(e)[0]for e in data}
 mapping=counterpart_map(data,files)
 changes=[];manifest=[]
 for ed,d in data.items():
  modifications=collections.defaultdict(list)
  def add(path,s,e,new,kind,payload,page,place,extra=None):
   old=files[ed][path][s:e]
   if old==new:return
   item={'edition':ed,'file':path,'start':s,'end':e,'line':files[ed][path].count('\n',0,s)+1,'source leaf':page,'before':old,'after':new,'kind':kind,'payload':payload,'place':place}
   if extra:item.update(extra)
   modifications[path].append(item)
  for r in d['emitting locations']:
   c=r['literal glyph payload'][0]
   if c not in ROW:continue # Exact textual Greek quotation is preserved.
   new=canonical(r);s,e=r['start'],r['end'];t=files[ed][r['file']]
   if r['scope']=='literal':
    a=t.rfind('{',max(0,s-40),s);assert a>=0
    prefix=t[a:s];assert prefix in ('{\\AstroSymbols ','{\\mdseries\\AstroSymbols '),prefix
    assert t[e]=='}';e+=1;s=a
    if t[max(0,a-5):a]==r'\text':s=a-5
    else:
     assert r['math span'] is None,(r,prefix)
     new=r'\('+new+r'\)'
   kind='glyph correction'if(c=='ϐ'and r['source leaf']==109)or(c=='⚳'and r['source leaf']==338)else'notation'
   add(r['file'],s,e,new,kind,c,r['source leaf'],PRIMARY[c],{'original emitting range':[r['start'],r['end']],'math span':r['math span']})
  for dfn in d['glyph definitions']:
   c=dfn['literal glyphs'][0];macro=dfn['macro']
   if macro in ALIAS:new=r'\newcommand{'+macro+'}{'+ALIAS[macro]+'}'
   else:
    assert macro in (r'\AscendingNode',r'\DescendingNode'),macro
    new=r'\newcommand{'+macro+r'}{\mathord{\text{\mdseries\AstroSymbols\symbol{"'+f'{ord(c):04X}'+r'}}}}'
   add(dfn['file'],dfn['start'],dfn['end'],new,'notation definition',c,None,PRIMARY[c])
  common=next(path for path in files[ed]if path.endswith('/common.tex'))
  t=files[ed][common]
  for font,newfont,c in [('AstroSymbols','DejaVuSans.ttf','☊'),('LatitudeSymbols','FreeSerif','β')]:
   matches=list(re.finditer(r'\\newfontfamily\\'+font+r'\{[^{}]+\}',t));assert len(matches)==1
   m=matches[0];add(common,m.start(),m.end(),'\\newfontfamily\\'+font+'{'+newfont+'}','font binding',c,None,PRIMARY[c])
  nl='\r\n'if'\r\n'in t else'\n'
  lines=[r'% C3 G031: glyph identities read on the native pages; free vector fonts.',r'\newcommand{\varbeta}{\mathord{\text{\mdseries\LatitudeSymbols\symbol{"03D0}}}}']
  for c,name in ASTRO.items():
   if name in ('AscendingNode','DescendingNode'):continue
   lines.append('\\newcommand{\\'+name+r'}{\mathord{\text{\mdseries\AstroSymbols\symbol{"'+f'{ord(c):04X}'+r'}}}}')
  lines += [r'\newcommand{\CeresReversed}{\mathord{\text{\mdseries\AstroSymbols\reflectbox{\symbol{"26B3}}}}}',r'\newcommand{\SourceUncertain}[2]{#1}']
  for name in ['varbeta','CeresReversed','SourceUncertain']+[n for n in ASTRO.values()if n not in ['AscendingNode','DescendingNode']]:
   assert not re.search(r'\\(?:newcommand|renewcommand|providecommand)\{\\'+name+r'\}',t),name
  add(common,len(t),len(t),nl+nl.join(lines)+nl,'canonical glyph and uncertainty definitions','ϐ',None,PRIMARY['ϐ'])
  for path,edits in modifications.items():
   edits.sort(key=lambda e:(e['start'],e['end']))
   assert all(a['end']<=b['start']for a,b in zip(edits,edits[1:])),path
   old=files[ed][path];assert active_path(path).read_bytes().decode('utf-8')==old,path
   new=old
   for e in reversed(edits):new=new[:e['start']]+e['after']+new[e['end']:]
   # Exact inverse at transported offsets certifies every unaffected byte.
   delta=0
   for e in edits:e['new start']=e['start']+delta;e['new end']=e['new start']+len(e['after']);delta+=len(e['after'])-len(e['before'])
   inverse=new
   for e in reversed(edits):
    assert inverse[e['new start']:e['new end']]==e['after'];inverse=inverse[:e['new start']]+e['before']+inverse[e['new end']:]
   assert inverse==old
   # Direct existing ordinary-beta tokens outside the inventoried replacements retain the binding and original bytes.
   before_beta=[m.start()for m in re.finditer(r'\\beta(?![A-Za-z])',old)]
   assert not any(e['start']<=p<e['end']for p in before_beta for e in edits)
   manifest.append({'edition':ed,'file':path,'before SHA-256':sha(old),'after SHA-256':sha(new),'before bytes':len(old.encode()),'after bytes':len(new.encode()),'changes':len(edits),'inverse exact':True,'new source':new})
   changes.extend(edits)
 return data,mapping,changes,manifest

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
 data,mapping,changes,manifest=build()
 counts={ed:dict(collections.Counter(e['payload']for e in changes if e['edition']==ed and e['kind']in('notation','glyph correction')))for ed in data}
 summary={'worker':'vi_glyphs','native reading scope':'G031/actual_native_views.json; section form decisions, with sixteen occurrence-level betas on109 and thirteen reflected Ceres forms on338','second reader':'root: actual form witnesses, complete109 scope,338 halves and both font specimens','body changed counts':counts,'changes':changes,'files':[{k:v for k,v in m.items()if k!='new source'}for m in manifest],'counterpart map':mapping,'textual Greek':'The exact 31 Unicode letters and apostrophe in the source quotation remain unchanged; LatitudeSymbols now names FreeSerif.','ordinary beta binding':'The existing math beta definition is unchanged. All pre-existing direct beta tokens remain outside every edited span.'}
 out=CASE/('glyph_applied_receipt.json'if args.apply else'glyph_plan.json');assert not out.exists(),out
 if args.apply:
  # Read every preimage again immediately before this bounded write phase.
  for m in manifest:assert sha(active_path(m['file']).read_bytes().decode())==m['before SHA-256']
  for m in manifest:
   p=OUT/'repo'/m['file'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(m['new source'].encode('utf-8'));assert hashlib.sha256(p.read_bytes()).hexdigest()==m['after SHA-256']
  for ed,table in [('original','CHANGES_ORIGINAL.tsv'),('english','CHANGES_EN.tsv'),('german','CHANGES_DE.tsv')]:
   rows=[]
   for e in changes:
    if e['edition']!=ed:continue
    why='G031 actual native section reading and exact canonical glyph map. '+('Scan109 has the descending-stem beta at this one of sixteen counted positions.'if e['payload']=='ϐ'and e['source leaf']==109 else 'Scan338 has the reflected Ceres contour at this one of thirteen counted positions.'if e['payload']=='⚳'and e['source leaf']==338 else 'The native contour is represented by the one canonical macro; the selected free vector font and actual specimen are recorded in G031.')
    row={'volume':'VI','scan page':str(e['source leaf']or''),'file':e['file'],'line':str(e['line']),'before':e['before'],'after':e['after'],'kind':e['kind'],'what the scan shows'if ed=='original'else'why':why,'place':e['place']};rows.append(row)
   append_tsv(table,rows)
  existing={r['path']for r in csv.DictReader((OUT/'CHANGED_FILES.tsv').open(),delimiter='\t')}
  for m in manifest:
   if m['file']not in existing:append_tsv('CHANGED_FILES.tsv',{'path':m['file'],'new or changed':'changed','why':'C3 VI G031 native glyph standard, scoped beta/reflected-Ceres corrections and free font bindings'});existing.add(m['file'])
  event('C3-VI-G031-GLYPH-MAP','vi_glyphs','Applied the exact G031 canonical glyph mapping in all three editions. Native occurrence-level corrections are sixteen ordinary betas on109 and thirteen reflected Ceres signs on338 per edition. Existing ordinary-beta binding and all unedited source bytes are preserved; the exact inverse and counterpart map are in glyph_applied_receipt.json.','computation or formal certificate')
 out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'applied':args.apply,'files':len(manifest),'physical changes':len(changes),'body counts':counts,'mapped counterparts':len(mapping)},ensure_ascii=False))

if __name__=='__main__':main()
