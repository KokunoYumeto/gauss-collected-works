# geocrop.py DIR V OUT.png COLS [LEAF:TEXT ...] : the cells that are not settled (states other, part, noplace, and "more" where the extra figure is not a degree sign), or the named ones, with their surroundings
import os
import json,sys,fitz,re
from PIL import Image,ImageDraw,ImageFont
W=os.environ.get('GAUSS_WORK', './'); sys.path.insert(0,W+'tool'); import scanpage as sp, digits_img as IMG
D,v,out,co=sys.argv[1:4]+[int(sys.argv[4])]; G=json.load(open(W+D+'/geo_%s.json'%v,encoding='utf-8')); F=ImageFont.truetype('arial.ttf',17); T=[]; d=fitz.open(sp.P[v]); want=[a.split(':',1) for a in sys.argv[5:]]
def take(c):
    if want: return any(str(c['leaf'])==a and c['text'].strip()==b for a,b in want)
    if c['state'] in ('other','part','noplace'): return True
    return c['state']=='more' and not re.search(r'circ|prime',c['text'])
for c in G:
    if not take(c) or not c.get('box'): continue
    b=c['box']; Z=IMG.zoom(v,c['leaf']); p=d[c['leaf']-1]; r=fitz.Rect(max(0,(b[0]-190)/Z),max(0,(b[1]-52)/Z),(b[2]+330)/Z,(b[3]+52)/Z)&p.rect; k=p.get_pixmap(matrix=fitz.Matrix(300/72,300/72),clip=r,colorspace=fitz.csGRAY); im=Image.frombytes('L',(k.width,k.height),k.samples); t=Image.new('L',(max(im.width,470),im.height+20),255); t.paste(im,(0,20)); q=ImageDraw.Draw(t); s=300/72/Z; x0,y0=(b[0]/Z-r.x0)*300/72,(b[1]/Z-r.y0)*300/72; q.rectangle((x0-3,20+y0-3,x0+(b[2]-b[0])*s+3,20+y0+(b[3]-b[1])*s+3),outline=110); q.text((3,1),'%d ours %s %s'%(c['leaf'],re.sub(r'\\|\^|prime|circ','',c['text'])[:24],c['state']),font=F,fill=0); T.append(t)
wd=max(t.width for t in T)+8; hs=[max(t.height for t in T[i:i+co]) for i in range(0,len(T),co)]; O=Image.new('L',(wd*co,sum(hs)+5*len(hs)),60); y=0
for i in range(0,len(T),co):
    for j,t in enumerate(T[i:i+co]): O.paste(t,(j*wd,y))
    y+=hs[i//co]+5
if O.width>1950: O=O.resize((1950,int(O.height*1950/O.width)),Image.LANCZOS)
O.save(out); print(len(T),O.size)
