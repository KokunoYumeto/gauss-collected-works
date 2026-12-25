# crops.py OUT.png V:LEAF:TEXT ... : the cell and its neighbours above and below, enlarged (place from digits2/geo_V.json)
import json,sys,fitz,os
from PIL import Image,ImageDraw,ImageFont
W=os.environ.get('GAUSS_WORK', './'); sys.path.insert(0,W+'tool'); import scanpage as sp, digits_img as IMG
F=ImageFont.truetype('arial.ttf',15); T=[]; G={}; ZM=float(os.environ.get('ZM','1.7')); PX,PY=int(os.environ.get('PX','60')),int(os.environ.get('PY','62')); C=int(os.environ.get('C','4'))
if os.environ.get('II63'): sp.P['II']=sp.P['II63']
for a in sys.argv[2:]:
    v,leaf,t=a.split(':',2); leaf=int(leaf)
    if v not in G: G[v]=json.load(open(W+'digits2/geo_%s.json'%v,encoding='utf-8'))
    H=[c for c in G[v] if abs(c['leaf']-leaf)<=1 and c['text'].strip()==t and c.get('box') and c['state'] in ('same','more','other','part')] or [c for c in G[v] if abs(c['leaf']-leaf)<=1 and t in c['text'] and c.get('box')]
    if not H: print('no place',a); continue
    H.sort(key=lambda c:(c['leaf']!=leaf,c['state']!='same')); c=H[0]; b=c['box']; Z=IMG.zoom(v,c['leaf']); p=fitz.open(sp.P[v])[c['leaf']-1]; r=fitz.Rect(max(0,(b[0]-PX)/Z),max(0,(b[1]-PY)/Z),(b[2]+PX)/Z,(b[3]+PY)/Z); k=p.get_pixmap(matrix=fitz.Matrix(400/72*ZM,400/72*ZM),clip=r,colorspace=fitz.csGRAY); i=Image.frombytes('L',(k.width,k.height),k.samples); o=Image.new('L',(max(330,i.width+10),i.height+20),255); o.paste(i,(0,19)); ImageDraw.Draw(o).text((3,1),'%s %d: %s (%s)'%(v,c['leaf'],t[-22:],c['state']),font=F,fill=0); T.append(o)
wd=max(t.width for t in T); h=[max(t.height for t in T[i:i+C]) for i in range(0,len(T),C)]; O=Image.new('L',(wd*C,sum(h)),255); y=0
for i in range(0,len(T),C):
    for j,t in enumerate(T[i:i+C]): O.paste(t,(j*wd,y))
    y+=h[i//C]
if O.width>1900: O=O.resize((1900,int(O.height*1900/O.width)))
O.save(sys.argv[1]); print(len(T),O.size)
