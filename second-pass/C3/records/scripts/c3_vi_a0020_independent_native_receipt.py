"""Receipt only for the 31 native beta contours actually viewed by vi_glyphs."""
from pathlib import Path
import collections, hashlib, json, re, sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'out'
sys.path.insert(0,str(OUT/'scripts'))
from c3_records import event
CASE=OUT/'knowledge/CHEATSHEET/cases/G031'
G030=OUT/'knowledge/CHEATSHEET/cases/G030'
counts={154:5,157:2,159:6,160:2,162:4,164:6,168:6}
opened={154:['2-left','2-right','3-left','3-right'],157:['1-left','1-right'],159:['2-left','2-right','3-left','3-right'],160:['1-left','1-right'],162:['2-left','2-right','1-left','1-right'],164:['1-left','1-right','2-left','2-right'],168:['2-left','2-right','3-left','3-right']}
contexts={
154:[r'\(\alpha x+\varbeta y+\gamma z\), inline linear form',r'\(\alpha,\varbeta,\gamma\), coefficient list',r'\(p-m+\alpha x+\varbeta y+\gamma z\)',r'\(p^{\prime}-m^{\prime}+\alpha^{\prime}x+\varbeta^{\prime}y+\gamma^{\prime}z\)',r'\(p^{\prime\prime}-m^{\prime\prime}+\alpha^{\prime\prime}x+\varbeta^{\prime\prime}y+\gamma^{\prime\prime}z\)'],
157:[r'\(\varbeta\), the angle-definition table row for \(Pp\)',r'\(\delta=\rho\cos\varbeta\)'],
159:[r'First displayed bracket expansion, first term \(\operatorname{tang}\varbeta\)',r'First expansion, second term \(\operatorname{tang}\varbeta^{\prime}\)',r'First expansion, third term \(\operatorname{tang}\varbeta^{\prime\prime}\)',r'Second expansion, first term \(\operatorname{tang}\varbeta\)',r'Second expansion, third term \(\operatorname{tang}\varbeta^{\prime\prime}\)',r'Terminal prose, \(\varbeta\) before the continuation on leaf 160'],
160:[r'Opening substitution list, \(\varbeta^{\prime}\)',r'Opening substitution list, \(\varbeta^{\prime\prime}\)'],
162:[r'Numerator first factor \(\operatorname{tang}\varbeta\)',r'Numerator second factor \(\operatorname{tang}\varbeta^{\prime}\)',r'Denominator first factor \(\operatorname{tang}\varbeta^{\prime}\)',r'Denominator second factor \(\operatorname{tang}\varbeta^{\prime\prime}\)'],
164:[r'Fraction numerator first factor \(\operatorname{tg}\varbeta^{\prime}\)',r'Fraction numerator second factor \(\operatorname{tg}\varbeta\)',r'Fraction numerator third factor \(\operatorname{tg}\varbeta^{\prime\prime}\)',r'Fraction denominator first factor \(\operatorname{tg}\varbeta\)',r'Fraction denominator second factor \(\operatorname{tg}\varbeta^{\prime\prime}\)',r'Radical term \(1+\operatorname{tang}\varbeta^{\prime2}+\cdots\): one prime followed by raised numeral 2'],
168:[r'Calculated latitude \(\varbeta^{\prime}+\mathfrak{B}\)',r'Observed latitude \(\varbeta^{\prime}\)',r'First lower display entry \(\varbeta\)',r'Second lower display entry \(\varbeta^{\prime}-\mathfrak{B}\)',r'Third lower display entry \(\varbeta^{\prime\prime}\)',r'Following prose result \(\lambda^{\prime},\varbeta^{\prime}\)']}
image_for={154:[['2-right'],['2-left'],['3-left','3-right'],['3-left','3-right'],['3-left','3-right']],157:[['1-left'],['1-left']],159:[['3-left'],['3-right'],['3-right'],['3-left'],['3-right'],['3-right']],160:[['1-left'],['1-left']],162:[['1-left'],['1-right'],['1-left'],['1-right']],164:[['1-right'],['1-right'],['1-right'],['1-right'],['1-right'],['2-left']],168:[['2-left'],['2-left','2-right'],['3-left'],['3-left'],['3-right'],['3-left','3-right']]}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def image_name(leaf,suffix):return f'VI{leaf:03d}-native-locator-{suffix}.png'
images=[]
for leaf,suffixes in opened.items():
 for suffix in suffixes:
  p=G030/image_name(leaf,suffix)
  with Image.open(p) as im: dims=list(im.size)
  images.append({'source leaf':leaf,'image':str(p.relative_to(OUT)),'SHA-256':sha(p),'dimensions':dims,'reading scope':'actual image opened; beta credit is restricted to the per-occurrence mapping'})
