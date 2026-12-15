"""The finish check of GAUSS_STANDARD_CHECK_C3 and GAUSS_STANDARD_CHECK_C4: every place settled on the scan, with its records,
and (since C4) every one of the 99 table pages read only once read whole again, figure by figure.

Run in the folder where the attachments are unpacked:   python tools/check_places.py . out
It prints `complete (places)` or `NOT COMPLETE (places): N open points`, and writes every open point to out/CHECK_PLACES.tsv.
With --volume V it checks one volume (its places, its note files, its build): `complete (places, volume V)`.

Written for this run by Claude Opus 5.5 (Anthropic) at effort max, 13 Dec 2026; the table pages added 14 Dec 2026 for C4."""
import csv
import pathlib
import re
import sys
from collections import Counter, defaultdict

csv.field_size_limit(10 ** 9)
VOLS = ["I", "II", "III", "IV", "VI", "VIII", "IX", "VII", "V", "X.1", "XI.1", "X.2", "XI.2", "XII"]
TRANSLATED = {"I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X.1", "XI.1"}
OUTCOMES = ["right as it stands", "corrected", "doubt resolved, mark removed", "doubt kept", "source slip kept as printed",
            "settled by the second witness", "notation applied", "exception recorded", "not about the text"]
TRANSL = ["carried into English and German", "no counterpart in the translations", "no translation of this volume yet", "nothing changed"]
NEEDS_CHECKER = {"corrected", "doubt resolved, mark removed", "source slip kept as printed", "settled by the second witness",
                 "notation applied"}
CHANGES_TEXT = {"corrected", "doubt resolved, mark removed", "notation applied"}
DONE_COLS = ["id", "volume", "scan page", "file (under repo/)", "line", "what the scan shows", "outcome", "translations", "read by",
             "checked by"]
TABLE_PAGES = {'VII': [184, 189, 390, 391, 392, 393, 395, 396, 397, 398, 568, 569, 570], 'XI.1': [344, 345, 356, 357, 358, 359, 365, 367, 369, 371, 377, 379, 380, 381, 382, 384, 385, 387, 389, 390, 391, 395, 396, 398, 411, 417, 418, 419, 420, 423, 425, 426, 428, 429, 436, 437, 439, 440, 443, 445, 447, 448, 454, 455, 457, 460, 461, 480, 489, 490, 491, 492, 493, 495, 496, 497, 501, 502, 503, 504, 506, 507, 524], 'XI.2': [57, 111, 132, 152, 153, 155, 171, 172, 175, 199, 201, 205, 216, 223, 228, 258, 259, 261, 263, 264, 298, 301, 306]}
TABLE_KIND = "table page read once, read whole again"
ADDED_COLS = ["id", "volume", "scan page", "file (under repo/)", "line", "kind", "what the note says", "note file"]
READ_COLS = ["file", "volume", "places it marks", "read by"]
PLACEHOLDER = re.compile(r"^\s*(=|-|—|–|\.+|same|as above|see above|unchanged|as before|ditto|todo|tbd|n/?a|none|\[\.\.\.\]|idem)\s*$", re.I)
UNICODE_MATH = re.compile("[∑∫√≤≥≠≈∈∉⊂⊃∪∩×÷±∓"
                          "∞∂∇′″°⋅]")


