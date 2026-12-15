"""Prepare the source-identity/scoping map for VIII notation group C.

This script does not read images, decide glyphs, or edit edition sources.
"""
import bisect
import collections
import hashlib
import json
from pathlib import Path

CASE=Path("out/knowledge/CHEATSHEET/cases/G081/group_C")
INV=Path("_VIII_notation_inventory.json")
BASE="original-language/volume-VIII/parts/09_complexe_geometrie/"

# Current original source headings/letter openings, verified as TeX.
# A following boundary excludes its heading and body from the previous scope.
BOUNDARIES=[
 (310,1,"Dreieck: manuscript note"),
 (313,21,"Dreieck: editorial remark"),
 (314,1,"Pothenot I.1: construction note"),
 (314,44,"Pothenot I.1: editorial remark"),
 (315,1,"Pothenot I.2: Gauss to Gerling, 7 November 1830"),
 (316,1,"Pothenot II.1: Gauss to Schumacher, 13 April 1836"),
 (317,1,"Pothenot II.1: Gauss to Schumacher, 21 April 1836"),
 (317,19,"Pothenot II.1: Gauss to Schumacher, 23 April 1836"),
 (321,14,"Pothenot II.2: Gauss to Gerling, 24 October 1840"),
 (322,18,"Pothenot II.2: Gauss to Gerling, 14 January 1842"),
 (326,1,"Viereck III.1: Handbuch p.150"),
 (327,1,"Viereck III.2: Handbuch p.284"),
 (327,49,"Viereck III.3: Handbuch p.201"),
 (329,1,"Viereck III.4: Handbuch p.203"),
 (330,1,"Viereck III.5: Handbuch pp.269–271"),
 (333,21,"Viereck III.6: Handbuch pp.278–281"),
 (336,8,"Viereck III.7"),
 (337,28,"Viereck III: editorial remarks"),
 (338,1,"Viereck lecture, section 1"),
 (339,31,"Viereck lecture, section 2"),
 (341,1,"Viereck lecture, section 3"),
 (342,1,"Kreis I: Complexe Zahlen auf den Raum angewandt"),
 (344,1,"Kreis II.1: Kreis durch vier Punkte"),
 (344,26,"Kreis II.2"),
 (344,48,"Kreis II.3"),
 (345,1,"Kreis III: Geometrische Relationen, item I"),
 (345,26,"Kreis III: Geometrische Relationen, item II"),
 (345,46,"Kreis: editorial remarks"),
 (346,1,"Kegelschnitte I: Lehrsatz"),
 (347,1,"Kegelschnitte II: Lehrsätze und Aufgaben"),
 (348,1,"Kegelschnitte III: introduction"),
 (348,12,"Kegelschnitte III.1"),
 (349,29,"Kegelschnitte III.2"),
 (350,37,"Kegelschnitte III.3"),
 (351,26,"Kegelschnitte: editorial remarks"),
 (352,1,"Projection des Würfels, note 1"),
 (352,23,"Projection des Würfels, note 2"),
 (352,40,"Projection des Würfels: editorial remarks"),
 (353,1,"Projection des Würfels: lecture"),
 (355,1,"Geometrische Seite der ternären Formen"),
 (357,15,"Ternäre Formen: editorial remark"),
 (358,1,"Kugel I: Orthographische Projection"),
 (359,8,"Kugel II.1: Stereographische und centrale Projection"),
 (360,1,"Kugel II.2: Centrale Projection"),
 (360,24,"Kugel III: stereographic-projection theorem"),
 (361,1,"Kugel IV: Stereographische Projection der Kugelfläche"),
 (363,1,"Kugel V: Drehung der Kugelfläche"),
 (363,30,"Kugel: editorial remarks"),
 (364,1,"Mutationen I.1"),
 (365,1,"Mutationen I.2"),
 (365,23,"Mutationen I.3"),
 (365,43,"Mutationen I.4"),
 (366,12,"Mutationen I.5"),
 (366,38,"Mutationen I.6"),
 (367,20,"Mutationen I.7"),
 (367,40,"Mutationen I.8"),
 (368,12,"Mutationen II.1"),
 (368,23,"Mutationen II.2"),
 (369,19,"Mutationen: editorial remark"),
]

