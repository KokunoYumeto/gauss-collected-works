#!/usr/bin/env python3
"""Preserve the superseded III build and actual-review assets for checkpoint05."""
import shutil
from c3_records import OUT, append_markdown

base=OUT/'reviews/III'
dest=base/'before_333_fix'
if dest.exists(): raise FileExistsError(dest)
dest.mkdir()
for edition in ('original','english','german'):
    shutil.copytree(OUT/'builds/III'/edition,dest/'builds'/edition)
    shutil.copytree(base/edition,dest/'reviews'/edition)
shutil.copytree(base/'figures',dest/'reviews/figures')
(dest/'RETENTION.md').write_text('''# Superseded Volume III review assets

These final PDFs and their actual-review images precede the bounded fifteen-beta repair in the three Article40 rows on native333. Their exact actual-view receipts remain beside the images. Source edition files are not copied here.

The first scheduled checkpoint after this completed review is checkpoint05. That archive retains these superseded PDF/image assets. Subsequent checkpoints and the final ZIP retain this receipt and the current build/review; the historical assets remain in the saved checkpoint05 parts, whose exact names and hashes are supplied in its save receipt.

Historical path mapping: `out/builds/III/<edition>/...` maps here to `builds/<edition>/...`; `out/reviews/III/<edition>/...` maps here to `reviews/<edition>/...`; `out/reviews/III/figures/...` maps here to `reviews/figures/...`. Each reading receipt retains its historical PDF and image hashes. A current rendered-band hash comparison supplies the exact association with the later build; only changed reviewed bands require new visual comparison. Nothing already saved is removed or overwritten.
''')
append_markdown('OPEN_DECISIONS.md','\nThe completed pre333-repair Volume III builds and bounded actual-review assets were retained under `reviews/III/before_333_fix/`, using the later checkpoint retention clause. They first enter checkpoint05. Current source files remain in place; only superseded build/review outputs are preserved. The next comparison carries identical rendered images by byte equality and reopens every changed reviewed band.\n')
print('Retained',sum(p.is_file() for p in dest.rglob('*')),'III pre333 build/review members.')
