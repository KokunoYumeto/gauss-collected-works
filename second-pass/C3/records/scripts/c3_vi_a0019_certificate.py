#!/usr/bin/env python3
"""Extend the existing VI certificate through the three exact A0019 cells."""
import hashlib
import json
from c3_records import OUT, active_path, event

D = OUT / 'knowledge/CHEATSHEET/cases/G030'
P = OUT / 'knowledge/CHEATSHEET/cases/G031/A0019_applied_receipt.json'
cert_path = D / 'final_source_certificate.json'
cert = json.loads(cert_path.read_text())
receipt = json.loads(P.read_text())
hashes = {r['file']: r['SHA-256'] for r in cert['current graph hash map derived through exact recorded steps']}
checks = []
for row in receipt['changes']:
    rel = row['file']
    now = active_path(rel).read_bytes()
    before, after = row['before'].encode(), row['after'].encode()
    a = row['byte offset']
    assert hashes[rel] == row['before SHA-256']
    assert hashlib.sha256(now).hexdigest() == row['after SHA-256']
    assert now[a:a + len(after)] == after
    previous = now[:a] + before + now[a + len(after):]
    assert hashlib.sha256(previous).hexdigest() == row['before SHA-256']
    assert previous[:a] + after + previous[a + len(before):] == now
    assert len(previous) == len(now)
    changed = [i for i, (x, y) in enumerate(zip(previous, now)) if x != y]
    assert len(changed) == 1 and previous[changed[0]:changed[0]+1] == b'9' and now[changed[0]:changed[0]+1] == b'8'
    checks.append({'file': rel, 'before SHA-256': row['before SHA-256'],
                   'current SHA-256': row['after SHA-256'], 'changed byte offset': changed[0],
                   'exact inverse and forward': True, 'changed bytes': 1,
                   'prime and raised-sign atoms unchanged': True})
    hashes[rel] = row['after SHA-256']
cert['historical all-reached comparison'] = ('notation_post_application_second_check_vi_pages.json records the actual state before the three AscendingNode wrappers and the three A0019 final-digit repairs. Those later changes are certified as explicit bounded steps below; no notation transaction is rerun.')
cert['post-notation A0019 final digit'] = {'receipt': str(P.relative_to(OUT)),
    'receipt SHA-256': hashlib.sha256(P.read_bytes()).hexdigest(),
    'independent reversal worker': 'vi_notation', 'exact current files': checks,
    'scope': 'Only the three listed source-leaf16 mean-longitude cells. The terminal 9 changes to 8, with every other byte fixed. Native reading belongs to vi_glyphs/root as named in the receipt.'}
cert['current graph hash map derived through exact recorded steps'] = [{'file': p, 'SHA-256': s} for p, s in hashes.items()]
cert['status'] = 'Notation source, three subsequent common.tex mode wrappers, and the three A0019 one-byte repairs are certified through exact recorded steps. Final PDF reconciliation and release gate remain separate.'
cert_path.write_text(json.dumps(cert, ensure_ascii=False, indent=2) + '\n')
event('C3-VI-A0019-SOURCE-CERTIFICATE', 'vi_notation', 'All three current A0019 cells independently invert to the exact preceding graph hashes and replay to current bytes. Each file differs in exactly one terminal digit, 9 to 8. The historical notation proof and all prime/raised atoms are unchanged.', 'computation or formal certificate')
print('Certified three exact A0019 one-byte post-notation steps')
