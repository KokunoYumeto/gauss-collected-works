#!/usr/bin/env python3
"""Read-only VI physical notation inventory with exact custom note call provenance."""
import collections
import hashlib
import json
import re

from c3_records import ROOT, OUT, active_path
from c3_i_notation import group_end
from tex_math_spans import scan
import c3_iii_notation as _walker
from c3_iii_notation import lexical_candidates

WORKER = 'vi_notation'
CASE = OUT / 'knowledge/CHEATSHEET/cases/G030'
EDITIONS = {
    'original': ('original-language/volume-VI/edition-20261114', 'source.tex', 'CHANGES_ORIGINAL.tsv'),
    'english': ('translations/volume_VI/english', 'main.tex', 'CHANGES_EN.tsv'),
    'german': ('translations/volume_VI/german', 'main.tex', 'CHANGES_DE.tsv'),
}
NOTE = re.compile(r'\\expandafter\\(?:gdef|def)\\csname\s+HistoricalNoteText(\d+)\\endcsname\s*\{')
EVENT = re.compile(
    r'\\SourceLeaf\{(?P<leaf>\d+)\}'
    r'|\\(?:input|include)\s*\{(?P<input>[^{}]+)\}'
    r'|\\(?:HistoricalNote(?:Double)?|GaussVIPageNote\{\d+\})\{(?P<call>\d+)\}'
    r'|\\csname\s+HistoricalNoteText(?P<direct>\d+)\\endcsname'
    r'|\\(?P<phase>begin|end)\{document\}')

# These argument maps are literal readings of the reached local definitions.
# Each selected argument is inserted between math delimiters by that definition.
MATH_ARGUMENTS={
    'GaussVIOpposition':(4,(3,4)),
    'GaussVIPalladisDifference':(2,(1,2)),
    'GaussVIPoliEquationRow':(4,(3,4)),
    'GaussVIPoliAligned':(1,(1,)),
    'GaussVIPoliSingle':(2,(2,)),
    'GaussVIPoliEquation':(3,(2,3)),
    'GaussVIAngle':(6,(1,2,3,4,5,6)),
    'GaussVIError':(2,(1,2)),
    'PallasOpposition':(3,(2,3)),
    'PallasDifference':(2,(1,2)),
    'GaussVIPoliDifferential':(3,(2,3)),
}


def emitted_candidates(text):
    result=lexical_candidates(text)
    definitions=[]
    maps=dict(MATH_ARGUMENTS)
    for m in re.finditer(r'\\(?:newcommand|renewcommand|providecommand)\{\\([A-Za-z]+)\}(?:\[(\d+)\])?\s*\{',text):
        end=group_end(text,m.end()-1);definitions.append((m.start(),end))
        if m[1]=='GaussVIPoliLabel':
            count=int(m[2]);assert count in (2,3)
            maps[m[1]]=(count,(count,))
    keys={r['start'] for r in result}
    for name,(argc,selected) in maps.items():
        for m in re.finditer(r'\\'+name+r'(?![A-Za-z@])',text):
            if any(a<=m.start()<b for a,b in definitions):continue
            j=m.end();args=[]
            for number in range(1,argc+1):
                while j<len(text) and text[j].isspace():j+=1
                assert text[j]=='{',(name,j,text[j:j+30])
                end=group_end(text,j);args.append((j+1,end-1));j=end
            for number in selected:
                a,b=args[number-1];argument=text[a:b]
                if not argument.strip() or not _walker.TOKENS.search(argument):continue
                if '$' in argument or r'\[' in argument or r'\(' in argument:
                    # Literal math in an already boxed argument is independently
                    # scanned above. No new virtual nesting is silently assumed.
                    continue
                for r in lexical_candidates('$'+argument+'$'):
                    shift=a-1
                    for field in ['start','end','prime end','argument start','argument end']:
                        if r[field] is not None:r[field]+=shift
                    if r['start'] in keys:continue
                    r['math start'],r['math end']=a,b
                    r['line']=text.count('\n',0,r['start'])+1
                    r['math-emitting call']={'macro':name,'argument':number,
                        'call start':m.start(),'call end':j,'argument start':a,'argument end':b,
                        'exact invocation':text[m.start():j]}
                    result.append(r);keys.add(r['start'])
    return sorted(result,key=lambda r:r['start'])


def inventory(edition, overrides=None):
    previous = (_walker.EDITIONS, _walker.NOTE, _walker.EVENT, _walker.lexical_candidates)
    _walker.EDITIONS, _walker.NOTE, _walker.EVENT = EDITIONS, NOTE, EVENT
    _walker.lexical_candidates=emitted_candidates
    try:
        files, items, notes = _walker.inventory(edition, overrides)
    finally:
        _walker.EDITIONS, _walker.NOTE, _walker.EVENT, _walker.lexical_candidates = previous
    for note in notes:
        for call in note['calls']:
            special = re.fullmatch(r'\\GaussVIPageNote\{(\d+)\}\{(\d+)\}', call['command'])
            if special:
                assert int(special[1]) == call['source leaf']
                assert int(special[2]) == note['note']
                call['custom emission map'] = 'Argument2 selects HistoricalNoteText; argument1 supplies the native-note anchor. The exact local definition is recorded in the inventory.'
    return files, items, notes


