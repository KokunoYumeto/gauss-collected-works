#!/usr/bin/env python3
"""Render exact named-source-leaf regions of the current built edition.

This is a locator and renderer, not a reading or approval. A worker records only
the regions actually viewed and the targeted findings. PDF destination points
are resolved through resolve_link, which supplies top-origin page coordinates.
"""
import argparse
import csv
import hashlib
import json
import pathlib
import re

import fitz

from c3_records import ROOT, OUT

LEAVES = [87,88,127,131,132,139,151,152,156,160,179,185,273,362,363,375,383,
          390,421,424,435,437,438,455,456,457,458,459,463,477,482]


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--volume', default='I')
    ap.add_argument('--edition', choices=['original','english','german'],required=True)
    ap.add_argument('--leaves', help='Comma-separated source leaves; Volume I retains its recorded default.')
    ap.add_argument('--dpi',type=int,default=300)
    ap.add_argument('--output-dir', type=pathlib.Path,
                    help='Optional image directory, for example a scratch review folder.')
    ap.add_argument('--manifest-path', type=pathlib.Path,
                    help='Optional retained manifest path when image output is in scratch.')
    args=ap.parse_args()
    if not args.leaves and args.volume != 'I':
        ap.error('--leaves is required for a volume other than I')
    slug=args.volume.replace('.','')
    pdf=OUT/'builds'/slug/args.edition/(slug+'_'+args.edition+'.pdf')
    dest=args.output_dir.resolve() if args.output_dir else OUT/'reviews'/slug/args.edition
    dest.mkdir(parents=True,exist_ok=True)
    leaves=[int(s) for s in args.leaves.split(',')] if args.leaves else LEAVES
    manifest=[]
    with fitz.open(pdf) as doc:
        names=doc.resolve_names()
        # A section destination such as native-466-letter is a subregion, not
        # the physical leaf's start. Keep only the complete numeric key here.
        native_names={int(match.group(1)):k for k in names
                      if (match := re.fullmatch(r'native-(\d+)', k))}
        available=sorted(native_names)
        for leaf in leaves:
            start=doc.resolve_link('#'+native_names[leaf]) if leaf in native_names else None
            if not start or start[0]<0:
                raise ValueError('Missing source anchor '+str(leaf))
            nxt=next((x for x in available if x>leaf),None)
            stop=doc.resolve_link('#'+native_names[nxt]) if nxt else (len(doc)-1,0,doc[-1].rect.height-45)
            for number in range(start[0],stop[0]+1):
                page=doc[number]
                top=max(40,(start[2]-16) if number==start[0] else 40)
                bottom=min(page.rect.height-38,(stop[2]+20) if number==stop[0] else page.rect.height-38)
                if bottom<=top:continue
                # Full text width at300dpi remains below1800px in both formats.
                left,right=43,page.rect.width-43
                scale=args.dpi/72
                bandheight=1150/scale
                offset=top;part=0
                while offset<bottom:
                    part+=1
                    end=min(offset+bandheight,bottom)
                    clip=fitz.Rect(left,offset,right,end)
                    image=dest/f's{leaf:04}_pdf{number+1:04}_band{part:02}.png'
                    pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=clip,colorspace=fitz.csGRAY)
                    pix.save(image)
                    image_ref=(image.relative_to(OUT).as_posix() if image.is_relative_to(OUT)
                               else image.as_posix())
                    manifest.append({'source leaf':leaf,'PDF page':number+1,'clip points':list(clip),
                                     'image':image_ref,'SHA-256':sha(image),
                                     'width':pix.width,'height':pix.height})
                    if end==bottom:break
                    offset=end-12
    manifest_path=args.manifest_path.resolve() if args.manifest_path else dest/'render_manifest.json'
    manifest_path.parent.mkdir(parents=True,exist_ok=True)
    manifest_path.write_text(json.dumps({'PDF':pdf.relative_to(OUT).as_posix(),
        'PDF SHA-256':sha(pdf),'dpi':args.dpi,'regions':manifest},indent=2)+'\n')
    print(args.volume,args.edition,len(leaves),'source leaves',len(manifest),'rendered bands at',dest)


if __name__=='__main__':main()
