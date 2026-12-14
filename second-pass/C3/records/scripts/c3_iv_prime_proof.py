#!/usr/bin/env python3
"""Bounded IV proof: current combined powers and three actual phantom spans.

Earlier simple-prime/zero atom proofs are reused only after live binding checks
in the three current IV preambles.  This script makes no native-image claim.
"""
import hashlib,json,re,subprocess
from pathlib import Path
from c3_records import ROOT,OUT,active_path
from c3_tex_env import environment
from c3_iv_notation import inventory,lexical_candidates,disjoint_replacements,EDITIONS

D=OUT/'knowledge/CHEATSHEET/cases/G028'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def transform(s):
    text='$'+s+'$'
    for r in reversed(disjoint_replacements(text,lexical_candidates(text))):
        text=text[:r['start']]+r['new']+text[r['end']:]
    return text[1:-1]

CASES=[('combined-e-list',r"e^4,e'^4,e''^4"),
       ('combined-e-breaks',r"e^4,\allowbreak e'^4,\allowbreak e''^4"),
       ('combined-m-breaks',r"m^4,\allowbreak m'^4,\allowbreak m''^4"),
       ('combined-epsilon',r"\varepsilon^4,\varepsilon'^4,\varepsilon''^4"),
       ('phantom44-zero',r"\phantom{\frac1{\mathfrak{A}^0}+{}}"),
       ('phantom44-zero-prime',r"\phantom{\frac1{\mathfrak{A}^0}+\frac1{\mathfrak{B}'}+{}}"),
       ('phantom256-zero',r"\phantom{+g^0q^3}")]

BINDINGS=r'''
\makeatletter
\newbox\ProbeMath
\setbox\ProbeMath=\hbox{$x'^4$}
\typeout{C3BIND prime=\meaning\prime}
\typeout{C3BIND active@math@prime=\meaning\active@math@prime}
\typeout{C3BIND prim@s=\meaning\prim@s}
\typeout{C3BIND pr@@@t=\meaning\pr@@@t}
\typeout{C3BIND phantom=\meaning\phantom}
\typeout{C3BIND ph@nt=\meaning\ph@nt}
\typeout{C3BIND mathph@nt=\meaning\mathph@nt}
\typeout{C3BIND finph@nt=\meaning\finph@nt}
\typeout{C3BIND apostrophe-mathcode=\the\mathcode`\'}
\typeout{C3BIND apostrophe-catcode=\the\catcode`\'}
\typeout{C3BIND textfont0=\fontname\textfont0}
\typeout{C3BIND textfont1=\fontname\textfont1}
\typeout{C3BIND textfont2=\fontname\textfont2}
\typeout{C3BIND scriptfont0=\fontname\scriptfont0}
\typeout{C3BIND scriptfont1=\fontname\scriptfont1}
\typeout{C3BIND scriptfont2=\fontname\scriptfont2}
\makeatother
'''
COMPARE=r'''
\newbox\OldMath
\newbox\NewMath
\showboxbreadth=10000
\showboxdepth=1000
\tracingoutput=1
\newcommand{\CompareMath}[3]{%
\setbox\OldMath=\hbox{$#2$}%
\setbox\NewMath=\hbox{$#3$}%
\typeout{C3BOX #1 OLD wd=\the\wd\OldMath; ht=\the\ht\OldMath; dp=\the\dp\OldMath}%
\typeout{C3BOX #1 NEW wd=\the\wd\NewMath; ht=\the\ht\NewMath; dp=\the\dp\NewMath}%
\typeout{C3NODES #1 OLD}%
\shipout\vbox{\hbox{\box\OldMath}}%
\typeout{C3NODES #1 NEW}%
\shipout\vbox{\hbox{\box\NewMath}}%
}
'''

