#!/usr/bin/env python3
"""Apply the bounded source302 two-prime reading in its two target cells."""
import hashlib
import json
import re

from c3_records import OUT, active_path, append_tsv, event, read_tsv
from c3_i_notation import inverse_file, forward_file, record_changed

CASE=OUT/'knowledge/CHEATSHEET/cases/G030'
RECEIPT=CASE/'a0018_receipt.json'
sha=lambda b:hashlib.sha256(b).hexdigest()


def main():
    assert not RECEIPT.exists()
    assert not any(r['id']=='A0018' for r in read_tsv('PLACES_DONE.tsv'))
    images=[]
    for name in ['VI302-motion-primary-native.png','VI302-motion-grey-native.png']:
        p=CASE/name
        images.append({'file':str(p.relative_to(OUT)),'SHA-256':sha(p.read_bytes())})
    source='original-language/volume-VI/edition-20261114/sections/lindenau_comet_301b_304a.tex'
    original=active_path(source).read_bytes()
    assert original.count(b"$770''2143$")==1
    plans=[]
    for ed,ledger in [('english','CHANGES_EN.tsv'),('german','CHANGES_DE.tsv')]:
        rel=f'translations/volume_VI/{ed}/sections/lindenau_301b_303a.tex'
        pre=active_path(rel).read_bytes();text=pre.decode()
        old=r'$770^{.}2143$';new=r'$770^{\prime\prime}2143$'
        assert text.count(old)==1
        offset=text.index(old);line=text[:offset].count('\n')+1
        post=text[:offset]+new+text[offset+len(old):]
        assert post.count('\r\n')==text.count('\r\n')
        assert post.count('\n')==text.count('\n')
        assert re.findall(r'\\SourceLeaf\{\d+\}',post)==re.findall(r'\\SourceLeaf\{\d+\}',text)
        row={'volume':'VI','scan page':'302','file':rel,'line':str(line),
             'before':old,'after':new,'kind':'local transcription',
             'why':r'A0018: principal source302 has only a small detached high trace after770; matched grey shows two separated oblique strokes before2143. Root and vi_notation independently opened both witnesses. Restore the exact two-prime atom list \(770^{\prime\prime}2143\) in this '+ed+' cell. The original source already carries two apostrophes. G030/a0018_receipt.json records the bounded fragment and whole-file inverse.',
             'place':'A0018'}
        assert inverse_file(post,[row])==text
        assert forward_file(text,[row])==post
        plans.append({'edition':ed,'file':rel,'ledger':ledger,'line':line,
                      'before SHA-256':sha(pre),'after SHA-256':sha(post.encode()),
                      'character offset':offset,'byte offset':len(text[:offset].encode()),
                      'exact fragment':row,'inverse recovers preimage':True,
                      'forward recovers after bytes':True,'SourceLeaf sequence unchanged':True,
                      'line endings unchanged':True,'_after':post})
    for p in plans:
        assert sha(active_path(p['file']).read_bytes())==p['before SHA-256']
        target=OUT/'repo'/p['file'];target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(p['_after'].encode())
        assert sha(target.read_bytes())==p['after SHA-256']
        record_changed(p['file'],'A0018 source302 two-prime motion value, settled by matched grey witness')
        append_tsv(p['ledger'],p['exact fragment'])
    receipt={'place':'A0018','volume':'VI','source leaf':302,
             'primary reader':'root','independent reader and author':'vi_notation',
             'witness finding':'Principal has a small detached high trace; matched grey has two separate oblique strokes. The two-prime reading is selected from the clearer grey witness, with the principal ambiguity retained explicitly.',
             'native images':images,'root crop map':'knowledge/CHEATSHEET/cases/G030/a0018_root_native_crops.json',
             'original unchanged source':source,'original SHA-256':sha(original),
             'original exact existing cell':"$770''2143$",
             'files':[{k:v for k,v in p.items() if not k.startswith('_')} for p in plans]}
    RECEIPT.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    first=plans[0]
    append_tsv('PLACES_ADDED_BY_RUN.tsv',{'id':'A0018','volume':'VI','scan page':'302',
        'file (under repo/)':'repo/'+first['file'],'line':str(first['line']),
        'kind':'local transcription: prime count settled by matched witness',
        'what the note says':r'Both targets have \(770^{.}2143\); original has two apostrophes. Principal ink is a high trace, whereas matched grey shows two oblique prime strokes.',
        'note file':'out/knowledge/CHEATSHEET/cases/G030/case.md'})
    append_tsv('PLACES_DONE.tsv',{'id':'A0018','volume':'VI','scan page':'302',
        'file (under repo/)':'repo/'+first['file'],'line':str(first['line']),
        'what the scan shows':r'Root and vi_notation independently opened G030/VI302-motion-primary-native.png and VI302-motion-grey-native.png. The principal has only a small detached high trace after770; grey has two separate oblique strokes at staggered heights. Both target cells now read \(770^{\prime\prime}2143\); the original two-apostrophe cell is unchanged by this bounded transaction. Exact fragments, input/output hashes and inverse replay are in G030/a0018_receipt.json.',
        'outcome':'settled by the second witness','translations':'carried into English and German',
        'read by':'root','checked by':'vi_notation'})
    append_tsv('VARIANTS.tsv',{'volume':'VI','scan page':'302','place':'daily tropical motion770…2143',
        'principal visible':'Small detached high trace after770; two oblique strokes cannot be counted in this principal crop.',
        'other witness':'Matched grey VI copy; exact source and crop mapping in G030/a0018_root_native_crops.json.',
        'other reading':'Two separate oblique strokes at staggered heights after770, before2143.',
        'decision':r'Select \(770^{\prime\prime}2143\) from the clearer grey witness; preserve principal ambiguity in this record. Repair only the two target raised-period cells.',
        'place id':'A0018'})
    event('A0018','vi_notation','Applied only the English and German source302 daily-motion cells, raised period to two explicit prime atoms. Both native witnesses were independently opened by root and vi_notation. Exact two-file forward/inverse replay, SourceLeaf and raw line-ending guards pass; G030/a0018_receipt.json binds the actual before/after hashes. Original two-apostrophe cell unchanged by this step.','computation or formal certificate')
    print('A0018: two target cells applied; source bytes stable outside those exact fragments')


if __name__=='__main__':main()
