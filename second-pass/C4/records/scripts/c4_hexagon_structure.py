#!/usr/bin/env python3
"""Bounded final Hexagon navigation/font/supplied-asset checks; update BUILD.json."""
import argparse,csv,datetime,hashlib,json,re,subprocess
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[2]
FONT_SUFFIXES={'.pfb','.pfa','.ttf','.otf','.ttc','.woff','.woff2','.afm','.tfm','.vf'}
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def check(part):
 folder=ROOT/'out/hexagon'/part;pdf=folder/(part+'.pdf');doc=fitz.open(pdf)
 main=(folder/'upload/main.tex').read_text();names=doc.resolve_names()
 navigation_pages={1}|set(range(2,names['deposit-about']['page']+1))
 allowed={'part-orig','part-en','part-de'}
 for line in main.splitlines():
  if line.startswith(r'\DepositEntry{'):allowed.add(re.search(r'\{([^{}]+)\}$',line).group(1))
 failures=[];nav=[];links=0
 for i,page in enumerate(doc):
  rows=page.get_links();annotation_count=sum(typ==fitz.PDF_ANNOT_LINK for _,typ,*_ in page.annot_xrefs())
  if annotation_count!=len(rows):failures.append(f'page {i+1}: unenumerated link annotation')
  for link in rows:
   links+=1;target=link.get('nameddest');obj=doc.xref_object(link['xref'])
   if link['kind'] not in (fitz.LINK_GOTO,fitz.LINK_NAMED) or '/S /GoTo' not in obj:failures.append(f'page {i+1}: noninternal action {link}')
   if not target or target not in allowed or target not in names:failures.append(f'page {i+1}: nonnavigation/unresolved target {target}')
   elif not 0<=names[target]['page']<len(doc):failures.append(f'page {i+1}: out-of-range target {target}')
   if i+1 not in navigation_pages:failures.append(f'page {i+1}: link outside title/Contents navigation')
  if rows:nav.append({'PDF_page':i+1,'annotations':len(rows),'destinations':sorted({x.get('nameddest','') for x in rows})})
 bad_names=[n for n,v in names.items() if not isinstance(v.get('page'),int) or not 0<=v['page']<len(doc)]
 if bad_names:failures.append('Out-of-range named destinations: '+repr(bad_names))
 raw=subprocess.check_output(['pdffonts',str(pdf)],text=True);fonts=[]
 pattern=re.compile(r'^(.+?)\s{2,}(.+?)\s{2,}(.+?)\s{2,}(yes|no)\s+(yes|no)\s+(yes|no)\s+(\d+)\s+(\d+)\s*$')
 for line in raw.splitlines()[2:]:
  m=pattern.match(line)
  if not m:failures.append('Unparsed font row: '+line);continue
  name,kind,encoding,embedded,subset,unicode,obj,gen=m.groups()
  fonts.append({'name':name,'type':kind,'embedded':embedded,'Unicode':unicode})
  if embedded!='yes' or unicode!='yes' or kind not in ('Type 1','Type 1C','CID Type 0','CID Type 0C','CID Type 0C (OT)','TrueType','CID TrueType','CID TrueType (OT)'):failures.append('Unembedded/nonUnicode/nonscalable font: '+line)
 assets=[]
 with (folder/'upload/FROM_ATTACHMENTS.tsv').open() as f:
  for row in csv.DictReader(f,delimiter='\t'):
   supplied=(ROOT/row['path_in_attachments']).resolve();actual=sha(supplied) if supplied.is_file() else None
   assets.append({**row,'actual_supplied_SHA256':actual,'matches':actual==row['sha256']})
   if actual!=row['sha256']:failures.append('Supplied asset mismatch: '+row['path_in_attachments'])
   if Path(row['path_in_upload']).suffix.lower() in FONT_SUFFIXES:failures.append('Font listed for upload: '+row['path_in_upload'])
 uploaded_fonts=[p.relative_to(folder/'upload').as_posix() for p in (folder/'upload').rglob('*') if p.is_file() and p.suffix.lower() in FONT_SUFFIXES]
 if uploaded_fonts:failures.append('Uploaded font files: '+repr(uploaded_fonts))
 result={'PDF_sha256':sha(pdf),'navigation_link_annotations':links,'link_pages':nav,'all_named_destinations_in_range':not bad_names,'named_destinations':len(names),'font_objects':len(fonts),'font_types':sorted({x['type'] for x in fonts}),'all_fonts_embedded_scalable_Unicode':not any(x['embedded']!='yes' or x['Unicode']!='yes' or x['type']=='Type 3' for x in fonts),'supplied_assets':assets,'uploaded_font_files':uploaded_fonts,'failures':failures,'status':'pass' if not failures else 'fail'}
 record=folder/'BUILD.json';data=json.loads(record.read_text());data['structural_checks']=result;record.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('parts',nargs='+',choices=['I.'+str(i) for i in range(1,8)]+['II.'+str(i) for i in range(1,10)]+['III.'+str(i) for i in range(1,12)]+['IV.'+str(i) for i in range(1,10)]+['VI.'+str(i) for i in range(1,17)]+['VIII.'+str(i) for i in range(1,33)]);p.add_argument('--events',action='store_true');p.add_argument('--worker',default='restore');a=p.parse_args();results=[]
 for part in a.parts:
  r=check(part);results.append((part,r));print(part,r['status'],r['navigation_link_annotations'],'internal navigation links;',r['font_objects'],'embedded scalable Unicode fonts;',len(r['supplied_assets']),'matched supplied assets')
 if a.events:
  now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
  with (ROOT/'out/CHECK_EVENTS.tsv').open('a',newline='') as f:
   w=csv.writer(f,delimiter='\t',lineterminator='\n')
   for part,r in results:
    outcome=f"Final PDF {r['PDF_sha256']}: {r['navigation_link_annotations']} link annotations are internal named GoTo actions on title/Contents only, all {r['named_destinations']} named destinations in range; {r['font_objects']} font objects embedded, scalable and Unicode-mapped, no Type3; {len(r['supplied_assets'])} FROM_ATTACHMENTS assets match their actual supplied paths and no uploaded font files. Results in hexagon/{part}/BUILD.json > structural_checks."
    if r['failures']:outcome='Structural check failed: '+repr(r['failures'])
    w.writerow([part,now,'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '+a.worker,'computation or formal certificate',outcome])
 if any(r['failures'] for _,r in results):raise SystemExit(1)
