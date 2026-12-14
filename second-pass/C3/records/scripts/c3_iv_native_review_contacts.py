#!/usr/bin/env python3
"""Prepare lossless 1:1 native-row sheets; preparation confers no reading credit."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / 'out/knowledge/CHEATSHEET/cases/G028'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    primary = CASE / 'IV_LATE_RAISED_PRIMARY_iv_figures.json'
    data = json.loads(primary.read_text())
    leaves = [457,458,459,460,461,462,463,464,465,466,467,468,469,470,
              471,472,473,474,475,476,477,478,479,480,481,482,483,484,
              485,487,494]
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    receipt = {'purpose':'Prepared 1:1 native row sheets. No source pixels are resized, filtered, or cropped. Reading credit requires an actual later opening of the sheet.',
               'primary receipt SHA-256':sha(primary),'sheets':[]}
    for leaf in leaves:
        names=[]
        for r in data['readings']:
            if int(r.get('leaf',r.get('source leaf',0)))!=leaf: continue
            for k,v in r.items():
                if 'crop' in k and isinstance(v,list): names.extend(v)
        names=list(dict.fromkeys(names))
        groups=[]; group=[]; height=0
        for name in names:
            path=ROOT/name
            im=Image.open(path).convert('RGB')
            if group and height+im.height+30>1550:
                groups.append(group);group=[];height=0
            group.append((path,im));height+=im.height+30
        if group: groups.append(group)
        for n,group in enumerate(groups,1):
            w=max(im.width for p,im in group); h=sum(im.height+30 for p,im in group)
            sheet=Image.new('RGB',(w,h),'white'); draw=ImageDraw.Draw(sheet)
            y=0; members=[]
            for p,im in group:
                draw.text((4,y+3),p.name,font=font,fill='black')
                box=[0,y+30,im.width,y+30+im.height]
                sheet.paste(im,(0,y+30))
                assert sheet.crop(box).tobytes()==im.tobytes()
                members.append({'image':p.relative_to(ROOT/'out').as_posix(),'SHA-256':sha(p),'width':im.width,'height':im.height,'sheet box':box,'pixel reconstruction':'exact RGB bytes'})
                y+=im.height+30
            dest=CASE/f'IV{leaf:03d}-review-native{n:02d}.png'
            sheet.save(dest)
            reopened=Image.open(dest).convert('RGB')
            for member,(p,im) in zip(members,group):
                assert reopened.crop(member['sheet box']).tobytes()==im.tobytes()
            receipt['sheets'].append({'source leaf':leaf,'image':dest.relative_to(ROOT/'out').as_posix(),'SHA-256':sha(dest),'width':w,'height':h,'members':members})
    (CASE/'original_review_native_contacts.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'prepared sheets':len(receipt['sheets']),'source leaves':len(leaves)}))

if __name__=='__main__': main()
