#!/usr/bin/env python3
"""Apply the three witnessed AscendingNode mode-boundary repairs once."""
from pathlib import Path
import hashlib
import json

from c3_records import ROOT, OUT, active_path, append_tsv, event


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    case = OUT / 'knowledge/CHEATSHEET/cases/G031'
    receipt = case / 'ascending_node_mode_applied.json'
    assert not receipt.exists(), 'This transaction has already been recorded.'
    proof = OUT / 'knowledge/CHEATSHEET/cases/G030/ascending_node_mode_receipt.json'
    second = OUT / 'knowledge/CHEATSHEET/cases/G030/ascending_node_mode_root_second.json'
    assert proof.exists() and second.exists()
    evidence = json.loads(proof.read_text())
    before_fragment = evidence['current exact definition'].encode()
    after_fragment = evidence['proposed exact local definition'].encode()
    assert after_fragment == before_fragment.replace(b'{\\mathord', b'{\\ensuremath{\\mathord', 1) + b'}'
    paths = {
        'original': 'original-language/volume-VI/edition-20261114/common.tex',
        'english': 'translations/volume_VI/english/common.tex',
        'german': 'translations/volume_VI/german/common.tex',
    }
    prepared = []
    for edition, relative in paths.items():
        old = active_path(relative).read_bytes()
        assert old.count(before_fragment) == 1
        offset = old.index(before_fragment)
        new = old[:offset] + after_fragment + old[offset + len(before_fragment):]
        assert new[:offset] + before_fragment + new[offset + len(after_fragment):] == old
        prepared.append((edition, relative, old, new, offset))
    for edition, relative, old, new, offset in prepared:
        assert active_path(relative).read_bytes() == old
    result = []
    for edition, relative, old, new, offset in prepared:
        target = OUT / 'repo' / relative
        target.write_bytes(new)
        assert target.read_bytes() == new
        result.append({'edition': edition, 'file': relative, 'byte offset': offset,
                       'line': old.count(b'\n', 0, offset) + 1,
                       'before': before_fragment.decode(), 'after': after_fragment.decode(),
                       'before SHA-256': sha(old), 'after SHA-256': sha(new),
                       'exact inverse reconstructs whole-file preimage': True})
    for item in result:
        edition = item['edition']
        table = {'original': 'CHANGES_ORIGINAL.tsv', 'english': 'CHANGES_EN.tsv',
                 'german': 'CHANGES_DE.tsv'}[edition]
        why = ('The actual scan269 node has an upper arch and two lower loops. '
               'The supplied enclosing text call requires a mode boundary; the existing '
               'math body remains byte-identical inside ensuremath. Actual old/new math '
               'box nodes and dimensions agree exactly, and the concrete text call renders '
               'successfully. G030/ascending_node_mode_receipt.json and root second receipt '
               'record the proof and actual native/specimen readings.')
        append_tsv(table, {'volume': 'VI', 'scan page': '269', 'file': item['file'],
                          'line': str(item['line']), 'before': item['before'],
                          'after': item['after'], 'kind': 'macro mode boundary',
                          'what the scan shows' if edition == 'original' else 'why': why,
                          'place': 'P0417'})
    specimen = OUT / 'knowledge/CHEATSHEET/cases/G030/ascending_node_textmode_render.png'
    data = {'volume': 'VI', 'worker': 'vi_glyphs', 'independent checker': 'root',
            'scope': 'Only the AscendingNode definition in three common.tex files.',
            'proof': str(proof.relative_to(OUT)), 'proof SHA-256': sha(proof.read_bytes()),
            'root second proof': str(second.relative_to(OUT)),
            'root second proof SHA-256': sha(second.read_bytes()),
            'actually opened by vi_glyphs': str(specimen.relative_to(OUT)),
            'specimen SHA-256': sha(specimen.read_bytes()), 'changes': result}
    receipt.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    event('C3-VI-ASCENDING-MODE-REPAIR', 'vi_glyphs',
          'Applied exactly one ensuremath wrapper to AscendingNode in each of the three VI '
          'common.tex files. Whole-file inverse guards pass; other macros and all body calls '
          'are unchanged. Actual node identity and the concrete text-mode render were '
          'independently checked by root. Exact receipt: G031/ascending_node_mode_applied.json.',
          'computation or formal certificate')
    print(json.dumps({'files': len(result), 'fragments': len(result),
                      'receipt': str(receipt.relative_to(ROOT))}))


if __name__ == '__main__':
    main()
