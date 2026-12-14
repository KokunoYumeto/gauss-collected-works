"""One bounded Volume III beta transaction, based on two recorded reader pairs.

Default writes a reviewable exact preview only. --apply requires that preview's
current-byte preimages still match. No native reading is claimed by this script.
"""
from collections import defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys
sys.path.insert(0,str(Path(__file__).parent))
from c3_records import OUT,active_path,append_tsv,append_markdown,event
from tex_math_spans import scan
import c3_iii_beta_zero_context as late

D=OUT/'knowledge/CHEATSHEET/cases/G025'
PRIMARY=D/'beta_primary_selection.json'
PLAN=D/'beta_combined_plan.json'
RECEIPT=D/'beta_combined_receipt.json'

def sha(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()

def source_scope(text,page,note=False):
    if note:return (0,len(text))
    start=text.index(r'\SourceLeaf{'+str(page)+'}')
    end=re.search(r'\\SourceLeaf\{\d+\}',text[start+1:])
    return start,start+1+end.start() if end else len(text)

def target_scopes(text,page,note=False):
    if note:return [(0,len(text))]
    markers=list(re.finditer(r'\\SourceLeaf\{(\d+)\}',text));found=[]
    for i,m in enumerate(markers):
        if int(m.group(1))==page:found.append((m.start(),markers[i+1].start() if i+1<len(markers) else len(text)))
    return found or [(0,len(text))]

def target_literal(old,edition,page):
    """Explicit, audited prose-only counterpart maps; no whitespace folding."""
    maps=[]
    if edition=='german':
        if page==121:maps=[(r'\mathrm{etc.}',r'\mathrm{usw.}')]
        if page in (213,246):maps=[(r'\text{etc.}',r'\text{usw.}')]
    if edition=='english' and page==246:maps=[(r'\text{u.\,s.\,w.}',r'\text{etc.}')]
    result=old
    for a,b in maps: result=result.replace(a,b)
    return result,maps

def prepare():
    base=late.prepare();plans={(p['edition'],p['relative']):p for p in base}
    selection=json.loads(PRIMARY.read_text());selected=selection['source spans'];assert sum(s['count'] for s in selected)==38
    for p in base:
        for c in p['changes']:
            c['what the scan shows' if p['edition']=='original' else 'why'] += ' Native primary: iii_pages; second native reader: iii_notation.'
    evidence=[]
    for source in selected:
        page=source['leaf'];raw=active_path(source['file']).read_bytes().decode('utf-8');start=source['start'];old=source['before']
        assert raw[start:start+len(old)]==old,(page,source['line'],'stale original span')
        s0,s1=source_scope(raw,page,'note' in source);spans,probs=scan(raw[s0:s1]);assert not probs
        equals=[s for s in spans if s.group()==old];ordinal=next(i for i,s in enumerate(equals) if s0+s.start()==start)
        for edition,ledger in [('original','CHANGES_ORIGINAL.tsv'),('english','CHANGES_EN.tsv'),('german','CHANGES_DE.tsv')]:
            maps=[]
            if edition=='original':rel=source['file'];absolute=start;before=old
            else:
                expected,maps=target_literal(old,edition,page);matches=[]
                for relcandidate in selection['counterpart input files'][edition][str(page)]:
                    data=active_path(relcandidate).read_bytes().decode('utf-8')
                    for a,b in target_scopes(data,page,'note' in source):
                        targetspans,probs=scan(data[a:b]);assert not probs
                        for sp in targetspans:
                            if sp.group()==expected:matches.append((relcandidate,a+sp.start(),sp.group()))
                assert len(matches)==len(equals),(page,edition,len(matches),len(equals))
                rel,absolute,before=matches[ordinal]
            key=edition,rel
            p=plans.setdefault(key,dict(edition=edition,relative=rel,ledger=ledger,before=active_path(rel).read_bytes().decode('utf-8'),replacements=[],changes=[],pages=defaultdict(int)))
            assert p['before'][absolute:absolute+len(before)]==before
            assert all(a!=absolute for a,_,_ in p['replacements'])
            assert len(re.findall(r'\\beta\b',before))==source['count']
            after=re.sub(r'\\beta\b',lambda _:r'\varbeta',before)
            why=(f"Native scan {page}"+(f", deferred note {source['note']}" if 'note' in source else '')+
                 f": {source['count']} looped beta glyph(s) in the exact math span selected in G025/beta_primary_selection.json. "
                 'Native primary reader: iii_notation; independent native reader: root. The implementation by iii_pages claims no additional native reading. '
                 'Each selected beta control sequence maps to the existing varbeta mathord. Prime tokens, all other atoms, and raw line endings remain fixed.')
            p['changes'].append({'volume':'III','scan page':str(page),'file':rel,'line':str(p['before'][:absolute].count('\n')+1),
              'before':before,'after':after,'kind':'local printed beta glyph correction encountered in native notation witness',
              'what the scan shows' if edition=='original' else 'why':why,'place':source['place']})
            p['replacements'].append((absolute,absolute+len(before),after));p['pages'][str(page)]+=source['count']
            evidence.append({'source file':source['file'],'source start':source['start'],'source line':source['line'],
              'edition':edition,'target file':rel,'target start':absolute,'matching occurrence':ordinal+1,'matching count':len(equals),
              'exact counterpart text substitutions':[{'before':a,'after':b} for a,b in maps],
              'primary native reader':source['primary'],'second native reader':source['checker'],'place':source['place']})
    plans=list(plans.values())
    for p in plans:
        after=p['before']
        for a,b,new in sorted(p['replacements'],reverse=True):after=after[:a]+new+after[b:]
        count=sum(p['pages'].values());assert p['before'].count(r'\beta')-after.count(r'\beta')==count
        assert after.count(r'\varbeta')-p['before'].count(r'\varbeta')==count
        assert p['before'].count('\r\n')==after.count('\r\n')
        assert re.findall(r'\\SourceLeaf\{\d+\}',p['before'])==re.findall(r'\\SourceLeaf\{\d+\}',after)
        positions=[];delta=0
        for a,b,new in sorted(p['replacements']):
            positions.append((a+delta,a+delta+len(new),p['before'][a:b]));delta+=len(new)-(b-a)
        inverse=after
        for a,b,old in sorted(positions,reverse=True):inverse=inverse[:a]+old+inverse[b:]
        assert inverse==p['before'];p['after']=after
    for edition in ('original','english','german'):
        selectedplans=[p for p in plans if p['edition']==edition]
        assert sum(sum(p['pages'].values()) for p in selectedplans)==54
        assert sum(len(p['changes']) for p in selectedplans)==33
    return plans,evidence

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
    plans,mapping=prepare();files=late.serialise(plans)
    info=dict(status='prepared; no edition mutation',glyphs_per_edition=54,math_spans_per_edition=33,
              edition_files=len(plans),files=files,counterpart_mapping=mapping,
              native_reader_scopes=[{'printed positions':16,'primary':'iii_pages','second':'iii_notation','receipt':'SECOND_READ_iii_pages.json'},
                                    {'printed positions':38,'primary':'iii_notation','second':'root','receipt':'beta_primary_selection.json'}],
              exact_glyph_map=r'\beta -> \varbeta; existing single mathord macro, all other bytes fixed')
    if not args.apply:
        PLAN.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
        text=['# Coordinated Volume III beta transaction\n\n',
              'This preview contains 54 printed positions, 33 exact mathematical spans per edition, and 33 edition files. '
              'The exact glyph map is `\\beta` → `\\varbeta`; prime tokens and every other source byte remain fixed. '
              'This section records the preview before edition mutation.\n\n',
              '| Native scope | Printed positions | Primary reader | Independent native reader |\n|---|---:|---|---|\n',
              '| Scans 306, 308, 333, 369, 424 | 16 | iii_pages | iii_notation |\n',
              '| Scans 121, 141, 142, 208, 213, 246; scan 352, note 26 | 38 | iii_notation | root |\n\n',
              'The second group is implemented from the recorded exact selection; iii_pages claims no additional native reading for it. '
              'The source and target fragments, input hashes, explicit counterpart text substitutions, and selected occurrence indices are in '
              '[beta_combined_plan.json](beta_combined_plan.json).\n\n',
              'The counterpart locators use exact mathematical spans. The only cross-language text mappings are the recorded '
              '`\\mathrm{etc.}` to `\\mathrm{usw.}` on scan 121, `\\text{etc.}` to `\\text{usw.}` on scans 213 and 246, '
              'and `\\text{u.\\,s.\\,w.}` to `\\text{etc.}` in the English scan 246 display. Those existing target strings remain unchanged by the glyph repair.\n']
        (D/'BETA_COMBINED_PLAN.md').write_text(''.join(text))
        print(json.dumps({k:info[k] for k in ['status','glyphs_per_edition','math_spans_per_edition','edition_files']},indent=2));return
    saved=json.loads(PLAN.read_text());assert saved==info,'Prepared plan no longer matches current bytes.'
    assert not RECEIPT.exists(),'Combined transaction already has an application receipt.'
    for p in plans:assert active_path(p['relative']).read_bytes().decode('utf-8')==p['before']
    for p in plans:
        target=OUT/'repo'/p['relative'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p['after'].encode('utf-8'))
    for ledger in ['CHANGES_ORIGINAL.tsv','CHANGES_EN.tsv','CHANGES_DE.tsv']:
        append_tsv(ledger,[c for p in plans if p['ledger']==ledger for c in p['changes']])
    info['status']='applied; independent current-byte inspection pending';RECEIPT.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    append_markdown('knowledge/CHEATSHEET/cases/G025/BETA_COMBINED_PLAN.md',
      '\n## Application receipt\n\nApplied 99 exact math-span rows, containing 162 glyph replacements across the three editions. '
      'All 33 file preimages and reverse replacements were checked. Raw CRLF counts and SourceLeaf sequences are fixed. '
      'Independent inspection of the current after-spans is pending.\n')
    event('C3-III-BETA-COMBINED','iii_pages',
      'Applied the coordinated 54 printed beta positions in each edition: 16 read by iii_pages and iii_notation; '
      '38 read by iii_notation and root. G025/beta_combined_receipt.json supplies 99 exact math-span rows, '
      '33 file preimage/after hashes, and the literal counterpart mappings. The only source mutation is beta to varbeta. '
      'Per-span primary place IDs are P0758, P0523 and P0522. Independent current-byte inspection is pending.',kind='targeted proof check')
    print(json.dumps({k:info[k] for k in ['status','glyphs_per_edition','math_spans_per_edition','edition_files']},indent=2))

if __name__=='__main__':main()
