"""Volume VIII exact active-source inventory; lexical scope is distinct from native decisions."""
import bisect
import collections
import hashlib
import json
import pathlib
import re
import sys
sys.path.insert(0,'out/scripts')
from c3_records import active_path
from c3_i_notation import read_source, group_end, excluded_math_ranges, COMMAND
from c3_iii_notation import TOKENS
from tex_math_spans import scan, REVISION

BASES={'original':'original-language/volume-VIII',
       'english':'translations/volume_VIII/english',
       'german':'translations/volume_VIII/german'}
TOKEN = re.compile(TOKENS.pattern + r'|(?:\\prime(?![A-Za-z@]))+')
PHANTOM = re.compile(r'\\(?:[hv]?phantom|smash|mathrlap|mathllap|mathclap)\s*\{')
DEFINE = re.compile(r'\\(?P<kind>newcommand|renewcommand|providecommand|DeclareRobustCommand)\*?\s*(?:\{\s*(?P<braced>\\[A-Za-z@]+)\s*\}|(?P<bare>\\[A-Za-z@]+))|\\(?P<defkind>def|gdef|edef|xdef)\s*(?P<defname>\\[A-Za-z@]+)')
LEAF=re.compile(r'\\SourceLeaf\{(\d+)\}')
INCLUDE=re.compile(r'\\(?:input|include)\s*\{([^{}]+)\}')
def digest(s):return hashlib.sha256(s).hexdigest()

def comment_ranges(s):
    a=[];i=0
    while i<len(s):
        if s[i]=='\\':
            m=COMMAND.match(s,i);i=m.end() if m else i+1
        elif s[i]=='%':
            j=s.find('\n',i);j=len(s) if j<0 else j
            a.append((i,j));i=j
        else:i+=1
    return a
def inside(i,ranges):return next((r for r in ranges if r[0]<=i<r[1]),None)

def definitions(text):
    out=[]
    comments=comment_ranges(text)
    for m in DEFINE.finditer(text):
        if inside(m.start(),comments):continue
        p=m.end()
        if m['defkind']:
            p=text.find('{',p)
        else:
            while p<len(text):
                if text[p].isspace():p+=1
                elif text[p]=='[':
                    q=text.find(']',p+1)
                    if q<0:break
                    p=q+1
                else:break
        if p<0 or p>=len(text) or text[p]!='{':continue
        try:e=group_end(text,p)
        except ValueError:continue
        out.append(dict(start=m.start(),end=e,body_start=p+1,body_end=e-1,
                        name=m['braced'] or m['bare'] or m['defname'],
                        body=text[p+1:e-1]))
    return out

