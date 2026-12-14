"""Bounded glyph repairs from the 37 later Volume III zero/ring witnesses.

Default invocation writes only a concrete plan. --apply requires the saved plan
preimage to match current edition bytes and changes only the named math spans.
"""
from collections import defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).parent))
from c3_records import OUT, active_path, append_tsv, append_markdown, event
from tex_math_spans import scan

PLACE = 'P0758'
KIND = 'local printed beta glyph correction encountered in zero/ring witness'
CASE = 'knowledge/CHEATSHEET/cases/G025/'
GROUPS = [
    dict(page=306, source='nachlass_interpolation_302_311.tex', target='interpolation20_21_304_307.tex',
         expected=1, crops=['III306-middle-left-iii-pages.png','III306-middle-right-iii-pages.png'],
         selectors=[(r'\alpha^m\cos mx+\beta^m\sin mx',1,'the coefficient in the post-terminos paragraph')]),
    dict(page=308, source='nachlass_interpolation_302_311.tex', target='interpolation22_23_307_310.tex',
         expected=3, crops=['III308-middle-left-iii-pages.png','III308-middle-right-iii-pages.png'],
         selectors=[(r'&2^{2m-1}i^{2m}',1,'the coefficient in the first product expression'),
                    (r'&=-i^{2m}\sin m(t-a)',2,'the two following transformation coefficients')]),
    dict(page=333, source='nachlass_interpolation_332_341.tex', target='interpolation39_40_331_334.tex',
         expected=4, crops=['III333-middle-left-iii-pages.png','III333-middle-right-iii-pages.png','III333-middle-grey-iii-pages.png'],
         selectors=[(r'\delta^m=\beta^m-\beta^{3m}',4,'the four beta powers in the delta-m expression')]),
    dict(page=369, source='attraction_agm_362_371.tex', target='attraction_review_366_369.tex',
         expected=2, crops=['III369-top-left-iii-pages.png','III369-top-right-iii-pages.png'],
         selectors=[(r'm=\surd(\alpha+\beta)',1,'the beta in the definition of m'),
                    (r'n=\surd(\alpha-\beta)',1,'the beta in the definition of n')]),
    dict(page=424, source='lemn_422_431.tex', target='CURVA_TITLE1_3_422_424.tex',
         expected=6, crops=['III424-case1-left-iii-pages.png','III424-case1-right-iii-pages.png',
                            'III424-case2-left-iii-pages.png','III424-case2-right-iii-pages.png'],
         selectors=[(r'\alpha+\beta+\gamma=180',1,'the beta in the first case heading'),
                    (r'\sin\operatorname{lemn}\beta=\operatorname{tang}b',2,'the two beta arguments in the first case definitions'),
                    (r'\alpha+\beta+\gamma=90',1,'the beta in the second case heading'),
                    (r'\sin\operatorname{lemn}\beta=\cos b',2,'the two beta arguments in the second case definitions')]),
]

def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def prepare():
    plans = {}
    for edition, ledger in [('original','CHANGES_ORIGINAL.tsv'),('english','CHANGES_EN.tsv'),('german','CHANGES_DE.tsv')]:
        for group in GROUPS:
            rel = ('original-language/volume-III/sections/' + group['source'] if edition == 'original'
                   else 'translations/volume_III/' + edition + '/sections/' + group['target'])
            plan = plans.setdefault((edition,rel),dict(edition=edition,relative=rel,ledger=ledger,
                   before=active_path(rel).read_bytes().decode('utf-8'),replacements=[],changes=[],pages=defaultdict(int)))
            text = plan['before']; start = text.index(r'\SourceLeaf{' + str(group['page']) + '}')
            end_marker = re.search(r'\\SourceLeaf\{\d+\}',text[start+1:]); end = start+1+end_marker.start() if end_marker else len(text)
            spans, problems = scan(text[start:end]); assert not problems, problems
            count=0
            for needle, expected, label in group['selectors']:
                matches = [sp for sp in spans if needle in sp.group()]
                assert len(matches)==1,(edition,group['page'],needle,len(matches))
                sp=matches[0];old=sp.group(); assert len(re.findall(r'\\beta\b',old))==expected
                new=re.sub(r'\\beta\b',lambda _:r'\varbeta',old)
                absolute=start+sp.start();assert all(r[0]!=absolute for r in plan['replacements'])
                why=(f"Native scan {group['page']}, {label}: {expected} looped beta glyph(s), independently read by "
                     "iii_pages and iii_notation in " + ', '.join(group['crops']) + '. '
                     'Replace each selected beta control sequence by the existing varbeta mathord. '
                     'All other atoms, delimiters, coefficients, operators, prose, and raw line endings are preserved.')
                plan['changes'].append({'volume':'III','scan page':str(group['page']),'file':rel,
                    'line':str(text[:absolute].count('\n')+1),'before':old,'after':new,'kind':KIND,
                    'what the scan shows' if edition=='original' else 'why':why,'place':PLACE})
                plan['replacements'].append((absolute,start+sp.end(),new));count+=expected
            assert count==group['expected'],(edition,group['page'],count)
            plan['pages'][str(group['page'])]+=count
    for p in plans.values():
        text=p['before']
        for a,b,new in sorted(p['replacements'],reverse=True): text=text[:a]+new+text[b:]
        count=sum(p['pages'].values());assert p['before'].count(r'\beta')-text.count(r'\beta')==count
        assert text.count(r'\varbeta')-p['before'].count(r'\varbeta')==count
        assert p['before'].count('\r\n')==text.count('\r\n')
        assert re.findall(r'\\SourceLeaf\{\d+\}',p['before'])==re.findall(r'\\SourceLeaf\{\d+\}',text)
        # Inverse only the selected final spans, at explicitly tracked shifted offsets.
        inverse=text; delta=0; positions=[]
        for a,b,new in sorted(p['replacements']):
            positions.append((a+delta,a+delta+len(new),p['before'][a:b]));delta+=len(new)-(b-a)
        for a,b,old in sorted(positions,reverse=True): inverse=inverse[:a]+old+inverse[b:]
        assert inverse==p['before']
        p['after']=text
    return list(plans.values())

