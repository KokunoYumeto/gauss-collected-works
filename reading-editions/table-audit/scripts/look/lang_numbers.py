# lang_numbers.py V LEAF ... : multiset of the numbers of a leaf in the three languages (rd/V)
import os
import re,sys,glob,collections
W=os.environ.get('GAUSS_WORK', './'); v=sys.argv[1]; T={}
for q in ('original','english','german'):
    f=glob.glob(W+'rd/%s/*_%s.tex'%(v,q))[0]; T[q]=open(f,encoding='utf-8').read()
def nums(t,l):
    i=t.index('\\SourceLeaf{%d}'%l); m=re.search(r'\\SourceLeaf\{(\d+)\}',t[i+5:]); s=t[i:i+5+m.start()] if m else t[i:]
    s=re.sub(r'\\(?:begin|end|setlength|fontsize|GaussNewcommand|pdfbookmark|hypertarget|zlabel|hspace|vspace|rule|Needspace|multicolumn|cline|fancyhead|GaussVIGathering|includegraphics|renewcommand|addtolength)\*?(?:\[[^\]]*\])?(?:\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\})?','',s) if '--soft' in sys.argv else s
    s=re.sub(r'(?m)(?<!\\)%.*$','',s); s=re.sub(r'\\multicolumn\{\d+\}|\\cline\{[^}]*\}|\\fontsize\{[^}]*\}\{[^}]*\}|\\Needspace\{[^}]*\}|\\setlength\{[^}]*\}\{[^}]*\}|\\\\\[[^\]]*\]|\\hspace\{[^}]*\}|\\vspace\{[^}]*\}|\\rule\{[^}]*\}\{[^}]*\}|p\{[^}]*\}|\\pdfbookmark\[\d\]\{[^}]*\}\{[^}]*\}|\\GaussNewcommand\{[^}]*\}\{[^}]*\}|\\zlabel\{[^}]*\}|\\hypertarget\{[^}]*\}|\{,\}',lambda m:',' if m.group(0)=='{,}' else ' ',s); s=re.sub(r'\[(\d)\]',r'\1',s)
    return collections.Counter(re.findall(r'\d+(?:[.,]\d+)*',s))
for l in map(int,[a for a in sys.argv[2:] if a.isdigit()]):
    N={q:nums(T[q],l) for q in T}; print(v,l,{q:sum(N[q].values()) for q in N},'| english - original',dict(N['english']-N['original']),'| original - english',dict(N['original']-N['english']),'| german - original',dict(N['german']-N['original']),'| original - german',dict(N['original']-N['german']))