paths={'original':'original-language/volume-VI/edition-20261114/sections/summarische_153_170.tex','english':'translations/volume_VI/english/sections/summarische_153_170.tex','german':'translations/volume_VI/german/sections/summarische_153_170.tex'}
source_files=[]
source_maps={}
for ed,rel in paths.items():
 p=OUT/'repo'/rel; raw=p.read_bytes(); t=raw.decode('utf-8'); marks=list(re.finditer(r'\\SourceLeaf\{(\d+)\}',t)); byleaf=collections.Counter(); found=[]
 for m in re.finditer(r'\\beta(?![A-Za-z])',t):
  leaf=int([z for z in marks if z.start()<m.start()][-1].group(1)); byleaf[leaf]+=1
  a=t.rfind('\n',0,m.start())+1; b=t.find('\n',m.end()); b=len(t) if b<0 else b
  found.append({'source leaf':leaf,'leaf ordinal':byleaf[leaf],'char range':[m.start(),m.end()],'byte range':[len(t[:m.start()].encode()),len(t[:m.end()].encode())],'line':t.count('\n',0,m.start())+1,'exact token':m.group(),'exact line':t[a:b]})
 assert dict(byleaf)==counts,(ed,byleaf)
 source_files.append({'edition':ed,'file':rel,'SHA-256 at reading':sha(p),'beta occurrences':found})
 source_maps[ed]={(x['source leaf'],x['leaf ordinal']):x for x in found}
occ=[]
for leaf,n in counts.items():
 assert len(contexts[leaf])==len(image_for[leaf])==n
 for i in range(n):
  occ.append({'source leaf':leaf,'leaf ordinal':i+1,'native context':contexts[leaf][i],'native contour':'curled upper stroke with a closed lower bowl','witnessed glyph mapping':r'\(\beta\mapsto\varbeta\) at this one source position; adjacent prime and power tokens remain as printed','images actually opened':[str((G030/image_name(leaf,s)).relative_to(OUT)) for s in image_for[leaf][i]],'source line by edition':{ed:source_maps[ed][leaf,i+1]['line'] for ed in paths}})
receipt={'worker':'vi_glyphs','place reservation':'A0020','volume':'VI','scope':'All 31 existing beta tokens in summarische_153_170.tex, read occurrence by occurrence on the seven identified native leaves. No edition mutation by this reader.','leaf counts':counts,'native images actually opened':images,'per-occurrence readings':occ,'source snapshots before any A0020 correction':source_files,'limits':'The observation is the visible local contour at each mapped token. No whole-page certification or extrapolation to another article. The previously truncated 157 image call supplied no reading; the two 157 upper tiles were actually reopened.'}
json_path=CASE/'A0020_independent_beta_native_vi_glyphs.json'
md_path=CASE/'A0020_independent_beta_native_vi_glyphs.md'
assert not json_path.exists()
json_path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
lines=['# A0020: independent native beta readings','','Worker: vi_glyphs. All 31 assigned positions were actually read. Each has a curled upper stroke and a closed lower bowl. No edition text was edited by this reader.','','| Native leaf | Count | Actual image tiles |','|---:|---:|---|']
for leaf,n in counts.items():lines.append(f"| {leaf} | {n} | "+', '.join(opened[leaf])+' |')
lines+=['','## Occurrence-level findings','']
for row in occ:lines.append(f"- Leaf {row['source leaf']}, ordinal {row['leaf ordinal']}: {row['native context']}. Curled upper stroke and closed lower bowl. Witnessed mapping {row['witnessed glyph mapping']}.")
lines+=['','The JSON receipt binds each actual image by SHA-256 and dimensions, each source token by exact byte range and line, and all three source snapshots by whole-file SHA-256. Context-only middle tiles on 159 and 162 do not supply additional beta counts. No whole-page claim is made.','']
md_path.write_text('\n'.join(lines))
event('C3-VI-A0020-BETA-NATIVE-VI-GLYPHS','vi_glyphs',r'Actually opened 24 native image tiles for the seven article leaves. The exact occurrence map in G031/A0020_independent_beta_native_vi_glyphs.json records 154:5, 157:2, 159:6, 160:2, 162:4, 164:6, 168:6; each of the 31 signs has a curled upper stroke and closed lower bowl, supporting the local \(\beta\mapsto\varbeta\) glyph mapping. No edition mutation or whole-page credit.','used and rechecked in this run')
print(json_path.relative_to(ROOT));print('31 tokens; 24 actual images; 3 source snapshots')