def sha(b): return hashlib.sha256(b).hexdigest()

def prepare():
 inventory=json.loads(INV.read_text())
 edition=inventory["editions"]["original"]
 part=edition["parts"][8]
 assert part["id"]=="09_complexe_geometrie"
 parents={edge["to"]:edge for edge in part["input_graph"]}
 starts=[(p,l) for p,l,_ in BOUNDARIES]
 scopes=[]
 for i,(page,line,title) in enumerate(BOUNDARIES):
  scopes.append({"scope_id":f"C{i+1:02d}","title":title,
   "start":{"file":BASE+f"native{page:03d}.tex","line":line,"page":page},
   "end_exclusive":({"file":BASE+f"native{BOUNDARIES[i+1][0]:03d}.tex",
                    "line":BOUNDARIES[i+1][1],"page":BOUNDARIES[i+1][0]}
                   if i+1<len(BOUNDARIES) else {"end_of_part":True}),
   "counts":{},"candidate_pages":[]})
 candidates=[]
 for c in part["candidates"]:
  assert c["scope"]=="body literal"
  anchorfile=c["file"]; anchorline=c["line"]
  while not Path(anchorfile).name.startswith("native"):
   edge=parents[anchorfile]; anchorfile=edge["from"]; anchorline=edge["line"]
  anchorpage=int(Path(anchorfile).stem.replace("native",""))
  which=bisect.bisect_right(starts,(anchorpage,anchorline))-1
  assert which>=0
  raw=Path(edition["files"][c["file"]]["active_path"]).read_bytes()
  assert sha(raw)==edition["files"][c["file"]]["sha256"],c["file"]
  text=raw.decode()
  assert text[c["offset"]:c["offset"]+len(c["token"])]==c["token"]
  after=text[c["offset"]+len(c["token"]):]
  import re
  combined=bool(c["token"].startswith("'") and re.match(r"\s*\^",after))
  candidates.append({
   "key":c["file"]+":"+str(c["offset"]),
   "file":c["file"],"offset":c["offset"],"line":c["line"],
   "native_page":c["page"],"token":c["token"],"family":c["family"],
   "scope_id":scopes[which]["scope_id"],
   "anchor":{"file":anchorfile,"line":anchorline},
   "joint_following_power":combined,
   "required_individual_decision":c["family"] in {"zero","zero-retained","p3"} or combined,
   "tex_context":c["context"],
  })
 for scope in scopes:
  cc=[c for c in candidates if c["scope_id"]==scope["scope_id"]]
  scope["counts"]=dict(collections.Counter(c["family"] for c in cc))
  scope["candidate_pages"]=sorted({c["native_page"] for c in cc})
 files={c["file"]:edition["files"][c["file"]] for c in candidates}
 result={"status":"source-only preparation; no actual native notation reading yet",
  "scope":"VIII part09_complexe_geometrie; root owns source application and final notation records",
  "inventory_sha256":sha(INV.read_bytes()),"expanded_sha256":part["expanded_sha256"],
  "counts":part["counts"],"files":files,"scopes":scopes,"candidates":candidates,
  "primary_instructions":"Every zero-coded occurrence requires an individual shape decision. Read triple runs and combined placements individually; use actual witnesses by true article/letter scope for other prime runs. All actual crops must be native resolution, no wider than1800px. No whole-page credit.",
  "actual_views":[],"decisions":{}}
 CASE.mkdir(parents=True,exist_ok=True)
 path=CASE/"source_map.json"
 path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
 print(path,sha(path.read_bytes()))
 print("scopes",len(scopes),"active",sum(bool(s["counts"]) for s in scopes))
 for s in scopes:
  if s["counts"]:print(s["scope_id"],s["title"],s["counts"],s["candidate_pages"])

if __name__=="__main__":prepare()
