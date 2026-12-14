"""Append actual bounded vi_glyphs native readings; caller supplies opened scopes."""
import hashlib,json
from pathlib import Path
from PIL import Image
from c3_records import ROOT,OUT,event
D=OUT/'knowledge/CHEATSHEET/cases/G030'
ASSIGN=json.loads((D/'early_rare_prime_assignment.json').read_text())['candidates']
DEST=D/'early_rare_prime_readings_vi_glyphs.json'
def record(leaf,images,ordinal_images,finding,raised=None):
 old=json.loads(DEST.read_text())if DEST.exists()else {'worker':'vi_glyphs','scope':'Only the listed native images were actually opened. Historical source candidate ordinals are retained; no whole-page reading credit.','leaves':[]}
 assert leaf not in [r['source leaf']for r in old['leaves']]
 rows=[r for r in ASSIGN if r['page']==leaf];assert len(rows)==len(ordinal_images)
 imgs=[]
 for name in images:
  f=D/name;assert f.exists();imgs.append({'file':str(f.relative_to(OUT)),'SHA-256':hashlib.sha256(f.read_bytes()).hexdigest(),'dimensions':list(Image.open(f).size),'actual native opening':True})
 candidates=[]
 for r in rows:
  ordinal=r['leaf kind ordinal'];names=ordinal_images[ordinal];assert all(n in images for n in names)
  candidates.append(r|{'read by':'vi_glyphs','actually visible prime strokes':3 if r['family']=='p3'else len(r['old'].split('^')[0]),'native images':names,'finding':finding,'scope':'this exact historical leaf-kind ordinal, read in the listed native crop'})
 old['leaves'].append({'source leaf':leaf,'images':imgs,'candidates':candidates,'finding':finding,'raised observations':raised or []})
 DEST.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n')
 event('C3-VI-RARE-PRIMES-'+str(leaf),'vi_glyphs',finding+' Exact actual images, hashes and candidate ordinals: G030/early_rare_prime_readings_vi_glyphs.json.','targeted proof check')
 print('recorded',leaf,len(rows))