def main():
    CASE.mkdir(parents=True, exist_ok=True)
    result = {}
    for edition in EDITIONS:
        files, items, notes = inventory(edition)
        phantoms = {}
        wrapper_defs = []
        generic_candidate_defs = []
        for path, text in files.items():
            ranges = []
            for match in re.finditer(r'\\(?P<macro>phantom|hphantom|vphantom)\s*\{', text):
                end = group_end(text, match.end()-1)
                ranges.append({'macro': match['macro'], 'start': match.start(), 'end': end,
                               'argument start': match.end(), 'argument end': end-1,
                               'exact invocation': text[match.start():end]})
            phantoms[path] = ranges
            for match in re.finditer(r'\\newcommand\{\\GaussVIPageNote\}\[2\]\s*\{', text):
                end = group_end(text, match.end()-1)
                wrapper_defs.append({'file': path, 'start': match.start(), 'end': end,
                    'exact definition': text[match.start():end],
                    'source SHA-256': hashlib.sha256(text.encode()).hexdigest()})
            for match in re.finditer(r'\\(?:newcommand|renewcommand|providecommand)\s*\{?\\[A-Za-z@]+\}?\s*(?:\[[^\]]*\])?\s*(?:\[[^\]]*\])?\s*\{', text):
                end = group_end(text, match.end()-1)
                members = [x for x in items if x['file']==path and match.start()<=x['start']<end]
                if members:
                    generic_candidate_defs.append({'file': path,'start': match.start(),'end':end,
                        'exact definition':text[match.start():end],
                        'candidate offsets':[x['start'] for x in members],
                        'status':'Requires explicit emitting-call review before any native-glyph claim.'})
        ordinals = collections.Counter()
        for item in items:
            category = 'raised sign' if item['family'].startswith(('zero','ring')) else 'prime'
            ordinals[item['page'], category] += 1
            item['leaf kind ordinal'] = ordinals[item['page'], category]
            text = files[item['file']]
            item['math span'] = text[item['math start']:item['math end']]
            item['local context'] = text[max(item['math start'],item['start']-80):min(item['math end'],item['end']+80)]
            wrappers = [p for p in phantoms[item['file']] if p['argument start']<=item['start']<p['argument end']]
            item['phantom wrappers'] = wrappers
            item['emits its glyphs'] = not bool(wrappers)
            item['visibility basis'] = ('Actual phantom argument: dimension input only, no native ink credit.' if wrappers else
                'No enclosing phantom argument; exact call provenance is retained for deferred note tokens. Actual native contour still requires reading.')
        explicit = []
        spellings = []
        for path,text in files.items():
            maths,problems = scan(text)
            assert not problems
            for math in maths:
                for match in re.finditer(r'\\(?:prime|circ)(?![A-Za-z@])|[°′″‴]',math.group()):
                    explicit.append({'file':path,'start':math.start()+match.start(),'token':match.group(),'math span':math.group()})
                for match in re.finditer(r'\^\s+(?:0|\\circ(?![A-Za-z@]))|\^\{\s*0\s*\}',math.group()):
                    spellings.append({'file':path,'start':math.start()+match.start(),'token':match.group()})
        result[edition] = {
            'scope':'Recursively reached physical inputs in actual order. Each token is counted at its physical location; deferred note calls are recorded separately. Lexical families do not supply printed contours.',
            'files':[{'file':path,'SHA-256':hashlib.sha256(text.encode()).hexdigest()} for path,text in files.items()],
            'counts':dict(collections.Counter(x['family'] for x in items)),
            'emitting candidate counts':dict(collections.Counter(x['family'] for x in items if x['emits its glyphs'])),
            'phantom candidate counts':dict(collections.Counter(x['family'] for x in items if not x['emits its glyphs'])),
            'occurrences':items,'note definitions':notes,'custom note wrapper definitions':wrapper_defs,
            'other candidate-bearing command definitions requiring call review':generic_candidate_defs,
            'explicit prime-circle or Unicode tokens':explicit,'whitespace or braced-zero spellings':spellings,
        }
        print(edition,len(files),result[edition]['counts'],'candidate notes',sum(bool(n.get('candidates')) for n in notes),
              'other command definitions',len(generic_candidate_defs),'phantoms',result[edition]['phantom candidate counts'])
    target=CASE/'initial_inventory.json'
    assert not target.exists(),'Historical initial inventory already exists; preserve it.'
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    original=result['original']['occurrences']
    zeros=[x for x in original if x['family'].startswith(('zero','ring'))]
    leaves={}
    for x in zeros:leaves.setdefault(str(x['page']),[]).append(x)
    context={'volume':'VI','unique raised-sign positions':len(zeros),'unique leaves':len(leaves),
             'emitting candidate positions':sum(x['emits its glyphs'] for x in zeros),
             'phantom positions':sum(not x['emits its glyphs'] for x in zeros),
             'scope':'Exact original physical raised-sign tokens with full mathematical spans and body/note call provenance. Native contours and target pairing remain to be decided.',
             'leaves':leaves}
    (CASE/'raised_sign_candidates.json').write_text(json.dumps(context,ensure_ascii=False,indent=2)+'\n')
    md=['# Volume VI raised-sign candidate locations','',context['scope'],'',
        '| Source leaf | Physical positions | Emitting candidates | Source files |','|---|---:|---:|---|']
    for page,rows in leaves.items():
        md.append('| '+page+' | '+str(len(rows))+' | '+str(sum(x['emits its glyphs'] for x in rows))+' | '+', '.join(sorted(set(x['file'].rsplit('/',1)[1] for x in rows)))+' |')
    (CASE/'RAISED_SIGN_CANDIDATES.md').write_text('\n'.join(md)+'\n')
    print('original raised',len(zeros),'leaves',len(leaves),'emitting',context['emitting candidate positions'])


if __name__=='__main__':main()
