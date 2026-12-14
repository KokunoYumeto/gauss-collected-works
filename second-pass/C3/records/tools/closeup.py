"""Close-ups from a page scan at its own resolution, enlarged without smoothing (so no detail is invented and none is lost).

An image viewer shows a large image reduced to fit its window, and a reduced image loses exactly what a close-up is for: the
subscripts, primes, decimal commas and small digits. So every close-up this tool writes is kept at most MAXW pixels wide (default
1800) and MAXH high (default 1800): it cuts narrower pieces instead of shrinking. If an image you are shown is smaller than the file
it came from, the viewer has reduced it: cut a smaller piece.

   python closeup.py bands SCAN OUT_DIR [LINES] [FACTOR] [MAXW]
        measure the page's line pitch and cut the text area into bands about LINES printed lines high (default 4), each overlapping
        the next by about one line, so that every printed line is whole in some band; each band is cut into as many side-by-side
        pieces as it takes, overlapping by a tenth of a piece, for every piece to be shown enlarged FACTOR times (default 2) within
        MAXW pixels; writes OUT_DIR/band_NN_K.png and OUT_DIR/bands.tsv (band, piece, x0, y0, x1, y1 in scan pixels, factor).
   python closeup.py region SCAN OUT.png X0 Y0 X1 Y1 [FACTOR] [MAXW]
        cut the box (pixels of the scan; or fractions of the page when all four are between 0 and 1) and enlarge it FACTOR times
        (default 4), nearest neighbour. If FACTOR would make it wider than MAXW, the factor is lowered and a warning printed: cut a
        smaller box for a place that needs the full enlargement.
   python closeup.py lines SCAN
        print the runs of inked rows (y0, y1, height in pixels); lines that touch come out as one run.

Works on 1-bit scans (the Göttingen PNGs) and on grey or colour scans (the second witnesses) alike. Written for the Gauss finishing
task by Claude Opus 5.5 (Anthropic) at effort max, 7 Dec 2026."""
import math
import pathlib
import sys

from PIL import Image

MAXH = 1800


def load(path):
    im = Image.open(path)
    if im.mode not in ("1", "L"):
        im = im.convert("L")
    return im


def profile(im):
    """ink per row of the text area"""
    g = im.convert("L")
    w, h = g.size
    g = g.crop((int(w * 0.04), 0, int(w * 0.96), h))
    px = g.load()
    W = g.size[0]
    return [sum(1 for x in range(0, W, 2) if px[x, y] < 128) for y in range(h)], W // 2


def text_lines(im):
    """rows of the page that carry ink, grouped into runs (y0, y1); lines that touch come out as one run"""
    prof, W = profile(im)
    thr = max(2, int(0.004 * W))
    lines, inside, start = [], False, 0
    for y, n in enumerate(prof):
        if n >= thr and not inside:
            inside, start = True, y
        elif n < thr and inside:
            inside = False
            if y - start >= 3:
                lines.append([start, y])
    if inside:
        lines.append([start, len(prof)])
    return lines


def pitch(prof):
    """the distance between printed lines, by autocorrelation of the row profile"""
    n = len(prof)
    m = sum(prof) / max(1, n)
    d = [v - m for v in prof]
    best, bl = None, 60
    for lag in range(25, 220):
        c = sum(d[i] * d[i + lag] for i in range(0, n - lag, 2))
        if best is None or c > best:
            best, bl = c, lag
    return bl


def ink_columns(im, y0, y1):
    """left and right edge of the ink in rows y0..y1"""
    g = im.convert("L").crop((0, y0, im.size[0], y1))
    px = g.load()
    w, h = g.size
    cols = [x for x in range(0, w, 2) if any(px[x, y] < 128 for y in range(0, h, 2))]
    if not cols:
        return 0, w
    return max(0, cols[0] - 12), min(w, cols[-1] + 12)


def enlarge(im, factor):
    w, h = im.size
    return im.resize((max(1, int(w * factor)), max(1, int(h * factor))), Image.NEAREST)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "region":
        scan, out = sys.argv[2], sys.argv[3]
        box = [float(v) for v in sys.argv[4:8]]
        factor = float(sys.argv[8]) if len(sys.argv) > 8 else 4
        maxw = int(sys.argv[9]) if len(sys.argv) > 9 else 1800
        im = load(scan)
        if all(0 <= v <= 1 for v in box):
            w, h = im.size
            box = [box[0] * w, box[1] * h, box[2] * w, box[3] * h]
        c = im.crop(tuple(int(v) for v in box))
        f = min(factor, maxw / c.size[0], MAXH / c.size[1])
        if f < factor:
            print("WARNING: the box is too large to be shown enlarged %gx; enlarged %.2fx instead. Cut a smaller box." % (factor, f))
        enlarge(c, f).save(out)
        print(out, "box", [int(v) for v in box], "size", c.size, "enlarged %.2fx" % f)
    elif cmd == "bands":
        scan, outd = sys.argv[2], pathlib.Path(sys.argv[3])
        per = int(sys.argv[4]) if len(sys.argv) > 4 else 4
        factor = float(sys.argv[5]) if len(sys.argv) > 5 else 2
        maxw = int(sys.argv[6]) if len(sys.argv) > 6 else 1800
        outd.mkdir(parents=True, exist_ok=True)
        im = load(scan)
        w, h = im.size
        prof, W = profile(im)
        thr = max(2, int(0.004 * W))
        ink = [y for y, v in enumerate(prof) if v >= thr]
        if not ink:
            print("no ink found")
            return
        top, bot = max(0, ink[0] - 10), min(h, ink[-1] + 10)
        p = pitch(prof[top:bot])
        height = min(int(per * p + p * 0.6), int(MAXH / factor))
        step = max(p, height - int(1.3 * p))
        x0, x1 = ink_columns(im, top, bot)
        width = x1 - x0
        npieces = max(1, math.ceil(width * factor / maxw - 1e-9))
        while npieces > 1 and (width / npieces) * 1.1 * factor > maxw:
            npieces += 1
        if npieces > 1 and (width / npieces) * 1.1 * factor > maxw:
            npieces += 1
        pw = int(width / npieces * (1.1 if npieces > 1 else 1.0))
        starts = [x0] if npieces == 1 else [int(x0 + i * (width - pw) / (npieces - 1)) for i in range(npieces)]
        rows = ["band\tpiece\tx0\ty0\tx1\ty1\tfactor\tline pitch (px)"]
        k, y = 0, top
        while True:
            y1 = min(bot, y + height)
            k += 1
            for i, sx in enumerate(starts, 1):
                ex = min(x1, sx + pw)
                piece = im.crop((sx, y, ex, y1))
                f = min(factor, maxw / piece.size[0], MAXH / piece.size[1])
                enlarge(piece, f).save(outd / ("band_%02d_%d.png" % (k, i)))
                rows.append("%d\t%d\t%d\t%d\t%d\t%d\t%.2f\t%d" % (k, i, sx, y, ex, y1, f, p))
            if y1 >= bot:
                break
            y += step
        (outd / "bands.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
        print("line pitch %d px; %d bands of %d px, step %d, each in %d piece(s) of %d px, enlarged %gx -> %s"
              % (p, k, height, step, len(starts), pw, factor, outd))
    elif cmd == "lines":
        im = load(sys.argv[2])
        for a, b in text_lines(im):
            print(a, b, b - a)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
