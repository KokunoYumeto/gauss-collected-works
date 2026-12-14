"""Apply the two additional native beta readings found during the II PDF review."""
import hashlib
import json
from c3_records import OUT, active_path, append_tsv, append_markdown, event, read_tsv, update_row
from tex_math_spans import scan

case = OUT / 'knowledge/CHEATSHEET/cases/G021'
receipt_path = case / 'beta353_receipt.json'
assert not receipt_path.exists(), 'This exact transaction has already been applied.'
specs = [
 ('original','original-language/volume-II/sections/biquadratic_351_355.tex','CHANGES_ORIGINAL.tsv'),
 ('english','translations/volume_II/english/sections/postbiquad_IV_1_5.tex','CHANGES_EN.tsv'),
 ('german','translations/volume_II/german/sections/postbiquad_IV_1_5.tex','CHANGES_DE.tsv')
]
old_parts = [r'\beta\xi&=-Bx+bX=Ay-aY', r'\beta\eta&=-Ax+aX=-By+bY']
plans = []
for edition, relative, ledger in specs:
    before = active_path(relative).read_bytes().decode('utf-8')
    start = before.index(r'\SourceLeaf{353}')
    end = before.index(r'\SourceLeaf{354}',start)
    spans, problems = scan(before[start:end])
    assert not problems
    found = [s for s in spans if all(p in s.group() for p in old_parts)]
    assert len(found) == 1
    span = found[0]; old = span.group()
    assert old.count(r'\beta') == 2
    new = old.replace(r'\beta', r'\varbeta')
    a,b = start+span.start(),start+span.end()
    after = before[:a]+new+before[b:]
    assert after.count(r'\varbeta')-before.count(r'\varbeta') == 2
    assert before.count(r'\beta')-after.count(r'\beta') == 2
    assert after[:a]+old+after[a+len(new):] == before
    plans.append(dict(edition=edition,file=relative,ledger=ledger,before=before,after=after,
                      old=old,new=new,line=before[:a].count('\n')+1))

receipt = {'primary reader':'ii_pages','second reader':'root','source leaf':353,
 'native image':'knowledge/CHEATSHEET/cases/G021/II353-top-left-second.png',
 'native SHA-256':hashlib.sha256((case/'II353-top-left-second.png').read_bytes()).hexdigest(),
 'reading':r'The two leading signs before \(\xi\) and \(\eta\) have a curled upper head and closed lower bowl. Their exact mapping is \(\beta\xi\mapsto\varbeta\xi\) and \(\beta\eta\mapsto\varbeta\eta\), retaining every other atom in the aligned display.',
 'scope':'Only the two complete leading beta signs in the four-identity display on native353.',
 'files':[]}
for p in plans:
    target=OUT/'repo'/p['file'];target.write_bytes(p['after'].encode('utf-8'))
    row={'volume':'II','scan page':'353','file':p['file'],'line':str(p['line']),
         'before':p['old'],'after':p['new'],'kind':'source glyph correction' if p['edition']=='original' else 'source-reading counterpart',
         'what the scan shows' if p['edition']=='original' else 'why':receipt['reading']+' Independently opened by ii_pages and root.','place':'P0755'}
    append_tsv(p['ledger'],row)
    append_tsv('NOTATION_APPLIED.tsv',{'volume':'II','edition':p['edition'],'section':'postbiquadratic IV: two leading beta signs in the native353 identity display',
        'printed sign':'curled upper head and closed lower bowl before the two named Greek variables','the scan pages looked at':'353',
        'the LaTeX form':r'\varbeta','the row of NOTATION.tsv':'N102','occurrences changed':'2','place ids':'P0755 P0753 P0754'})
    changed=next(r for r in read_tsv('CHANGED_FILES.tsv') if r['path']=='repo/'+p['file'])
    update_row('CHANGED_FILES.tsv','path','repo/'+p['file'],{'why':changed['why']+'; two additional native353 looped beta signs found in the rendered review'})
    receipt['files'].append({'edition':p['edition'],'file':p['file'],'line':p['line'],
        'before SHA-256':hashlib.sha256(p['before'].encode()).hexdigest(),'after SHA-256':hashlib.sha256(p['after'].encode()).hexdigest(),
        'before':p['old'],'after':p['new'],'glyph changes':2,'math fragments':1,'inverse exact':True})
receipt_path.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
append_markdown('knowledge/CHEATSHEET/cases/G021/case.md','\n## Additional native353 reading during PDF comparison\n\n'+receipt['reading']+' The two positions were independently opened by ii_pages and root. The exact three-edition transaction, hashes and source crop are recorded in beta353_receipt.json. This adds two glyph changes in one math fragment to each edition.\n')
event('C3-II-BETA353-ROOT','root',receipt['reading']+' Root actually reopened the native crop after ii_pages reported the two signs during the required English PDF comparison. Applied two glyph changes in one exact display fragment per edition; current rebuild/review remains pending.')
append_markdown('OPEN_DECISIONS.md','\n- Volume II rendered review, native353: ii_pages directly encountered two looped beta signs in the required crop before '+r'\(\xi\) and \(\eta\)'+'. Root independently opened that crop and confirmed both. The correction is confined to these two positions and their three edition counterparts under P0755, with a new N102 application record. Previous PDF reviews retain their exact historical hashes; the rebuilt affected bands will be compared again.\n')
print('Applied native353: 2 beta glyphs / 1 exact math fragment in each of 3 editions.')
