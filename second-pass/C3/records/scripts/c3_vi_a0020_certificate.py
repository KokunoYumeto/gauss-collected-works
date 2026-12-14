#!/usr/bin/env python3
"""Extend the existing VI source certificate by the exact A0020 token map."""
import hashlib
import json
import re
from c3_records import OUT, active_path, event

D = OUT / 'knowledge/CHEATSHEET/cases/G030'
receipt_path = D.parent / 'G031/A0020_applied_receipt.json'
cert_path = D / 'final_source_certificate.json'
receipt = json.loads(receipt_path.read_text())
cert = json.loads(cert_path.read_text())
assert 'post-notation A0020 looped beta contours' not in cert
hashes = {r['file']: r['SHA-256'] for r in cert['current graph hash map derived through exact recorded steps']}
checks = []
for row in receipt['files']:
    rel = row['file']
    now = active_path(rel).read_bytes()
    assert hashes[rel] == row['before SHA-256']
    assert hashlib.sha256(now).hexdigest() == row['after SHA-256']
    replacements = sorted(row['replacements'], key=lambda x: x['byte offset'])
    assert len(replacements) == 31
    shift = 0
    positioned = []
    for r in replacements:
        old, new = r['token'].encode(), r['replacement'].encode()
        assert old == b'\\beta' and new == b'\\varbeta'
        a = r['byte offset'] + shift
        assert now[a:a + len(new)] == new
        positioned.append((r['byte offset'], a, old, new))
        shift += len(new) - len(old)
    previous = now
    for old_a, current_a, old, new in reversed(positioned):
        assert previous[current_a:current_a + len(new)] == new
        previous = previous[:current_a] + old + previous[current_a + len(new):]
    assert hashlib.sha256(previous).hexdigest() == row['before SHA-256']
    replay = bytearray()
    cursor = 0
    for old_a, current_a, old, new in positioned:
        assert old_a >= cursor and previous[old_a:old_a + len(old)] == old
        replay.extend(previous[cursor:old_a]); replay.extend(new)
        cursor = old_a + len(old)
    replay.extend(previous[cursor:])
    assert bytes(replay) == now
    # The only replaced tokens are the 31 listed control words; every gap is
    # reconstructed directly, including the complete adjacent superscripts.
    superscripts = rb'\^\{[^{}]*\}|\^(?:\\[A-Za-z]+|[^{}\s])'
    assert re.findall(superscripts, previous) == re.findall(superscripts, now)
    assert previous.count(b'\r\n') == now.count(b'\r\n')
    assert previous.count(b'\n') == now.count(b'\n')
    checks.append({'file': rel, 'before SHA-256': row['before SHA-256'],
                   'current SHA-256': row['after SHA-256'],
                   'exact selected beta tokens': 31,
                   'full-file inverse and independent gap replay': True,
                   'all adjacent superscript strings unchanged': True,
                   'line endings unchanged': True})
    hashes[rel] = row['after SHA-256']
cert['post-notation A0020 looped beta contours'] = {
    'receipt': receipt_path.relative_to(OUT).as_posix(),
    'receipt SHA-256 at certification': hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
    'independent reversal worker': 'vi_notation', 'exact current files': checks,
    'scope': 'Only the three Summarische article files and their 31 named beta tokens per edition. Native contour credit belongs to the actual root/vi_glyphs receipts. The existing prime, raised-sign and mode-wrapper proofs remain historical exact steps; no notation rerun is performed.'}
cert['current graph hash map derived through exact recorded steps'] = [{'file': p, 'SHA-256': s} for p, s in hashes.items()]
cert['historical all-reached comparison'] = 'The historical actual-after notation receipt predates the three AscendingNode wrappers, the three A0019 one-byte final-digit repairs, and the three A0020 bounded beta maps. Each later step is separately inverted and replayed below; its resulting hashes extend the preceding graph map.'
cert['status'] = 'Notation source plus the three bounded post-notation steps (AscendingNode mode wrappers, A0019 digit repairs, A0020 beta contours) are certified through exact recorded maps. Final PDF reconciliation and release gate remain separate.'
cert_path.write_text(json.dumps(cert, ensure_ascii=False, indent=2) + '\n')
event('C3-VI-A0020-SOURCE-CERTIFICATE', 'vi_notation', 'All three current A0020 files independently invert to their exact preceding graph hashes. Gap-based forward replay accounts for exactly31 beta-to-varbeta tokens per edition, preserving every other byte, adjacent superscript string and line ending. Prior wrapper/A0019 steps remain intact.', 'computation or formal certificate')
print('Certified A0020: three exact files, 31 tokens per edition')
