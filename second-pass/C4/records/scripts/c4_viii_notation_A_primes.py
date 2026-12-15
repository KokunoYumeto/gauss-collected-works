import json, hashlib, zipfile, shutil, pathlib, collections
from PIL import Image
R=pathlib.Path.cwd(); case=R/'out/knowledge/CHEATSHEET/cases/G081'; inv=json.loads((case/'source_inventory.json').read_text()); pins=json.loads((case/'group_A/candidate_pins.json').read_text())
labels={
'A01':'Cubic and biquadratic manuscript note [4] (native016 heading)',
'A02':'Fricke remarks on the preceding cubic and biquadratic notes (native018 heading)',
'A03':'Cubic-residue fragment [2] (native025 heading)',
'A04':'Fricke remarks on the cubic-residue fragment (native026 heading)',
'A05':'Cubic-root algebraic-integer fragment [1] (native028 heading)',
'A06':'Fricke remarks on cubic-root fragments (native031 heading)',
'A07':'Mechanical theorem concerning f and f-prime (native039 first work)',
'A08':'Fricke remarks on the two preceding algebraic notes (native039 later heading)',
'A09':'German inverse-exact-differential proof (native073 second proof)',
'A10':'Reversio serierum, note 2 (native077 heading)',
'A11':'Allgemeine Umkehrung der Reihen, note 4 (native080 heading)',
'A12':'Editorial remarks on series inversion (native082 heading)',
'A13':'Expansion of the inverse three-halves power of h minus cosine (native091 heading)',
'A14':'Editorial remarks on that expansion (native093 heading)',
'A15':'Transcendental functions from the integral with cubic radicand (native100 heading)',
'A16':'Inversion of the elliptic integral of the first kind (native103 heading)',
'A17':'Theorema elegantissimum (native105 heading)',
'A18':'Modular-functions fragment [2], reduction of pM, qM, rM (native107 heading)',
'A19':'Editorial remarks on modular-function fragments (native110 heading)',
'A20':'Pentagram fragment [9] (native113 heading)',
'A21':'Pentagram fragment [10] (native114 later heading)',
'A22':'Pentagram fragment [11] (native116 heading)',
'A23':'Editorial remarks on the eleven pentagram fragments (native119 heading)',
'A24':'Review of Leonelli logarithms (native128 heading)',
'A25':'Small-arc sine logarithm note [I] (native135 heading)',
'A26':'Interpolation of cotangent and cosecant, note [II] (native136 heading)',
'A27':'Model calculation of p/P, note [III] (native137 heading)',
'A28':'Gauss to Olbers, 15 March 1827 (native150 heading)',
'A29':'Minor contribution manuscript (native156 heading)',
'A30':'Gauss to Olbers, 25 February 1825 (native158 later heading)',
'A31':'Gauss to Gerling, 2 April 1840 (native160 heading)'}
def scope(c):
 p,l=c['page'],c['line']
 if p==17:return 'A01'
 if p in (19,20):return 'A02'
 if p==25:return 'A03'
 if p in (26,27):return 'A04'
 if p in (28,29):assert p<29 or l<38;return 'A05'
 if p==32:return 'A06'
 if p==39:return 'A07' if l<16 else 'A08'
 if p in (73,74):return 'A09'
 if p==77:return 'A10'
 if p==82:return 'A11' if l<11 else 'A12'
 if p==91:return 'A13'
 if p in (93,94):return 'A14'
 if p in (101,102):return 'A15'
 if p==103:return 'A16'
 if p==105:return 'A17'
 if p in (107,108):assert p<108 or l<70;return 'A18'
 if p in (110,112):return 'A19'
 if p in (113,114):return 'A20' if p==113 or l<43 else 'A21'
 if p==115:return 'A21'
 if p==116:return 'A22'
 if 119<=p<=123:return 'A23'
 if p==133:return 'A24'
 if p==135:return 'A25'
 if p==136:return 'A26'
 if p==137:return 'A27'
 if p in (151,152):assert p<152 or l<9;return 'A28'
 if p in (156,157):assert p<157 or l<11;return 'A29'
 if p in (158,159):return 'A30'
 if p in (160,161):return 'A31'
 raise ValueError(c)
cs=[]
for c in pins['candidates']:
 if c['family'].startswith('p') or c['family'].startswith('explicit-prime'):
  c=dict(c);c['key']=c['file']+'@'+str(c['offset']);c['section_id']=scope(c);c['source_raw_sha256']=inv['editions']['original']['files'][c['file']]['sha256']
  raw=(R/'out/repo'/c['file']).read_bytes();assert hashlib.sha256(raw).hexdigest()==c['source_raw_sha256'];txt=raw.decode();assert txt[c['offset']:c['offset']+len(c['token'])]==c['token']
  following=txt[c['offset']+len(c['token']):]
  c['individual_target_reason']=('invisible phantom/layout' if c['scope']=='phantom/layout' else 'four primes' if c['family']=='p4' else 'three primes' if c['family']=='p3' else 'explicit prime run sharing an exponent' if c['family'].startswith('explicit-prime') else 'prime immediately followed by a power' if following.startswith('^') else None)
  cs.append(c)
out=R/'_VIII_notation_A_primes';out.mkdir(exist_ok=True);loc=out/'locators';loc.mkdir(exist_ok=True)
plan={'scope':'Prime-only supplementation; no zero decisions and no source application.','labels':labels,'inventory_sha256':hashlib.sha256((case/'source_inventory.json').read_bytes()).hexdigest(),'candidate_pins_sha256':hashlib.sha256((case/'group_A/candidate_pins.json').read_bytes()).hexdigest(),'candidates':cs}
(out/'source_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
pages=sorted({c['page'] for c in cs});scan=R/'scans/VIII';scan.mkdir(exist_ok=True,parents=True)
with zipfile.ZipFile(R.parent/'sources/GAUSS_FINISH_ALL_D_VIII.zip') as z:
 for p in pages:
  f=scan/f'VIII_s{p:04}.png'
  if not f.exists():
   info=z.getinfo(f'VIII/VIII_s{p:04}.png')
   with z.open(info) as inp,f.open('wb') as dst:shutil.copyfileobj(inp,dst,1024*1024)
  im=Image.open(f);im.resize((600,round(im.height*600/im.width))).save(loc/f'native{p:03}.png')
print('candidate count',len(cs),'individual targets',dict(collections.Counter(c['individual_target_reason'] for c in cs if c['individual_target_reason'])),'scopes',len({c['section_id'] for c in cs}))
print('native pages ready',len(pages),'locators are reduced scratch positioning only')
