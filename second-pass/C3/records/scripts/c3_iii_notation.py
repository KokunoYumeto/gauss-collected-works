#!/usr/bin/env python3
"""Read-only III notation inventory with physical note definitions and call sites.

No printed contour is inferred from a lexical family. A note token is counted
once in its physical definition and carries every observed emitting call site.
"""
import collections
import json
import pathlib
import re

from c3_records import ROOT, OUT, active_path
from c3_i_notation import read_source, group_end, excluded_math_ranges, COMMAND
from tex_math_spans import scan
from c3_ii_notation import disjoint_replacements

WORKER = 'iii_notation'
EDITIONS = {
    'original':('original-language/volume-III','source.tex','CHANGES_ORIGINAL.tsv'),
    'english':('translations/volume_III/english','main.tex','CHANGES_EN.tsv'),
    'german':('translations/volume_III/german','main.tex','CHANGES_DE.tsv'),
}
NOTE = re.compile(r'\\expandafter\\def\\csname\s+HistoricalNoteText(\d+)\\endcsname\s*\{')
EVENT = re.compile(
    r'\\SourceLeaf\{(?P<leaf>\d+)\}'
    r'|\\(?:input|include)\s*\{(?P<input>[^{}]+)\}'
    r'|\\HistoricalNote(?:Double)?\{(?P<call>\d+)\}'
    r'|\\csname\s+HistoricalNoteText(?P<direct>\d+)\\endcsname'
    r'|\\(?P<phase>begin|end)\{document\}')


# TeX control words end before a digit as well as punctuation.  The historical
# II regular expression used a Unicode word boundary and missed III239's
# \circ16.  This III-local tokenizer retains the same proven span mapping.
TOKENS = re.compile(r"'+|\^0|\^\{0\}|\^\\circ(?![A-Za-z@])|\^\{\\circ\}|\^\\prime(?![A-Za-z@])")

def lexical_candidates(text):
    maths, problems = scan(text)
    if problems:
        raise ValueError('Malformed math: ' + repr(problems))
    result = []
    for math in maths:
        raw = math.group()
        excluded = excluded_math_ranges(raw)
        for token in TOKENS.finditer(raw):
            protected = [r for r in excluded if r[0] <= token.start() < r[1]]
            if protected:
                if protected[0][2] == 'text argument':
                    raise ValueError('Candidate-shaped literal text needs its own reading: ' + raw)
                continue
            old = token.group()
            start, end = token.span()
            combined = False
            argument_start = argument_end = None
            prime_end = end
            if old.startswith("'"):
                family = 'p' + str(len(old))
                atoms = r'\prime' * len(old)
                if end < len(raw) and raw[end] == '^':
                    j = end + 1
                    while raw[j].isspace():
                        j += 1
                    if raw[j] == '{':
                        stop = group_end(raw, j)
                        argument = raw[j + 1:stop - 1]
                        argument_start, argument_end = j + 1, stop - 1
                    elif raw[j] == '\\':
                        stop = COMMAND.match(raw, j).end()
                        argument = raw[j:stop]
                        argument_start, argument_end = j, stop
                    else:
                        stop, argument = j + 1, raw[j]
                        argument_start, argument_end = j, stop
                    end = stop
                    atoms += (' ' if re.match(r'[A-Za-z@]', argument) else '') + argument
                    combined = True
                same_atoms = '^{' + atoms + '}'
            else:
                family, same_atoms = {
                    '^0': ('zero', '^{0}'), '^{0}': ('zero-retained', '^{0}'),
                    r'^\circ': ('ring', r'^{\circ}'),
                    r'^{\circ}': ('ring-retained', r'^{\circ}'),
                    r'^\prime': ('prime-brace', r'^{\prime}'),
                }[old]
            absolute = math.start() + start
            result.append({'start': absolute, 'end': math.start() + end,
                           'old': raw[start:end], 'same atoms': same_atoms,
                           'family': family, 'combined superscript': combined,
                           'prime end': math.start() + prime_end,
                           'argument start': None if argument_start is None else math.start() + argument_start,
                           'argument end': None if argument_end is None else math.start() + argument_end,
                           'math start': math.start(), 'math end': math.end(),
                           'line': text.count('\n', 0, absolute) + 1})
    return result


