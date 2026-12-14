#!/usr/bin/env python3
"""Generate the pre-A0006 IV replay certificate; c3_iv_a0006.py extends it explicitly."""
import collections,hashlib,json,re
from c3_records import OUT,active_path,read_tsv,event
from c3_i_notation import inverse_file,forward_file
from c3_iv_notation import inventory,EDITIONS
D=OUT/'knowledge/CHEATSHEET/cases/G028'
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()

def main():
    assert not (D/'a0006_receipt.json').exists(), 'The current certificate includes the later A0006 phase; its exact three-file extension is authored by c3_iv_a0006.py. Do not overwrite that receipt with this historical generator.'
    admitted=json.loads((D/'initial_inventory.json').read_text());result=[];editions={}
    beta=json.loads((D/'beta_local_receipt.json').read_text())
    proof=json.loads((D/'prime_morphism_receipt.json').read_text())
    for ed,(_,_,ledger) in EDITIONS.items():
        files,items,_=inventory(ed);initial={r['file']:r['SHA-256'] for r in admitted[ed]['files']}
        assert set(files)==set(initial)
        rows=[r for r in read_tsv(ledger) if r['volume']=='IV'];groups=collections.defaultdict(list)
        for r in rows:groups[r['file']].append(r)
        assert len(rows)==2861,(ed,len(rows))
        checked=0;unchanged=0
        for rel,text in files.items():
            exact=groups[rel]
            notation=[r for r in exact if (r.get('what the scan shows') or r.get('why','')).startswith('C3 IV notation family ')]
            glyph=[r for r in exact if r not in notation]
            assert exact==glyph+notation,'The actual beta phase precedes the notation phases.'
            middle=inverse_file(text,notation) if notation else text
            old=inverse_file(middle,glyph) if glyph else middle
            assert sha(old)==initial[rel],(ed,rel,'initial source hash')
            replay=forward_file(old,glyph) if glyph else old
            assert replay==middle
            assert (forward_file(replay,notation) if notation else replay)==text
            if exact:
                checked+=1
                result.append({'edition':ed,'file':rel,'initial sha256':initial[rel],'final sha256':sha(text),
                    'exact recorded fragments':len(exact),'inverse recovers initial bytes':True,'forward recovers final bytes':True,
                    'initial SourceLeaf list':re.findall(r'\\SourceLeaf\{\d+\}',old),
                    'final SourceLeaf list':re.findall(r'\\SourceLeaf\{\d+\}',text),
                    'CRLF added':text.count('\r\n')-old.count('\r\n'),'bare LF added':(text.count('\n')-text.count('\r\n'))-(old.count('\n')-old.count('\r\n'))})
                assert result[-1]['initial SourceLeaf list']==result[-1]['final SourceLeaf list']
                assert result[-1]['CRLF added']==(2 if rel.endswith('/common.tex') else 0)
                assert result[-1]['bare LF added']==0
            else:unchanged+=1
        assert set(groups).issubset(files)
        common=next(p for p in beta['files'] if p['edition']==ed and p['macro addition'])
        prior_common=inverse_file(files[common['file']],common['exact_fragments'])
        assert sha(prior_common)==proof['live current preambles'][ed]['common sha256']
        counts=dict(collections.Counter(r['family'] for r in items));assert counts=={'zero-retained':804,'ring-retained':279}
        editions[ed]={'active files':len(files),'changed files reconstructed':checked,'unchanged file hashes retained':unchanged,
            'exact current C3 fragments':len(rows),'lexical residual':counts,
            'current varbeta body uses':sum(t.count(r'\varbeta') for t in files.values())-1,
            'current prime atoms':sum(t.count(r'\prime') for t in files.values()),
            'prime-proof preamble reconstructed by inverse of exact two-line beta macro addition':sha(prior_common)}
        assert editions[ed]['current varbeta body uses']==74 and editions[ed]['current prime atoms']==7067
    receipt={'volume':'IV','scope':'Current IV files only, replaying actual C3 beta, notation and A0005 fragments against the initially recorded active-file hashes. No later-volume admission or proof rerun.',
             'transaction order':['74 bounded beta glyphs and one shared macro per edition','initial braced-zero contour maps','prime1','prime2','prime3','prime4','initial unbraced-zero contour maps','A0005 exact unprinted481 superscript removal'],
             'edition totals':editions,'changed file certificates':result,
             'proof qualification':'The seven-pair node proof predates only the exact beta macro addition. Reversing that addition reconstructs each common.tex proof hash; all prime/phantom bindings and actual atom expressions remain as recorded.'}
    (D/'final_source_certificate.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    event('C3-IV-FINAL-SOURCE-CERTIFICATE','iv_notation','Actual current IV source/English/German files reverse through2861 exact C3 fragments per edition to every initial active-file hash, then replay forward byte-for-byte. The three common.tex proof hashes are recovered by removing only the recorded two-line beta macro addition. G028/final_source_certificate.json gives exact changed-file hashes, unchanged-file counts and current804zero/279ring/7067prime/74varbeta inventories.','computation or formal certificate')
    print(json.dumps(editions,indent=2))

if __name__=='__main__':main()
