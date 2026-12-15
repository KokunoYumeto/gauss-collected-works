"""Render specified Hexagon PDF pages for actual visual reading; no reading credit.

Temporary images remain outside out/ and are excluded from checkpoints.
"""
import argparse
import hashlib
import pathlib

import fitz


def main():
    p = argparse.ArgumentParser()
    p.add_argument('part')
    p.add_argument('pages', nargs='+', type=int)
    p.add_argument('--dpi', type=int, default=150)
    args = p.parse_args()
    root = pathlib.Path(__file__).resolve().parents[2]
    pdf = root / 'out/hexagon' / args.part / (args.part + '.pdf')
    dest = root / '_hexagon_review' / args.part
    dest.mkdir(parents=True, exist_ok=True)
    with fitz.open(pdf) as doc:
        for n in args.pages:
            if not 1 <= n <= len(doc):
                raise ValueError(f'Page {n} outside {len(doc)} pages')
            image = dest / f'p{n:04d}.png'
            doc[n - 1].get_pixmap(matrix=fitz.Matrix(args.dpi / 72, args.dpi / 72),
                                 alpha=False).save(image)
            digest = hashlib.sha256(image.read_bytes()).hexdigest()
            print(f'{n}\t{image}\t{digest}')


if __name__ == '__main__':
    main()
