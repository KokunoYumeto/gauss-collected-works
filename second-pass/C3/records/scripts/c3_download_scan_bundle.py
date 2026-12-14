#!/usr/bin/env python3
"""Stream connector-provided downloads; verify split hashes and safe extraction.

The URL file is transient scratch data and is never placed in an output archive.
"""
import argparse, concurrent.futures, hashlib, json, pathlib, shutil, sys, urllib.request, zipfile
from c3_records import ROOT, append_markdown, event
from c3_build import resource_measurement

def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def extract(path,dest):
 resource_measurement('extract '+path.name)
 with zipfile.ZipFile(path) as z:
  for n in z.namelist():
   target=(dest/n).resolve()
   if not target.is_relative_to(dest.resolve()):raise ValueError('Unsafe archive path')
  z.extractall(dest)
 print('Extracted',path.name,'to',dest,flush=True)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--volume',required=True);ap.add_argument('--links',required=True);args=ap.parse_args()
 entries=json.loads(pathlib.Path(args.links).read_text());m=json.loads((ROOT/'downloads/SPLIT_MANIFEST.json').read_text())
 resource_measurement('download and join the active Volume '+args.volume+' scan archives')
 wanted='GAUSS_FINISH_ALL_D_'+args.volume+'_grey.zip';spec=next(x for x in m['files'] if x['name']==wanted)
 expected={x['name']:x for x in spec['parts']};dest=ROOT/'downloads';dest.mkdir(exist_ok=True)
 def one(e):
  p=dest/e['name'];h=hashlib.sha256();size=0
  with urllib.request.urlopen(e['url'],timeout=120) as r,p.open('wb') as f:
   for b in iter(lambda:r.read(1024*1024),b''):f.write(b);h.update(b);size+=len(b)
  assert size==e['bytes'],(e['name'],size,e['bytes'])
  digest=h.hexdigest()
  if e['name'] in expected:assert digest==expected[e['name']]['sha256']
  print('Verified download',e['name'],size,digest,flush=True)
  if e['name'].endswith('.zip'):
   extract(p,ROOT/'scans')
   append_markdown('OPEN_DECISIONS.md',f'\nActive Volume{args.volume} principal source obtained from the designated Drive check_scans folder as `{e["name"]}`; received {size} bytes, SHA-256 `{digest}`. Source: {e.get("source", "designated check_scans folder")}. ZIP extraction succeeded. Download URL credentials are excluded from the records.\n')
  return p
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(one,entries))
 whole=dest/wanted;h=hashlib.sha256();size=0
 with whole.open('wb') as out:
  for p in spec['parts']:
   with (dest/p['name']).open('rb') as f:
    for b in iter(lambda:f.read(1024*1024),b''):out.write(b);h.update(b);size+=len(b)
 assert size==spec['bytes'] and h.hexdigest()==spec['sha256']
 for p in spec['parts']:(dest/p['name']).unlink()
 extract(whole,ROOT/'scans_second')
 sources='; '.join(e['name']+': '+e.get('source','designated split folder') for e in entries if e['name'] in expected)
 append_markdown('OPEN_DECISIONS.md',f'\nActive Volume{args.volume} grey source obtained from {len(spec["parts"])} designated Drive split parts, each checked against `SPLIT_MANIFEST.json`, joined by streaming, and all part files removed only after the whole was verified. `{wanted}`: {size} bytes, SHA-256 `{h.hexdigest()}`. Sources: {sources}. Extracted under `scans_second/`; use the archive’s GREY_MAP for witness alignment.\n')
 event('C3-'+args.volume+'-SCAN-DOWNLOAD','root','Verified principal byte size and computed hash; verified each grey split and joined whole against the supplied split manifest, then safely extracted the two active-volume archives. Exact addresses and hashes in OPEN_DECISIONS.md. This event confers no reading credit.','computation or formal certificate')

if __name__=='__main__':main()
