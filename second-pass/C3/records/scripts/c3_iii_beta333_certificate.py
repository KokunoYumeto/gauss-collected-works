#!/usr/bin/env python3
"""Extend the existing III certificate by the exact three-file Article40 step."""
import hashlib,json,re
from pathlib import Path
from c3_records import OUT,active_path,event

D=OUT/'knowledge/CHEATSHEET/cases/G025'
receipt_path=D/'beta333_article40_receipt.json'
receipt=json.loads(receipt_path.read_text())
cert_path=D/'final_source_certificate.json'
previous_bytes=cert_path.read_bytes();cert=json.loads(previous_bytes)
sha=lambda b:hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
rows={x['file']:x for x in cert['notation file certificates']}
assert len(receipt['files'])==3
checks=[]
for x in receipt['files']:
 current=active_path(x['file']).read_bytes().decode()
 assert sha(current)==x['after file SHA-256']
 a=x['character start'];old=x['before'];new=x['after']
 assert current[a:a+len(new)]==new
 assert re.sub(r'\\beta(?![A-Za-z])',lambda _:r'\varbeta',old)==new
 assert len(re.findall(r'\\beta(?![A-Za-z])',old))==15
 assert old.count(r'\prime')==new.count(r'\prime')==12
 previous=current[:a]+old+current[a+len(new):]
 assert sha(previous)==x['before file SHA-256']
 assert previous[:a]+new+previous[a+len(old):]==current
 assert current.count('\r\n')==previous.count('\r\n')==x['raw CRLF before']==x['raw CRLF after']
 assert re.findall(r'\\SourceLeaf\{[^}]*\}',current)==re.findall(r'\\SourceLeaf\{[^}]*\}',previous)
 row=rows[x['file']]
 base_sha=row.get('pre-beta333 current final sha256',row['actual final sha256'])
 assert base_sha==x['before file SHA-256']
 row['pre-beta333 current final sha256']=base_sha
 row['actual final sha256']=sha(current)
 row['post-notation step']='Article40 beta333 exact15-token span reversed first; prior notation/N404 certificate then applies to the recovered identical bytes'
 row['beta333 receipt']='beta333_article40_receipt.json'
 checks.append({'edition':x['edition'],'file':x['file'],'current sha256':sha(current),
  'recovered previous certified sha256':sha(previous),'exact inverse and forward':True,
  'beta tokens changed':15,'explicit prime atoms unchanged':12,'raw line endings and SourceLeaf anchors preserved':True})
cert['scope']='Current source certificate after notation, N404 and the bounded Article40 beta333 step. This extension independently checks only the three affected files and carries all other prior certificate rows unchanged. The retained388 atom remains unresolved.'
cert['post-notation source supplements']=[{'receipt':'beta333_article40_receipt.json',
 'receipt SHA-256':sha(receipt_path.read_bytes()),'checker':'iii_notation',
 'scope':'Three exact displayed spans,15 beta control sequences per edition; no new source admission or prime-node proof rerun.',
 'checks':checks}]
assert cert_path.read_bytes()==previous_bytes
cert_path.write_text(json.dumps(cert,ensure_ascii=False,indent=2)+'\n')
event('C3-III-BETA333-CERTIFICATE','iii_notation',
 'Independently read the exact original/English/German Article40 fragments and current bytes;15 beta-to-varbeta tokens per span,12 unchanged explicit prime atoms. Each entire current file reverses to the previously certified SHA-256 and replays exactly; raw line endings and SourceLeaf anchors agree. Extended G025/final_source_certificate.json for only these3 files, referencing beta333_article40_receipt.json. All other certificate rows and the22-pair prime proof are carried unchanged. Native15 shapes were additionally opened in the two named context halves during German PDF review.',
 'computation or formal certificate')
print(json.dumps(checks,indent=2))