def inventory(edition,base):
    spec=json.loads(active_path(base+'/volume.json').read_text())
    result={'parts':[],'files':{},'issues':[]}
    for part in spec['parts']:
        proot=pathlib.PurePosixPath(base)/'parts'/part['id']
        segments=[];pieces=[];offset=0;stack=[];graph=[]
        def append(s,rel,source_start):
            nonlocal offset
            if not s:return
            segments.append((offset,offset+len(s),rel,source_start))
            pieces.append(s);offset+=len(s)
        def walk(rel):
            if rel in stack:raise ValueError(('input cycle',stack,rel))
            stack.append(rel)
            path=active_path(rel);data=path.read_bytes();s=data.decode('utf-8')
            result['files'][rel]={'sha256':digest(data),'bytes':len(data),'active_path':str(path)}
            comments=comment_ranges(s);last=0
            for m in INCLUDE.finditer(s):
                if inside(m.start(),comments):continue
                name=m[1]
                if '#' in name or '\\' in name:
                    result['issues'].append({'part':part['id'],'file':rel,'dynamic_input':name})
                    continue
                child=str(proot/(name if name.endswith('.tex') else name+'.tex'))
                if not active_path(child).exists():
                    result['issues'].append({'part':part['id'],'file':rel,'missing_input':child})
                    continue
                append(s[last:m.start()],rel,last)
                graph.append({'from':rel,'line':s.count('\n',0,m.start())+1,'to':child})
                walk(child);last=m.end()
            append(s[last:],rel,last);stack.pop()
        walk(str(proot/part['main']))
        text=''.join(pieces);starts=[z[0] for z in segments]
        def locate(pos):
            j=bisect.bisect_right(starts,pos)-1
            a,b,rel,source_start=segments[j]
            physical=source_start+pos-a
            source=read_source(active_path(rel))
            marks=[(m.start(),int(m[1])) for m in LEAF.finditer(text[:pos+1])]
            page=marks[-1][1] if marks else None
            return dict(file=rel,line=source.count('\n',0,physical)+1,offset=physical,page=page)
        defs=definitions(text)
        phantom=[]
        for m in PHANTOM.finditer(text):
            try:phantom.append((m.start(),group_end(text,m.end()-1),m.group().split('{')[0].strip()))
            except ValueError:result['issues'].append({'part':part['id'],'bad_phantom':locate(m.start())})
        maths,problems=scan(text)
        result['issues'].extend({'part':part['id'],'math_scan':p,'physical':locate(p['offset'])} for p in problems)
        doc_start=text.find(r'\begin{document}')
        doc_end=text.rfind(r'\end{document}')
        candidates=[];excluded=[]
        for math in maths:
            raw=math.group()
            try:protected=excluded_math_ranges(raw)
            except ValueError as ex:
                result['issues'].append({'part':part['id'],'excluded_range_problem':str(ex),'at':locate(math.start())})
                protected=[]
            for m in TOKEN.finditer(raw):
                pos=math.start()+m.start();token=m.group()
                p=inside(m.start(),protected)
                if p:
                    if p[2]!='text argument':continue
                    excluded.append(dict(**locate(pos),token=token,reason=p[2],context=raw[max(0,m.start()-80):min(len(raw),m.end()+80)]))
                    continue
                definition=next((d for d in defs if d['start']<=pos<d['end']),None)
                ph=inside(pos,phantom)
                family=('p'+str(len(token)) if token.startswith("'") else
                        'zero' if token=='^0' else 'zero-retained' if token=='^{0}' else
                        'ring' if token==r'^\circ' else 'ring-retained' if token==r'^{\circ}' else
                        'prime-brace' if token==r'^\prime' else
                        'explicit-prime-run-'+str(token.count(r'\prime')))
                scope=('macro definition' if definition else 'preamble' if pos<doc_start or pos>=doc_end else
                       'phantom/layout' if ph else 'body literal')
                item=dict(**locate(pos),token=token,family=family,scope=scope,
                          context=raw[max(0,m.start()-80):min(len(raw),m.end()+80)])
                if definition:item['macro']=definition['name']
                if ph:item['layout_macro']=ph[2]
                candidates.append(item)
        macro_contexts=[]
        for d in defs:
            tokens=list(TOKEN.finditer(d['body']))
            if not tokens:continue
            calls=[]
            pattern=re.compile(re.escape(d['name'])+r'(?![A-Za-z@])')
            for m in pattern.finditer(text,doc_start,max(doc_start,doc_end)):
                if any(z['start']<=m.start()<z['end'] for z in defs):continue
                if inside(m.start(),comment_ranges(text)):continue
                calls.append(locate(m.start()))
            macro_contexts.append(dict(**locate(d['start']),name=d['name'],body=d['body'],
                tokens=[m.group() for m in tokens],potential_body_calls=calls,
                scope_note='Lexical definition/call catalog only. No macro expansion or live-scope emission decision was performed.'))
        counts={}
        for scope in sorted({z['scope'] for z in candidates}):
            counts[scope]=dict(collections.Counter(z['family'] for z in candidates if z['scope']==scope))
        presult=dict(id=part['id'],title=part['title'],entrypoint=str(proot/part['main']),input_graph=graph,
                     expanded_sha256=digest(text.encode('utf-8')),counts=counts,candidates=candidates,
                     protected_text_candidates=excluded,macro_contexts=macro_contexts,
                     phantom_contexts=[dict(**locate(a),macro=c,source=text[a:b]) for a,b,c in phantom])
        result['parts'].append(presult)
    result['counts_by_scope']={scope:dict(collections.Counter(z['family'] for p in result['parts'] for z in p['candidates'] if z['scope']==scope))
                              for scope in ['body literal','phantom/layout','macro definition','preamble']}
    return result

if __name__=='__main__':
    result={'scope':'Read-only lexical inventory of active VIII input graphs. No native interpretation, notation decision or source modification.',
            'parser_revision':REVISION,'editions':{}}
    for edition,base in BASES.items():
        result['editions'][edition]=inventory(edition,base)
        d=result['editions'][edition]
        print(edition,len(d['files']),d['counts_by_scope'],'issues',len(d['issues']))
    path=pathlib.Path('out/knowledge/CHEATSHEET/cases/G081/source_inventory.json')
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(path,digest(path.read_bytes()))
