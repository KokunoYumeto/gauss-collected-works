#!/usr/bin/env python3
"""Complete the Volume III notation evidence narrative after actual source reads."""
import collections,hashlib,json,re
from pathlib import Path
from PIL import Image
from c3_records import ROOT,OUT,append_tsv,append_markdown,event,update_row,read_tsv,active_path
from c3_iii_notation import inventory,EDITIONS
CASE=OUT/'knowledge/CHEATSHEET/cases/G025'
local={
'P0523':r'On native372 the first row below the unprimed\(a,b\) row places one detached raised stroke after each letter; the row immediately above the unprimed row places one before each letter. The thirteen explicit left-prime tokens on385–386 retain that left placement. The body transaction has2973 occurrences, including those13 explicit-prime braces.',
'P0577':r'On native372 the second row below the unprimed\(a,b\) row has two individually visible raised strokes after each letter; the second row above it has two before each letter. Each selected double run maps to\(^{\prime\prime}\), preserving its base and side;1955 body occurrences.',
'P0629':r'On native372 the third row below the unprimed\(a,b\) row has three separately descending raised strokes after each letter; the third row above it has three before each letter. Each selected triple run maps to\(^{\prime\prime\prime}\), with785 body occurrences.',
'P0665':r'On native372 the fourth row below the unprimed\(a,b\) row has four raised strokes after each letter; the fourth row above it has four before each letter. The following Roman\(V\) remains literal. There are177 selected body four-prime occurrences.',
'P0684':r'Native185 shows five raised strokes on the bounded\(a,R,b\) occurrences. All15 physical five-prime occurrences were individually counted across141,142,185,186,187,196,203,204; the map preserves each count as\(^{\prime\prime\prime\prime\prime}\).',
'P0696':r'Native204 shows six raised strokes on the bounded\(a,R\) occurrences. The other four six-prime occurrences on141–142 were individually counted. Each of the six physical runs retains six\(\prime\) atoms.',
'P0522':r'HistoricalNoteText30 emits on native382. Its first\(x\)- and\(y\)-derivative labels carry one detached raised stroke. The physically separate note19,21,26,30 definitions contain22 selected single-prime runs altogether; their emitting calls remain at183,268,352,382.',
'P0576':r'HistoricalNoteText30 on native382 shows two raised strokes in its\(x\)- and\(y\)-derivative labels. The22 physical double-prime runs in note19,21,26,30 are counted once at their definitions, with actual emission leaves183,268,352,382 retained.',
'P0628':r'HistoricalNoteText30 on native382 contains six three-prime labels in its final ratio pair. Each printed run has three descending raised strokes. All six physical note triples map to\(^{\prime\prime\prime}\); definition and call provenance remain explicit.',
'P0740':r'The raised sign after\(180\) in the native28\(T=0\) discussion is a narrow vertically elongated zero. The remaining eight braced-circle signs on29 and two on494 also show vertical zero contours. These11 physical braced-circle occurrences map to\(^{0}\).',
'P0711':r'The eight raised angular signs on native30 have narrow vertical oval contours. The same per-occurrence reading supports the body circle signs on67–70,236,239. There are53 current physical body occurrences, including the control word before digits on239 recovered by the corrected TeX lexical boundary.',
'P0710':r'The four angular superscripts in note13 printed on native69 are individually visible narrow vertical zero ovals. Their one physical note definition emits through the observed69 call; all four circle atoms map to\(^{0}\).',
'P0758':r'The19 candidate raised zeros in the bounded native117 formulas have vertical oval contours. The adjacent first lower\(45^{\mathrm{a}}\) remains literal: its principal right foot/stem differs from the1876 comparator zero. All142 unbraced-zero occurrences receive braces without changing the selected atom. Occurrence-specific grey qualifications remain in G025.',
'P0803':r'In the native388 table, the first four raised signs after\(360,180,90,85\) have readable vertical zero ovals. The fifth mark after\(71\) is only a broken thin trace; grey has no mark. The117 already-braced body occurrences receive no physical notation edit. The fifth388 occurrence is separately marked A0003/N404 and excluded from print-confirmed-zero totals.',
'P0802':r'Note21 on native268 prints the\(27^{0}54^{\prime}0^{\prime\prime}\) angle. The principal small raised contour is rounder, while its mapped grey witness shows a vertical oval with heavy sidewalls. The existing braced zero is retained with that witness qualification; one physical definition and its268 emitting call are recorded.'}
for pid,evidence in local.items():
 old=next(r for r in read_tsv('PLACES_DONE.tsv') if r['id']==pid)
 detail=(' Current original file '+old['file (under repo/)']+', actual line '+old['line']+'. '
         'G025 records the exact native crops, named independent readers, per-section mapping and current22-pair node proof. ')
 detail+=('This already-canonical census family has no additional physical edit.' if old['outcome']=='right as it stands' else 'The completed original-family transaction already records matching English and German changes; their later census settlements make no second edit.')
 update_row('PLACES_DONE.tsv','id',pid,{'what the scan shows':evidence+detail})