def read(path):
    if not path.exists():
        return None, []
    with open(path, encoding="utf-8", newline="") as fh:
        r = csv.reader(fh, delimiter="\t")
        rows = list(r)
    if not rows:
        return [], []
    head = rows[0]
    return head, [dict(zip(head, x + [""] * (len(head) - len(x)))) for x in rows[1:] if any(c.strip() for c in x)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    vol_only = None
    if "--volume" in sys.argv:
        vol_only = sys.argv[sys.argv.index("--volume") + 1]
        args = [a for a in args if a != vol_only]
    root = pathlib.Path(args[0] if args else ".")
    out = pathlib.Path(args[1]) if len(args) > 1 else root / "out"
    if not out.is_absolute():
        out = root / out
    probs = []

    def bad(kind, where, what):
        probs.append([kind, where, what])

    _, plist = read(root / "records" / "PLACES_C3.tsv")
    if not plist:
        print("NOT COMPLETE (places): records/PLACES_C3.tsv not found under", root)
        sys.exit(1)
    head, added = read(out / "PLACES_ADDED_BY_RUN.tsv")
    if head is not None and head and head != ADDED_COLS:
        bad("columns", "PLACES_ADDED_BY_RUN.tsv", "the columns must be exactly: " + ", ".join(ADDED_COLS))
    places = {r["id"]: r for r in plist}
    for r in added:
        if not re.fullmatch(r"A\d{4,}", r.get("id", "")):
            bad("added place", r.get("id", ""), "an added place has an id A0001, A0002, ...")
        if r["id"] in places:
            bad("added place", r["id"], "id used twice")
        if not r.get("note file", "").strip() or not r.get("what the note says", "").strip():
            bad("added place", r["id"], "the note file and what the note says are given")
        places[r["id"]] = r
    if vol_only:
        places = {k: v for k, v in places.items() if v["volume"] == vol_only}

    head, done = read(out / "PLACES_DONE.tsv")
    if head is None:
        bad("file", "PLACES_DONE.tsv", "missing")
        head, done = DONE_COLS, []
    elif head != DONE_COLS:
        bad("columns", "PLACES_DONE.tsv", "the columns must be exactly: " + ", ".join(DONE_COLS))
    byid, texts = defaultdict(list), Counter()
    for r in done:
        byid[r["id"]].append(r)
        texts[re.sub(r"\s+", " ", r.get("what the scan shows", "").strip().lower())] += 1
    for pid in byid:
        if pid not in places and (not vol_only or (byid[pid][0].get("volume") == vol_only)):
            bad("place", pid, "a row of PLACES_DONE.tsv whose id is in neither records/PLACES_C3.tsv nor PLACES_ADDED_BY_RUN.tsv")

    chg = {}
    for name in ("CHANGES_ORIGINAL.tsv", "CHANGES_EN.tsv", "CHANGES_DE.tsv"):
        h, rows = read(out / name)
        ids = Counter()
        if h is not None and h and h[-1] != "place":
            bad("columns", name, "the last column is `place`, the id of the place a change belongs to (empty on C2's rows)")
        for r in rows:
            p = r.get("place", "").strip()
            if p:
                ids[p] += 1
                if r.get("before", "") == r.get("after", ""):
                    bad("change", "%s %s" % (name, p), "before and after are the same")
        chg[name] = ids
    side = {}
    for name in ("DOUBTS.tsv", "SOURCE_SLIPS.tsv", "VARIANTS.tsv", "CHECK_PAGES_EXCEPTIONS.tsv", "NOTATION_APPLIED.tsv"):
        h, rows = read(out / name)
        ids = set()
        for r in rows:
            for p in re.split(r"[,\s]+", r.get("place id", "") or r.get("place ids", "")):
                if p:
                    ids.add(p)
        side[name] = ids
    rex = (out / "REPORT_EXCEPTIONS.md").read_text(encoding="utf-8") if (out / "REPORT_EXCEPTIONS.md").exists() else ""

    # the 99 table pages read only once (C3's message 002, now the section of C4's prompt)
    for v, plist_v in TABLE_PAGES.items():
        if vol_only and v != vol_only:
            continue
        rows_v = {}
        for r in added:
            if r.get("volume") == v and r.get("kind", "").strip() == TABLE_KIND:
                n = re.sub(r"\D", "", r.get("scan page", ""))
                if n:
                    rows_v[int(n)] = r
        for n in plist_v:
            where = "%s scan %d" % (v, n)
            if n not in rows_v:
                bad("table page", where, "no row of PLACES_ADDED_BY_RUN.tsv with kind `%s` for this page" % TABLE_KIND)
            code = v.replace(".", "")
            f = [out / "table_reread" / ("%s_s%04d.tex" % (c, n)) for c in (code, v)]
            f = [x for x in f if x.exists()]
            if not f:
                bad("table page", where, "no reading out/table_reread/%s_s%04d.tex" % (code, n))
            elif len(re.findall(r"\d", f[0].read_text(encoding="utf-8", errors="replace"))) < 20:
                bad("table page", where, "the reading %s holds almost no figures: write every figure of the page" % f[0].name)

    per_vol = defaultdict(lambda: [0, 0])
    for pid, p in places.items():
        v = p["volume"]
        per_vol[v][0] += 1
        rows = byid.get(pid, [])
        if not rows:
            bad("open place", pid, "%s scan %s: no row in PLACES_DONE.tsv" % (v, p.get("scan page", "")))
            continue
        if len(rows) > 1:
            bad("place", pid, "more than one row in PLACES_DONE.tsv")
        r = rows[0]
        ok = True
        o, t, w = r.get("outcome", "").strip(), r.get("translations", "").strip(), r.get("what the scan shows", "").strip()
        if o not in OUTCOMES:
            bad("outcome", pid, "outcome %r is not in the list" % o); ok = False
        if t not in TRANSL:
            bad("translations", pid, "translations %r is not in the list" % t); ok = False
        if not w or PLACEHOLDER.match(w) or len(w) < 12:
            bad("what the scan shows", pid, "says what the scan shows at this place, in words for this place"); ok = False
        elif texts[re.sub(r"\s+", " ", w.lower())] > 1:
            bad("what the scan shows", pid, "the same text stands on another row: say it for this place"); ok = False
        if UNICODE_MATH.search(w):
            bad("LaTeX", pid, "mathematics in Unicode in `what the scan shows`: write it in LaTeX, \\( ... \\)"); ok = False
        if not r.get("read by", "").strip():
            bad("read by", pid, "the worker who read the place"); ok = False
        if o in NEEDS_CHECKER and (not r.get("checked by", "").strip() or r["checked by"].strip() == r["read by"].strip()):
            bad("checked by", pid, "a second worker, not the reader, checks this outcome on the scan"); ok = False
        if o in CHANGES_TEXT and o != "notation applied" and not (chg["CHANGES_ORIGINAL.tsv"][pid] or chg["CHANGES_EN.tsv"][pid]
                                                                 or chg["CHANGES_DE.tsv"][pid]):
            bad("change", pid, "outcome %r without a row of CHANGES_ORIGINAL.tsv (or of CHANGES_EN/DE.tsv for a translation flag) with this place" % o); ok = False
        if o == "corrected" and v in TRANSLATED and t == "nothing changed" and chg["CHANGES_ORIGINAL.tsv"][pid]:
            # C4: two VI contents originals were corrected to readings already
            # present in both targets. Accept only their exact checked records.
            from counterpart_preservation import validate as validate_preserved_counterparts
            preserved, reason = validate_preserved_counterparts(root, out, pid, r)
            if not preserved:
                bad("translations", pid, "the original was corrected; unchanged targets require the exact preservation record: " + reason); ok = False
        if t == "carried into English and German" and not (chg["CHANGES_EN.tsv"][pid] and chg["CHANGES_DE.tsv"][pid]):
            bad("translations", pid, "`carried into English and German` without rows of CHANGES_EN.tsv and CHANGES_DE.tsv with this place"); ok = False
        if t == "no translation of this volume yet" and v in TRANSLATED:
            bad("translations", pid, "this volume has translations"); ok = False
        need = {"doubt kept": "DOUBTS.tsv", "source slip kept as printed": "SOURCE_SLIPS.tsv", "settled by the second witness": "VARIANTS.tsv",
                "notation applied": "NOTATION_APPLIED.tsv"}.get(o)
        if need and pid not in side[need]:
            bad("record", pid, "outcome %r without its row in %s (column `place id`)" % (o, need)); ok = False
        if o == "exception recorded" and pid not in side["CHECK_PAGES_EXCEPTIONS.tsv"] and pid not in rex:
            bad("record", pid, "an exception is recorded in CHECK_PAGES_EXCEPTIONS.tsv (column `place id`) or REPORT_EXCEPTIONS.md, with this id"); ok = False
        if ok:
            per_vol[v][1] += 1

    # the note files of the GPT-6 Astra sessions
    _, nf = read(root / "records" / "ASTRA_NOTE_FILES_C3.tsv")
    head, nr = read(out / "ASTRA_NOTE_FILES_READ.tsv")
    if head is not None and head and head != READ_COLS:
        bad("columns", "ASTRA_NOTE_FILES_READ.tsv", "the columns must be exactly: " + ", ".join(READ_COLS))
    readm = {r["file"]: r for r in nr}
    for r in nf:
        if vol_only and r["volume"] != vol_only:
            continue
        x = readm.get(r["file"])
        if not x:
            bad("note file", r["file"], "not read yet: no row in ASTRA_NOTE_FILES_READ.tsv")
            continue
        if not x.get("read by", "").strip():
            bad("note file", r["file"], "read by whom")
        ids = [i for i in re.split(r"[,\s]+", x.get("places it marks", "")) if i]
        if not ids:
            bad("note file", r["file"], "`places it marks`: the ids of its places (D, P or A), or `none`")
        for i in ids:
            if i != "none" and i not in places and not vol_only:
                bad("note file", r["file"], "names %s, which is in no list of places" % i)

    # the page check and the builds
    h, cp = read(out / "CHECK_PAGES.tsv")
    if h is None:
        bad("page check", "CHECK_PAGES.tsv", "run python tools/check_pages.py . out out/CHECK_PAGES.tsv")
    else:
        _, ex = read(out / "CHECK_PAGES_EXCEPTIONS.tsv")
        exk = {(r.get("volume"), r.get("edition"), r.get("scan page"), r.get("kind")) for r in ex}
        for r in cp:
            if r.get("kind") == "missing-page" or (vol_only and r.get("volume") != vol_only):
                continue
            if (r.get("volume"), r.get("edition"), r.get("scan page"), r.get("kind")) not in exk:
                bad("page check", "%s %s scan %s" % (r.get("volume"), r.get("edition"), r.get("scan page")), "%s: repair it, or list its exception" % r.get("kind"))
    _, prog = read(out / "PROGRESS_C3.tsv")
    pv = {r.get("volume"): r for r in prog}
    _, builds = read(out / "BUILDS.tsv")
    bv = defaultdict(list)
    for r in builds:
        bv[r.get("volume")].append(r)
    for v in VOLS:
        if vol_only and v != vol_only:
            continue
        if per_vol[v][0] and per_vol[v][1] == per_vol[v][0]:
            if v not in pv:
                bad("progress", v, "the volume's row of PROGRESS_C3.tsv")
            if not bv.get(v):
                bad("build", v, "no row of BUILDS.tsv: build each edition of the volume after its places")
            for r in bv.get(v, []):
                for c in ("errors", "missing characters"):
                    if r.get(c, "").strip() not in ("0", ""):
                        bad("build", "%s %s" % (v, r.get("edition")), "%s: %s" % (c, r.get(c)))

    with open(out / ("CHECK_PLACES.tsv" if not vol_only else "CHECK_PLACES_%s.tsv" % vol_only.replace(".", "")), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["kind", "where", "what"])
        w.writerows(probs)
    tot = sum(a for a, b in per_vol.values())
    ok = sum(b for a, b in per_vol.values())
    print("places settled with their records: %d of %d (%s)" % (ok, tot, ", ".join("%s %d/%d" % (v, per_vol[v][1], per_vol[v][0])
                                                                                for v in VOLS if per_vol[v][0])))
    scope = "places" + (", volume " + vol_only if vol_only else "")
    if probs:
        print("NOT COMPLETE (%s): %d open points (%s)" % (scope, len(probs), ", ".join("%s %d" % kv for kv in Counter(p[0] for p in probs).most_common())))
        sys.exit(1)
    print("complete (%s)" % scope)


if __name__ == "__main__":
    main()
