import json,re,collections,hashlib,sys,xml.etree.ElementTree as ET,subprocess
from pathlib import Path
sys.path.insert(0,'out/scripts');import c4_hexagon_IV_words as v
root=Path.cwd();src=Path('out/repo/translations/volume_IV/english/sections/witwen_IV_H.tex');lines=src.read_text().splitlines();pdf=Path('out/hexagon/IV.3/IV.3.pdf')
source_rows=[];native=None
for n,line in enumerate(lines,1):
 m=re.search(r'\\SourceLeaf\{(175|176|177)\}',line)
 if m:native=int(m[1])
 if not native or '&' not in line:continue
 if re.match(r'^\d+&',line):
  cells=line.split('&');candidates=[]
  for i,left in enumerate(cells):
   lt=v.w.WORD.findall(v.normalized(left))
   if not lt:continue
   for j in range(i+1,len(cells)):
    rt=v.w.WORD.findall(v.normalized(cells[j]))
    if rt:
     candidates.append((lt[-1]+rt[0],[lt[-1],rt[0]],i+1,j+1,left,cells[j]));break
  source_rows.extend({'joined_token':t,'source_tokens':pieces,'native_leaf':native,'source_line':n,'member':cells[0],'source_columns':[i,j],'source_cells':[a,b]} for t,pieces,i,j,a,b in candidates)
 elif line.startswith(r'\shortstack{Member'):
  source_rows.append({'joined_token':'WidowOrphan','source_tokens':['Widow','Orphan'],'native_leaf':native,'source_line':n,'member':'header','source_columns':[6,7],'source_cells':['Widow','Orphan']})
 elif line.startswith('&&&&Y. M.'):
  source_rows.append({'joined_token':'PContrib','source_tokens':['P','Contrib'],'native_leaf':native,'source_line':n,'member':'subheader','source_columns':[11,12],'source_cells':['Orph.P','Contrib.']})
  source_rows.append({'joined_token':'POrph','source_tokens':['P','Orph'],'native_leaf':native,'source_line':n,'member':'subheader','source_columns':[10,11],'source_cells':['Wid.P','Orph.P']})
  source_rows.append({'joined_token':'POrph','source_tokens':['P','Orph'],'native_leaf':native,'source_line':n,'member':'subheader','source_columns':[13,14],'source_cells':['Wid.P','Orph.P']})
row=json.loads(Path('_hexagon_IV_words/IV.3/part_diagnostic.json').read_text())['english'];wanted={t:c for t,c in row['part_only'].items() if len(t)>2 or re.search(r'[A-Za-z]',t)}
raw=subprocess.check_output(['pdftotext','-enc','UTF-8','-bbox','-f','130','-l','132',str(pdf),'-']);tree=ET.fromstring(raw);records=[]
for page,native in zip(tree.iter('{http://www.w3.org/1999/xhtml}page'),[175,176,177]):
 pn=native-45
 for word in page.iter('{http://www.w3.org/1999/xhtml}word'):
  text=v.normalized(word.text or '')
  for token in v.w.WORD.findall(text):
   if token not in wanted:continue
   candidates=[r for r in source_rows if r['joined_token']==token and r['native_leaf']==native]
   assert candidates,(pn,token,text)
   assert len(set(tuple(r['source_tokens']) for r in candidates))==1,(token,candidates)
   # POrph occurs twice across the same row: x location distinguishes the two column pairs.
   if len(candidates)>1 and token=='POrph':candidates=[candidates[0 if float(word.attrib['xMin'])<350 else 1]]
   assert len(candidates)==1,(pn,token,candidates)
   records.append({**candidates[0],'PDF_page':pn,'final_word_text':text,'final_word_bbox':[float(word.attrib[k]) for k in ['xMin','yMin','xMax','yMax']]})
observed=collections.Counter(r['joined_token'] for r in records);assert observed==wanted,(observed-wanted,collections.Counter(wanted)-observed)
effect=collections.Counter()
for r in records:
 effect[r['joined_token']]+=1
 for t in r['source_tokens']:effect[t]-=1
remain=collections.Counter(row['part_only']);remain.subtract(row['source_only']);remain.subtract(effect)
print('JOIN OCCURRENCES',len(records),'NET',sum(effect.values()),'REMAIN',v.clean(remain))
result={'part':'IV.3','language':'english','kind':'Exact source-cell and PDF-word-box comparison; no new image-reading claim','source':str(src),'source_SHA256':v.sha(src),'final_PDF':str(pdf),'final_PDF_SHA256':v.sha(pdf),'final_table_pages':[130,131,132],'native_leaves':[175,176,177],'method':'Each longer unmatched final token is split only at the exact adjacent current-source table-cell boundary. Final PDF word-box positions are retained. Empty cells and punctuation remain in source_cells. Repeated POrph headings are distinguished by column position. Every wanted occurrence is accounted for exactly.','join_occurrences':len(records),'part_minus_source_tokens':v.clean(effect),'records':records,'remaining_part_minus_source_tokens':v.clean(remain)}
out=Path('out/hexagon/IV_evidence/IV3_english_table_token_joins.json');out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(out,v.sha(out))