p=CASE/'primary_zero_readings.json';d=json.loads(p.read_text())
for item in d['additional observations']:
 if item['leaf']==117:
  item['reading']='Principal raised a has right-hand stem/foot; retain literal45^{\\mathrm{a}}. The actual1876 image was content-matched by printed108 ANZEIGE and the same lower R/T formulas; the bounded lower crop shows a zero at this position. Root independently opened the comparator crop. This sign is outside the19 zero candidates.'
 elif item['leaf'] in {121,306,308,333,369,424}:
  item['reading']=item['reading'].replace('bounded repair pending second reading and exact counterpart mapping','bounded repair independently checked and applied in the54-glyph transaction').replace('proposed bounded repair only','bounded repair independently checked and applied in the54-glyph transaction')
img=CASE/'III117-1876-lower-context.png';h=hashlib.sha256(img.read_bytes()).hexdigest()
if not any(x['file'].endswith(img.name) for x in d['images']):
 with Image.open(img) as im:dims=list(im.size)
 d['images'].append({'file':str(img.relative_to(OUT)),'sha256':h,'dimensions':dims,'leaf':117,'reader':'iii_notation','reading':'actually opened1876 lower R/T formula crop after independent content match'})
p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
meta=json.loads((ROOT/'scratch/III_1876/IA_canvas0121_leaf0122_source.json').read_text())
meta['content match']='iii_notation actually opened the full image and matched printed108 ANZEIGE plus the lower R/T formulas to principal scan117; full image used for identity only, not a whole-page proof reading. The cropped lower formula was read by iii_notation and root.'
meta['used crop']={'file':str(img.relative_to(OUT)),'sha256':h,'box':[950,2700,2350,3300]}
(CASE/'III117_comparator_provenance.json').write_text(json.dumps(meta,indent=2)+'\n')
append_markdown('OPEN_DECISIONS.md','\n\n### Volume III scan117 additional witness\n\nThe supplied grey map had no counterpart for printed108. The retrieved1876 Internet Archive image at '+meta['URL']+' (canvas121, JP2leaf0122;2860×3886; SHA-256 '+meta['SHA-256']+') was actually opened and content-matched to principal scan117 by the ANZEIGE printed108 heading and the same lower R/T formulas. This full-image view establishes identity only; it is not a whole-page proof claim. The actual lower crop `'+str(img.relative_to(OUT))+'` (SHA-256 '+h+') shows a zero in the first lower45 superscript. The principal has a distinct right foot/stem and its literal raised-a form remains. Both witnesses and the retained principal reading are recorded in VARIANTS.tsv.\n')
variants=[
(117,'first lower45 superscript',r'\(45^{\mathrm{a}}\), raised contour with right foot/stem','1876 IA canvas121/JP2leaf0122; G025/III117_comparator_provenance.json',r'\(45^{0}\), vertical oval','Retain the principal raised-a form; outside the19 zero candidates.','P0758'),
(268,'note21 angular superscript','Small raised contour is rounder in principal','mapped grey; G025/III268-note-grey.png','Narrow vertical oval with heavy sidewalls','Retain existing zero atom with witness-specific contour statement.','P0802'),
(271,'first45 superscript among three','First principal contour is shorter/rounder than following two','mapped grey; G025/III271-three-signs-grey.png','All three vertical oval zero contours','Retain all three existing zero atoms; record the local principal qualification.','P0803'),
(302,'fraction numerator360 superscript','Short almost round contour; adjacent baseline0 taller','mapped grey; III302-fraction-grey-3x-iii-pages.png','Small vertically oval raised contour','Retain the existing zero atom with exact principal/grey qualification.','P0803'),
(320,'first360 in opening equation','First contour short and round; second360 clearly tall','mapped grey; III320-upper-grey-iii-pages.png','First contour visibly vertical oval','Retain existing zero atom at first position; other16 signs individually read as zeros.','P0803'),
(388,'85-angle row minute value',r'\(52^{\prime}\)','same-copy grey; III388-table-grey-iii-pages.png',r'\(53^{\prime}\)','Keep principal52-minute value unchanged. This value variation does not settle the separate71 raised-sign doubt.','A0003'),
(498,'small raised phi-zero signs','Several principal signs small or locally filled','mapped grey; paired III498 bottom strips','Grey contours show vertical ovals','Retain zero atoms at all five individually read positions with the witness qualification.','P0758')]
for leaf,loc,principal,other,reading,decision,pid in variants:
 append_tsv('VARIANTS.tsv',{'volume':'III','scan page':str(leaf),'place':loc,'principal visible':principal,'other witness':other,'other reading':reading,'decision':decision,'place id':pid})