def note_definitions(text, relative):
    definitions=[]
    for m in NOTE.finditer(text):
        start=m.end()-1;end=group_end(text,start)
        definitions.append({'note':int(m[1]),'file':relative,
                            'definition start':m.start(),'definition end':end,
                            'body start':start+1,'body end':end-1,
                            'definition line':text.count('\n',0,m.start())+1,
                            'body':text[start+1:end-1],'calls':[]})
    return definitions


def inventory(edition, overrides=None):
    base,main,_=EDITIONS[edition]
    files={};occurrences=[];definitions=[];current_defs={};visiting=set()
    emitted={};active=False

    def walk(relative, leaf=None):
        nonlocal active
        if relative in visiting or relative in files:
            raise ValueError('Repeated physical input needs explicit review: '+relative)
        visiting.add(relative)
        text=overrides[relative] if overrides and relative in overrides else read_source(active_path(relative))
        files[relative]=text
        defs=note_definitions(text,relative)
        comments=[m.span() for m in re.finditer(r'(?<!\\)%[^\r\n]*',text)]
        def inside_definition(pos):
            return next((d for d in defs if d['definition start']<=pos<d['definition end']),None)
        events=[(d['definition start'],'definition',d) for d in defs]
        candidates=lexical_candidates(text)
        for candidate in candidates:
            definition=inside_definition(candidate['start'])
            if definition:
                definition.setdefault('candidates',[]).append(candidate)
            else:
                events.append((candidate['start'],'candidate',candidate))
        for m in EVENT.finditer(text):
            if inside_definition(m.start()) or any(a<=m.start()<b for a,b in comments):
                continue
            data={k:v for k,v in m.groupdict().items() if v is not None}
            kind,value=next(iter(data.items()))
            events.append((m.start(),kind,(value,m)))
        for pos,kind,data in sorted(events,key=lambda e:e[0]):
            if kind=='definition':
                number=data['note']
                assert number not in current_defs,('Note redefinition',edition,number)
                definitions.append(data);current_defs[number]=data
            elif kind=='candidate':
                if not active:
                    raise ValueError(('Unmapped preamble candidate',edition,relative,data))
                assert leaf is not None,(edition,relative,data)
                occurrences.append(dict(data,file=relative,page=leaf,scope='body',calls=[]))
            elif kind=='phase':
                value,_=data;active=value=='begin'
            elif kind=='leaf':
                assert active,(edition,relative,'preamble source marker')
                leaf=int(data[0])
            elif kind=='input':
                child=data[0]
                assert '\\' not in child,('Dynamic input',child)
                if not child.endswith('.tex'):child+='.tex'
                leaf=walk(str(pathlib.PurePosixPath(base)/child),leaf)
            elif kind in ('call','direct'):
                number=int(data[0]);assert active and leaf is not None
                assert number in current_defs,('Undefined note at call',edition,number,relative)
                definition=current_defs[number]
                call={'file':relative,'line':text.count('\n',0,pos)+1,
                      'start':pos,'source leaf':leaf,'command':data[1].group()}
                definition['calls'].append(call)
                for candidate in definition.get('candidates',[]):
                    key=(definition['file'],candidate['start'])
                    if key not in emitted:
                        item=dict(candidate,file=definition['file'],page=leaf,scope='deferred note',
                                  note=number,calls=[])
                        item['definition line']=definition['definition line']
                        emitted[key]=item;occurrences.append(item)
                    emitted[key]['calls'].append(call)
            else:
                raise ValueError(kind)
        visiting.remove(relative)
        return leaf

    walk(base+'/'+main)
    assert not active
    unresolved=[d for d in definitions if d.get('candidates') and not d['calls']]
    assert not unresolved,('Candidate-bearing note is not called',unresolved)
    return files,occurrences,definitions


def main():
    case=OUT/'knowledge/CHEATSHEET/cases/G025';case.mkdir(parents=True,exist_ok=True)
    result={}
    for edition in EDITIONS:
        files,items,notes=inventory(edition)
        result[edition]={'files':list(files),'counts':dict(collections.Counter(r['family'] for r in items)),
                         'counts by scope':{scope:dict(collections.Counter(r['family'] for r in items if r['scope']==scope))
                                            for scope in ['body','deferred note']},
                         'occurrences':items,'note definitions':notes}
        print(edition,len(files),result[edition]['counts by scope'])
    (case/'initial_inventory.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':main()
