#!/usr/bin/env python3
"""Record only explicit image names that the notation worker actually opened."""
import hashlib,json
from pathlib import Path
from c3_records import OUT,event
CASE=OUT/'knowledge/CHEATSHEET/cases/G025'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def native_for(leaf):
 found={}
 for name in ['primary_prime_readings.json','primary_zero_readings.json']:
  for x in json.loads((CASE/name).read_text())['images']:
   if x.get('leaf')==leaf:
    p=OUT/x['file'];assert sha(p)==x['sha256'];found[x['file']]={'file':x['file'],'SHA-256':x['sha256'],'scope':'previous actual iii_notation native/grey opening, exact scope in G025/'+name}
 if leaf in (52,53):
  names=json.loads((OUT/'knowledge/CHEATSHEET/cases/G026/root_viewed_names.json').read_text())
  names=[n for n in names if n.startswith('III'+str(leaf)+'_')]
  if leaf==53:names.append('III53_functionem_point_root.png')
  for n in names:
   p=OUT/'knowledge/CHEATSHEET/cases/G026'/n;found[str(p.relative_to(OUT))]={'file':str(p.relative_to(OUT)),'SHA-256':sha(p),'scope':'actually opened by iii_notation for this PDF comparison; Article12 is context only'}
 if leaf==383:
  for rel in ['G025/III383-article10-first-table.png','G025/III383-article10-second-table-left.png','G025/III383-article10-second-table-right.png','G027/III383-article10-initial-values.png']:
   p=OUT/'knowledge/CHEATSHEET/cases'/rel;found[str(p.relative_to(OUT))]={'file':str(p.relative_to(OUT)),'SHA-256':sha(p),'scope':'actually opened by iii_notation for literal table/form comparison'}
 if leaf==333:
  for name in ['detail_iii_figures_s0333_prime_context_left.png','detail_iii_figures_s0333_prime_context_right.png']:
   p=OUT/'reviews/III/original'/name;found[str(p.relative_to(OUT))]={'file':str(p.relative_to(OUT)),'SHA-256':sha(p),'scope':'actually opened by iii_notation: five looped beta contours per row in the three Article40 rows; current pre-repair German PDF discrepancy explicitly recorded'}
 return list(found.values())

def record(edition,leaf,names,finding):
 d=OUT/'reviews/III'/edition;manifest=json.loads((d/'render_manifest.json').read_text());pdf=OUT/manifest['PDF'];assert sha(pdf)==manifest['PDF SHA-256']
 name='original_iii_notation_review.json' if edition=='original' else 'german_iii_notation_review.json'
 dest=d/name
 receipt=json.loads(dest.read_text()) if dest.exists() else {'worker':'iii_notation','edition':edition,'PDF':manifest['PDF'],'PDF SHA-256':manifest['PDF SHA-256'],'scope':'Bounded actually opened marked formula/note bands; no whole-page reading credit. Other workers and unviewed bands are excluded.','leaves':[]}
 assert receipt['PDF SHA-256']==manifest['PDF SHA-256']
 assert leaf not in {x['source leaf'] for x in receipt['leaves']}
 regions=list(manifest['regions'])
 supplemental=d/'notation_supplemental_manifest.json'
 if supplemental.exists():
  extra=json.loads(supplemental.read_text());assert extra['PDF SHA-256']==manifest['PDF SHA-256'];regions+=extra['regions']
 byname={Path(r['image']).name:r for r in regions};actual=[]
 for n in names:
  r=byname[n];assert sha(OUT/r['image'])==r['SHA-256'];actual.append(r)
 receipt['leaves'].append({'source leaf':leaf,'actually opened PDF bands':actual,'finding':finding,'native witnesses':native_for(leaf)})
 receipt['leaves'].sort(key=lambda x:x['source leaf'])
 receipt['unique actual PDF bands']=len({r['image'] for x in receipt['leaves'] for r in x['actually opened PDF bands']})
 receipt['unique native witness images']=len({r['file'] for x in receipt['leaves'] for r in x['native witnesses']})
 dest.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
 md=['# Volume III '+edition+' — notation worker bounded PDF review','',
     'PDF: `'+receipt['PDF']+'`; SHA-256 `'+receipt['PDF SHA-256']+'`.','',receipt['scope'],'',
     str(len(receipt['leaves']))+' source-leaf scopes, '+str(receipt['unique actual PDF bands'])+' distinct actually opened PDF bands. The JSON names each image, current hash and clip coordinates.','',
     '| Source leaf | Actually opened bands | Finding |','|---|---:|---|']
 for x in receipt['leaves']:md.append('| '+str(x['source leaf'])+' | '+str(len(x['actually opened PDF bands']))+' | '+x['finding'].replace('|',r'\|')+' |')
 (d/('original_iii_notation_receipt.md' if edition=='original' else 'german_iii_notation_receipt.md')).write_text('\n'.join(md)+'\n')
 print(edition,leaf,'recorded',len(names),'bands')