# Preserve all historical numerical columns, recording this current physical scope separately.
counts={}
for ed in EDITIONS:
 files,_,defs=inventory(ed);notes={x['file'] for x in defs if r'\varbeta' in x['body']}
 tokens=sum(len(re.findall(r'\\varbeta(?![A-Za-z@])',t)) for t in files.values())
 macro=sum(t.count(r'\newcommand{\varbeta}') for t in files.values())
 counts[ed]={'active varbeta tokens excluding macro declaration':tokens-macro,'macro declarations':macro,
  'deferred note26 varbeta tokens':sum(x['body'].count(r'\varbeta') for x in defs if x['note']==26)}
assert all(x['active varbeta tokens excluding macro declaration']==60 for x in counts.values()),counts
n102=next(r for r in read_tsv('standards/NOTATION.tsv') if r['id']=='N102')
vols=n102['volumes with source encoding'].split('; ')
if 'III' not in vols:vols.insert(vols.index('XI.2') if 'XI.2' in vols else len(vols),'III')
update_row('standards/NOTATION.tsv','id','N102',{'volumes with source encoding':'; '.join(vols),
 'print-verified example':n102['print-verified example']+' Volume III:54 bounded signs on121,141–142,208,213,246,306,308,333,352 note26,369,424, plus six figure/context signs on492. Native readings and actual inverse checks are in G025 and G023.',
 'basis':n102['basis']+' C3 Volume III current physical input graph contains60 varbeta uses per edition after these bounded repairs, including6 in the deferred note26 definition; each edition has one macro declaration excluded from that count. Historical numerical columns are retained.'})
(CASE/'varbeta_current_scope.json').write_text(json.dumps(counts,indent=2)+'\n')

event('C3-III-NOTATION-DOCUMENTATION','iii_notation','Completed place-specific primary glyph descriptions, the actual117 comparator provenance, seven bounded witness-variant rows, and current60-use varbeta metadata per edition. Historical census columns remain unchanged. Actual notation source transactions and source certificates are unchanged.','used and rechecked in this run')
print('documentation complete',counts)
