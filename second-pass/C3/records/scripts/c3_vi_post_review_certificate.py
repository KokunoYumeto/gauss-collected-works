#!/usr/bin/env python3
"""Append the two bounded A0022/A0021 source maps to the VI certificate."""
import hashlib
import json
from c3_records import OUT, active_path, event

D = OUT / 'knowledge/CHEATSHEET/cases/G030'
cert_path = D / 'final_source_certificate.json'
cert = json.loads(cert_path.read_text())
hashes = {r['file']: r['SHA-256'] for r in cert['current graph hash map derived through exact recorded steps']}

for ident, rel, title in [
    ('A0022', 'G031/A0022_applied_receipt.json', 'one reflected Ceres contour on228'),
    ('A0021', 'G032/A0021_applied_receipt.json', 'display-preserving doubt wrapper on53'),
]:
    key = 'post-notation ' + ident
    assert key not in cert
    receipt_path = D.parent / rel
    receipt = json.loads(receipt_path.read_text())
    checks = []
    assert len(receipt['changes']) == 3
    for row in receipt['changes']:
        path = row['file']
        now = active_path(path).read_bytes()
        old, new = row['before'].encode(), row['after'].encode()
        offset = row['byte offset']
        assert hashes[path] == row['before SHA-256']
        assert hashlib.sha256(now).hexdigest() == row['after SHA-256']
        assert now[offset:offset + len(new)] == new
        previous = now[:offset] + old + now[offset + len(new):]
        assert hashlib.sha256(previous).hexdigest() == row['before SHA-256']
        assert previous[offset:offset + len(old)] == old
        replay = previous[:offset] + new + previous[offset + len(old):]
        assert replay == now
        assert previous.count(b'\r\n') == now.count(b'\r\n')
        assert previous.count(b'\n') == now.count(b'\n')
        check = {'file': path, 'before SHA-256': row['before SHA-256'],
                 'current SHA-256': row['after SHA-256'], 'byte offset': offset,
                 'before': row['before'], 'after': row['after'],
                 'full-file inverse and independent gap replay': True,
                 'all surrounding bytes and line endings preserved': True}
        if ident == 'A0022':
            assert old == b'$\\Ceres$' and new == b'$\\CeresReversed$'
        else:
            assert new == b'\\SourceUncertain{' + old + b'}{\\sin A}'
            common = path.split('/sections/')[0] + '/common.tex'
            common_bytes = active_path(common).read_bytes()
            assert hashlib.sha256(common_bytes).hexdigest() == row['common.tex SHA-256']
            definition = b'\\newcommand{\\SourceUncertain}[2]{#1}'
            assert common_bytes.count(definition) == 1
            assert row['expanded first argument'].encode() == old
            check['exact emitting definition'] = definition.decode()
            check['displayed expansion equals the entire old fragment'] = True
            check['common.tex SHA-256'] = row['common.tex SHA-256']
        checks.append(check)
        hashes[path] = row['after SHA-256']
    cert[key] = {
        'scope': title,
        'receipt': receipt_path.relative_to(OUT).as_posix(),
        'receipt SHA-256 at certification': hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
        'independent reversal worker': 'vi_notation',
        'exact current files': checks,
        'native-reading scope': 'Native readings remain attributed to the actual readers in the linked receipt; this certificate adds exact byte reversal and replay only.'}
    event('C3-VI-' + ident + '-SOURCE-CERTIFICATE', 'vi_notation',
          'Three current files independently invert to the preceding exact graph hashes and replay through the one recorded fragment per edition: ' + title + '. The historical notation proof and earlier post-notation steps remain intact.',
          'computation or formal certificate')

cert['current graph hash map derived through exact recorded steps'] = [{'file': p, 'SHA-256': s} for p, s in hashes.items()]
cert['historical all-reached comparison'] = 'The historical actual-after notation receipt predates the AscendingNode mode wrappers and A0019, A0020, A0022 and A0021 steps. Each later step is separately inverted and replayed; its resulting hashes extend the preceding graph map. No notation transaction is rerun.'
cert['status'] = 'Source certificate extended through the exact AscendingNode wrappers, A0019 final digits, A0020 beta contours, A0022 reflected Ceres contours and A0021 identity-expanding doubt wrappers. Current PDF reconciliation and the release gate remain separate.'
cert_path.write_text(json.dumps(cert, ensure_ascii=False, indent=2) + '\n')
print('Certified A0022 and A0021: three exact files per step')