def main():
    records={};actual_combined=[];definition_hits=[];literal_contexts=[]
    pattern=re.compile(r'\\(?:def|gdef|edef|xdef|let)\s*\\(?:prime|prim@s|pr@@@t|active@math@prime|phantom|ph@nt|mathph@nt|finph@nt)(?![A-Za-z@])|\\(?:re)?newcommand\s*\{\\(?:prime|phantom)\}|\\(?:mathcode|catcode|Umathcode)')
    for ed,(base,_,_) in EDITIONS.items():
        files,items,_=inventory(ed)
        for rel,text in files.items():
            for m in pattern.finditer(text):
                definition_hits.append({'edition':ed,'file':rel,'line':text.count('\n',0,m.start())+1,'text':text[m.start():m.start()+150]})
        if ed=='original':
            actual_combined=[{k:x[k] for k in ('file','page','line','old')} for x in items if x['combined superscript']]
            for name,old in CASES:
                hits=[{'file':rel,'start':text.index(old),'line':text.count('\n',0,text.index(old))+1} for rel,text in files.items() if old in text]
                assert len(hits)==1,(name,hits)
                assert files[hits[0]['file']].count(old)==1
                literal_contexts.append({'id':name,'old':old,**hits[0]})
        common=active_path(base+'/common.tex')
        name='prime_morphism' if ed=='original' else 'prime_bindings_'+ed
        tex=D/(name+'.tex')
        body='\n'.join(r'\CompareMath{'+key+'}{'+old+'}{'+transform(old)+'}' for key,old in CASES) if ed=='original' else r'\null'
        tex.write_text(r'\input{'+str(common)+'}\n'+r'\pagestyle{empty}'+'\n'+(COMPARE if ed=='original' else '')+r'\begin{document}'+'\n'+BINDINGS+'\n'+body+'\n'+r'\end{document}'+'\n')
        env=environment();env['max_print_line']='10000'
        run=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error',tex.name],cwd=D,env=env,capture_output=True,text=True)
        (D/(name+'_console.txt')).write_text(run.stdout+run.stderr)
        assert run.returncode==0,(ed,run.stdout[-3000:])
        log=(D/(name+'.log')).read_text(errors='replace')
        bindings=re.findall(r'^C3BIND (.*)$',log,re.M)
        assert len(bindings)==16,(ed,len(bindings))
        records[ed]={'common path':str(common.relative_to(ROOT)),'common sha256':sha(common),'bindings':bindings,'artifacts':{p.name:sha(p) for p in (tex,D/(name+'.log'),D/(name+'.pdf'))}}
    assert not definition_hits,definition_hits
    assert records['original']['bindings']==records['english']['bindings']==records['german']['bindings']
    log=(D/'prime_morphism.log').read_text(errors='replace');results=[]
    for name,old in CASES:
        def nodes(which):
            start=log.index('C3NODES '+name+' '+which);end=log.find('C3NODES ',start+1)
            seg=log[start:end if end>=0 else len(log)]
            a=seg.index('....\\mathon\n')+len('....\\mathon\n');b=seg.index('....\\mathoff',a)
            return seg[a:b].splitlines()
        before,after=nodes('OLD'),nodes('NEW');assert before==after,(name,before,after)
        dims=[re.search(r'^C3BOX '+re.escape(name)+' '+which+r' (.*)$',log,re.M)[1] for which in ('OLD','NEW')]
        assert dims[0]==dims[1],(name,dims)
        results.append({'id':name,'old':old,'new':transform(old),'dimensions':dims[0],'node lines':len(before),'identical node lists':True})
    kernel=Path('/usr/share/texlive/texmf-dist/tex/latex/base/latex.ltx')
    receipt={'scope':'Seven actual IV old/new syntax pairs: four combined-power contexts and three hidden phantom contexts. No native-glyph conclusion follows from this TeX atom proof.',
             'pair count':7,'pairs':results,'actual combined occurrences':len(actual_combined),'source occurrences':actual_combined,
             'exact current source contexts':literal_contexts,
             'live current preambles':records,'current active source override hits':definition_hits,
             'reused simple atom proof':'G025/prime_morphism_receipt.json; identical live IV prime/phantom bindings, apostrophe mathcode/catcode, and math fonts across all three editions are recorded here. Active apostrophe gives one prime atom per stroke and appends any following superscript argument to that same superscript list.',
             'kernel':{'path':str(kernel),'SHA-256':sha(kernel),'prime lines':'14063–14078','phantom lines':'13981–13997'},
             'phantom scope':'44 zero ordinals8/9 and prime ordinal44;256 zero ordinal6. The actual phantom call emits a null box with copied dimensions, proven unchanged in the three exact wrappers; none receives native ink credit.',
             'artifacts':records['original']['artifacts']}
    (D/'prime_morphism_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pair count':7,'actual combined occurrences':len(actual_combined),'bindings identical in three editions':True,'artifacts':receipt['artifacts']},indent=2))

if __name__=='__main__':main()
