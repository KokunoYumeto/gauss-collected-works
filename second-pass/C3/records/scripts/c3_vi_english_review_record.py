"""Convenience wrapper for explicitly supplied, actually read English regions."""
import json
from c3_records import OUT
from c3_record_pdf_review import record

def save(leaf,images,finding,native=None,priors=()):
 if native is None:
  path=OUT/'knowledge/CHEATSHEET/cases/G030/english_review_native_vi_pages.json'
  row=next(r for r in json.loads(path.read_text())['leaves'] if r['source leaf']==leaf)
  native=[r['image']for r in row['actually opened native images']]
  priors=(*priors,path)
 return record('VI','english','vi_pages',leaf,images,native,finding,priors,[OUT/'reviews/VI/english/vi_pages_supplement_manifest.json'])
