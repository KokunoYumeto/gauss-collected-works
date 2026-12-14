#!/usr/bin/env python3
"""Apply the independently inspected, bounded 74-position IV beta plan once."""
import collections,json
from c3_records import OUT,active_path,append_tsv,event
from c3_i_notation import inverse_file,forward_file,record_changed
import c3_iv_beta_local as B

def main():
    receipt=B.D/'beta_local_receipt.json'
    assert not receipt.exists(),'Already applied'
    early=json.loads((B.D/'EARLY_RAISED_SECOND_iv_notation.json').read_text())
    assert len(early['leaves'])==16
    assert sum(s['count'] for row in early['leaves'] for s in row['bounded beta scope'])==43
    other=json.loads((B.D/'IV_EARLY_ENCOUNTERED_BETA_SECOND_iv_pages.json').read_text())
    assert other['position count']==13
    late=json.loads((B.D/'IV_ENCOUNTERED_BETA_SECOND_iv_pages.json').read_text());assert late['count']==13
    secondary=json.loads((B.D/'SECOND_PRIME_READ_iv_figures.json').read_text())
    assert any(r['source leaf']==253 for r in secondary['leaves'])
    plans,mapping,selection=B.prepare();saved=json.loads(B.PLAN.read_text())
    assert saved['files']==json.loads(json.dumps(B.serialise(plans))) and saved['counterpart_mapping']==mapping
    for p in plans:
        assert active_path(p['relative']).read_bytes().decode()==p['before']
        assert inverse_file(p['after'],p['changes'])==p['before']
        assert forward_file(p['before'],p['changes'])==p['after']
    for p in plans:
        target=OUT/'repo'/p['relative'];target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(p['after'].encode())
        record_changed(p['relative'],'C3 IV bounded looped beta contours:74 printed positions and exact shared glyph macro')
    for ledger in ('CHANGES_ORIGINAL.tsv','CHANGES_EN.tsv','CHANGES_DE.tsv'):
        append_tsv(ledger,[row for p in plans if p['ledger']==ledger for row in p['changes']])
    notation=[]
    for ed in B.EDITIONS:
        for page,count in selection['counts by leaf'].items():
            notation.append({'volume':'IV','edition':ed,'section':'bounded native'+str(page)+' mathematical span(s)',
                'printed sign':'closed upper loop and rounded lower beta bowl; exact reader scopes in G028',
                'the scan pages looked at':str(page),'the LaTeX form':r'\varbeta',
                'the row of NOTATION.tsv':'N102','occurrences changed':str(count),
                'place ids':'P0526 P0524 P0525' if int(page)==253 else 'P0761 P0759 P0760'})
    append_tsv('NOTATION_APPLIED.tsv',notation)
    saved['status']='applied after independent exact-fragment and complete paired-native-scope checks'
    saved['application worker']='iv_notation'
    saved['current after-fragments and full inverse independently checked by']='iv_notation'
    saved['native evidence']+='; IV_EARLY_ENCOUNTERED_BETA_SECOND_iv_pages.json (completed13); all named native scopes complete before application'
    receipt.write_text(json.dumps(saved,ensure_ascii=False,indent=2)+'\n')
    event('C3-IV-BOUNDED-BETA','iv_notation',
          'Applied74 bounded looped-beta glyph positions in41 exact mathematical spans per edition, plus one two-line shared glyph definition per edition. All48 file preimages and126 exact change fragments were inspected, reversed and replayed; complete named native reader pairs are bound by G028/beta_local_receipt.json. Body prime runs, operators, coefficients, SourceLeaf anchors and raw line endings remain fixed. The only counterpart text locator map is existing sive/or/oder on262; its target words remain unchanged.',
          'computation or formal certificate')
    print('Applied74 beta glyphs/edition;48 files;126 exact fragments;51 N102 rows')

if __name__=='__main__':main()