def serialise(plans):
    return [dict(edition=p['edition'],file=p['relative'],pages=dict(p['pages']),math_spans=len(p['changes']),
            before_sha256=sha(p['before']),after_sha256=sha(p['after']),
            raw_CRLF_before=p['before'].count('\r\n'),raw_CRLF_after=p['after'].count('\r\n'),
            exact_fragments=p['changes']) for p in plans]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    plans=prepare();summary=serialise(plans);path=OUT/CASE/'beta_late_plan.json'
    if not args.apply:
        data=dict(status='prepared; no edition mutation',place=PLACE,groups=GROUPS,files=summary,
                  exact_map=r'\beta -> \varbeta; existing mathord macro, all other bytes fixed')
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
        lines=['# Bounded beta plan from the later Volume III zero/ring witnesses\n\n',
               'Prepared without edition writes. The exact mapping is `\\beta` → `\\varbeta` at the named positions. '
               'The existing macro supplies one mathord glyph; every other token and raw line ending is fixed. '
               'The plan contains 16 printed positions, 10 mathematical spans per edition, and 14 edition files.\n\n',
               '| Native scan | Glyphs | Bounded source context |\n|---|---:|---|\n']
        for g in GROUPS: lines.append(f"| {g['page']} | {g['expected']} | "+'; '.join(s[2] for s in g['selectors'])+' |\n')
        lines.append('\nAll named positions were actually read by iii_pages and iii_notation. The exact original, '
                     'English and German before/after spans and whole-file preimage hashes are in '
                     '[beta_late_plan.json](beta_late_plan.json). Unviewed and clipped glyphs receive no repair.\n')
        (OUT/CASE/'BETA_LATE_PLAN.md').write_text(''.join(lines))
        print(json.dumps(dict(files=len(plans),fragments=sum(len(p['changes']) for p in plans),
              glyphs=sum(sum(p['pages'].values()) for p in plans),status='plan only'),indent=2));return
    saved=json.loads(path.read_text());assert saved['status']=='prepared; no edition mutation'
    assert saved['files']==summary,'Saved plan no longer matches current bytes; regenerate and review.'
    for p in plans: assert active_path(p['relative']).read_bytes().decode('utf-8')==p['before']
    for p in plans:
        target=OUT/'repo'/p['relative'];target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(p['after'].encode('utf-8'));append_tsv(p['ledger'],p['changes'])
    result=dict(status='applied; awaiting independent current-byte inspection',place=PLACE,groups=GROUPS,files=summary)
    (OUT/CASE/'beta_late_receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    append_markdown(CASE+'BETA_LATE_PLAN.md','\n## Application receipt\n\nApplied the 30 exact math-span rows (48 glyph tokens across all three editions). '
                    'Preimage and inverse checks succeeded for all 14 files; the raw CRLF counts and SourceLeaf sequences are fixed. '
                    'The independent reader will inspect the active after-spans before checking the transaction.\n')
    event('C3-III-BETA-LATE-NATIVE','iii_pages',
          'Applied only 16 twice-read looped beta positions per edition under '+PLACE+': scan 306 (1), 308 (3), 333 (4), 369 (2), 424 (6). '
          'G025/beta_late_receipt.json contains 30 exact math spans, 14 preimage/after hashes, and the bounded crop list. '
          'The exact glyph map is beta to the existing varbeta mathord; independent current-byte inspection is pending.',
          kind='targeted proof check')
    print(json.dumps(dict(status='applied',files=len(plans),fragments=30,glyphs=48),indent=2))

if __name__=='__main__':main()
