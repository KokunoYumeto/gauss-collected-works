"""Independent actual-file replay against vi_glyphs' native/source snapshot."""
from pathlib import Path
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'out';CASE=OUT/'knowledge/CHEATSHEET/cases/G031'
sys.path.insert(0,str(OUT/'scripts'))
from c3_records import checked
sha=lambda b:hashlib.sha256(b).hexdigest()
primary_path=CASE/'A0020_applied_receipt.json'; primary=json.loads(primary_path.read_text())
independent_path=CASE/'A0020_independent_beta_native_vi_glyphs.json'; independent=json.loads(independent_path.read_text())
expected={(r['source leaf'],r['leaf ordinal']) for r in independent['per-occurrence readings']}
assert len(expected)==31
results=[]
for entry in primary['files']:
 ed=entry['edition']; own=next(x for x in independent['source snapshots before any A0020 correction'] if x['edition']==ed)
 assert entry['file']==own['file']
 current=(OUT/'repo'/entry['file']).read_bytes()
 assert sha(current)==entry['after SHA-256']
 assert entry['before SHA-256']==own['SHA-256 at reading']
 rs=entry['replacements']; assert len(rs)==31
 assert {(r['source leaf'],r['leaf ordinal']) for r in rs}==expected
 old_occ={(r['source leaf'],r['leaf ordinal']):r for r in own['beta occurrences']}
 inverse=current; checks=[]
 for index,r in reversed(list(enumerate(rs))):
  old=r['token'].encode();new=r['replacement'].encode(); old_pos=r['byte offset'];pos=old_pos+3*index
  assert old==b'\\beta' and new==b'\\varbeta'
  prev=old_occ[r['source leaf'],r['leaf ordinal']]
  assert old_pos==prev['byte range'][0] and r['line']==prev['line']
  assert inverse[pos:pos+len(new)]==new
  checks.append({'source leaf':r['source leaf'],'leaf ordinal':r['leaf ordinal'],'actual after byte range':[pos,pos+len(new)],'old byte range':prev['byte range'],'exact replacement verified':True})
  inverse=inverse[:pos]+old+inverse[pos+len(new):]
 assert sha(inverse)==entry['before SHA-256']
 forward=inverse
 for r in reversed(rs):
  p=r['byte offset']; assert forward[p:p+5]==b'\\beta';forward=forward[:p]+b'\\varbeta'+forward[p+5:]
 assert forward==current
 assert re.findall(rb'\^\{[^{}]*\}|\^[^{}\s]',inverse)==re.findall(rb'\^\{[^{}]*\}|\^[^{}\s]',current)
 assert len(re.findall(rb'\\varbeta(?![A-Za-z])',current))==31
 assert not re.search(rb'\\beta(?![A-Za-z])',current)
 results.append({'edition':ed,'file':entry['file'],'actual after SHA-256':sha(current),'independently reconstructed before SHA-256':sha(inverse),'own before snapshot SHA-256':own['SHA-256 at reading'],'forward bytes equal current':True,'exact inverse whole-file equality':True,'all superscript strings unchanged':True,'31 occurrence mappings':list(reversed(checks))})
receipt={'worker':'vi_glyphs','place':'A0020','applied receipt':str(primary_path.relative_to(OUT)),'applied receipt SHA-256':sha(primary_path.read_bytes()),'independent native receipt':str(independent_path.relative_to(OUT)),'independent native receipt SHA-256':sha(independent_path.read_bytes()),'status':'independent actual-after source check complete; final rendered comparison pending','finding':r'All 31 native mappings per edition are present in the actual current sources as \(\beta\mapsto\varbeta\). The inverse reproduces the independently captured whole-file preimage hashes for each of the three files; the forward replay reproduces the actual current bytes. Every superscript string and every byte outside these 93 bounded substitutions is retained.','files':results}
p=CASE/'A0020_actual_after_vi_glyphs.json';assert not p.exists();p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
checked('A0020','vi_glyphs',r'Independent actual-after check: 31 local \(\beta\mapsto\varbeta\) substitutions in each of the three current summarische article files match all 31 native contours personally read by vi_glyphs. Exact inverse reproduces the three independently captured before hashes; forward replay reproduces all three actual after hashes. Superscript strings and all other bytes are unchanged. G031/A0020_actual_after_vi_glyphs.json records the 93 actual byte-range checks. Final rebuilt-PDF comparison remains pending.')
print('A0020: all three live hashes, 93 exact fragments, independent preimage hashes and forward replays verified')
