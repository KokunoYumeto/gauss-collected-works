#!/usr/bin/env python3
"""Preserve IV's actual pre-A0006 build/review for scheduled checkpoint06."""
import shutil
from c3_records import OUT, append_markdown

base = OUT / 'reviews/IV'
dest = base / 'before_485_fix'
if dest.exists():
    raise FileExistsError(dest)
dest.mkdir()
for edition in ('original', 'english', 'german'):
    shutil.copytree(OUT / 'builds/IV' / edition, dest / 'builds' / edition)
    shutil.copytree(base / edition, dest / 'reviews' / edition)
(dest / 'RETENTION.md').write_text('''# Superseded Volume IV build and actual review

The retained PDFs and review images precede the bounded A0006 correction of the
Basdahl Postament seconds cell on native leaf485, from22.087 to the actually
printed33.087, in all three editions. The pre-fix actual-view receipts identify
their historical PDF and image hashes, including the discovery of the error.
Edition source files are not copied here.

These superseded assets enter scheduled checkpoint06. Later checkpoints and the
final ZIP retain this receipt and the current build/review. The checkpoint06
save receipt supplies the archive part names and hashes containing these assets.

Historical path mapping: out/builds/IV/<edition>/... maps to builds/<edition>/...
here; out/reviews/IV/<edition>/... maps to reviews/<edition>/... here. The exact
post-fix rendered-image comparison associates unchanged actual views with the
new PDF. Every changed reviewed region requires a new actual native/PDF view.
''')
append_markdown('OPEN_DECISIONS.md', '\nThe pre-A0006 Volume IV builds and actual-review assets are retained under `reviews/IV/before_485_fix/` for their first scheduled save in checkpoint06. Later archives retain the retention receipt and current review. Exact image equality carries unchanged viewed regions; changed reviewed regions receive new actual native/PDF readings.\n')
print('Retained', sum(p.is_file() for p in dest.rglob('*')), 'IV pre485 build/review members.')
