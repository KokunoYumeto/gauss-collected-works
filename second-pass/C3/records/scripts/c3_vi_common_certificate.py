#!/usr/bin/env python3
"""Extend the VI source certificate through three recorded common.tex wrappers."""
import hashlib,json
from c3_records import OUT,active_path,event

D=OUT/'knowledge/CHEATSHEET/cases/G030'
P=OUT/'knowledge/CHEATSHEET/cases/G031/ascending_node_mode_applied.json'
receipt=json.loads(P.read_text())
prior=json.loads((D/'notation_post_application_second_check_vi_pages.json').read_text())
hashes={r['file']:r['SHA-256'] for r in prior['current file hashes']}
checks=[]
for row in receipt['changes']:
    rel=row['file'];now=active_path(rel).read_bytes();after=row['after'].encode();before=row['before'].encode();a=row['byte offset']
    assert hashes[rel]==row['before SHA-256']
    assert hashlib.sha256(now).hexdigest()==row['after SHA-256']
    assert now[a:a+len(after)]==after
    previous=now[:a]+before+now[a+len(after):]
    assert hashlib.sha256(previous).hexdigest()==row['before SHA-256']
    assert previous[:a]+after+previous[a+len(before):]==now
    checks.append({'file':rel,'historical post-notation SHA-256':row['before SHA-256'],'current SHA-256':row['after SHA-256'],'exact fragment inverse and forward':True,'CRLF count unchanged':now.count(b'\r\n')==previous.count(b'\r\n')})
    hashes[rel]=row['after SHA-256']
cert_path=D/'final_source_certificate.json';cert=json.loads(cert_path.read_text())
cert['historical all-reached comparison']='notation_post_application_second_check_vi_pages.json records the actual state before the three AscendingNode wrappers. Its common.tex hashes are historical; every notation-changed body path remains fixed.'
cert['post-notation common wrapper']={'receipt':str(P.relative_to(OUT)),'receipt SHA-256':hashlib.sha256(P.read_bytes()).hexdigest(),'independent reversal worker':'vi_notation','exact current files':checks,'scope':'Three common.tex files only. The root/vi_glyphs mode proof is retained. The prime-node proof and notation body transaction are unchanged.'}
cert['current graph hash map derived through exact recorded steps']=[{'file':p,'SHA-256':s} for p,s in hashes.items()]
cert['status']='Notation source and the three explicit subsequent common.tex wrappers are certified; PDF review and the volume release gate remain separate.'
cert_path.write_text(json.dumps(cert,ensure_ascii=False,indent=2)+'\n')
event('C3-VI-COMMON-WRAPPER-CERTIFICATE','vi_notation','All three current common.tex wrappers independently reverse to the exact historical post-notation hashes and replay to current bytes. The certificate extends the earlier 1,573-path state through these explicit deltas; the 756 notation-changed body paths remain fixed.','computation or formal certificate')
print('Certified three exact common.tex wrapper deltas')
