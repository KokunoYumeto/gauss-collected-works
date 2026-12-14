"""The finish check of GAUSS_STANDARD_CHECK, phase by phase. It prints `complete` only when the phase asked for is done (for the whole
edition, or for one volume with --volume); otherwise it lists what is still open.

   python tools/check_second_pass.py PACKAGE_DIR OUT_DIR --phase qa           phase 1: every existing page checked, the standard applied
   python tools/check_second_pass.py PACKAGE_DIR OUT_DIR --phase translation  phases 1 and 2: and every untranslated page translated
   python tools/check_second_pass.py PACKAGE_DIR OUT_DIR                      the whole task: phases 1 to 3, the commentary included
   (add --volume V to check one volume)

PACKAGE_DIR is the unpacked package as attached (repo/, records/, ...); OUT_DIR is your output tree: out/repo/ holds every file of
the edition you changed or added, at its path under repo/ (so the edition after your work is repo/ with out/repo/ laid over it), and
out/ holds the records the prompt names. Written by Claude Opus 5.5 (Anthropic) at effort max, 9 Dec 2026, from the finish check of
GAUSS_FINISH_ALL (7 Dec 2026)."""
import collections
import csv
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_pages  # noqa: E402  (the page check, tools/check_pages.py)

LEAF = re.compile(r"\\SourceLeaf\{(\d+)[a-z]?\}")
RECORD_COLS = ["volume", "scan page", "kind", "transcription made by", "original", "read against the scan by", "lines read",
               "differences found", "differences fixed", "corrections checked by", "not checked on this page", "english",
               "english read or translated by", "english checked by", "german", "german read or translated by", "german checked by"]
KINDS = {"text", "blank", "cover", "binding", "plate"}
ORIGINAL = {"read against the scan, as it stood", "read against the scan, corrected", "no text on the page"}
TRANSLATION = {"english": {"read against the original, as it stood", "read against the original, corrected", "translated in this run",
                           "already in English", "not translated yet", "no text on the page"},
               "german": {"read against the original, as it stood", "read against the original, corrected", "translated in this run",
                          "already in present-day German", "not translated yet", "no text on the page"}}
STANDARDS = ("CONSISTENCY.tsv", "GLOSSARY.tsv", "GLOSSARY_ATTESTATIONS.tsv", "GLOSSARY_INCONSISTENCIES.md", "TRANSLATION_CHOICES.tsv",
             "NOTATION.tsv", "STYLE.md")
PLACEHOLDERS = {"=", "unchanged", "same", "the same", "see above", "as above", "idem", "dito", "ditto", "unverändert", "wie oben",
                "siehe oben", "as before", "n/a", "-", "--", "—", "..."}
ALL_VOLUMES = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X.1", "X.2", "XI.1", "XI.2", "XII"]


def tsv(p):
    if not p.exists():
        return None
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def is_int(s):
    return bool(re.fullmatch(r"\d+", (s or "").strip()))


def record_problems(pkg, out, only, phase):
    problems = []
    rows = tsv(out / "PAGE_RECORD.tsv")
    if rows is None:
        return ["PAGE_RECORD.tsv missing (one row for each scan page of each volume, the columns of the prompt)"]
    with open(out / "PAGE_RECORD.tsv", encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
    if head != RECORD_COLS:
        return ["PAGE_RECORD.tsv: the columns must be exactly: %s" % " | ".join(RECORD_COLS)]
    untr = {(r["volume"], r["scan page"], r["language"]) for r in tsv(pkg / "records" / "UNTRANSLATED.tsv") or []}
    have = {}
    bad = collections.defaultdict(list)
    for r in rows:
        key = (r["volume"], r["scan page"])
        if only and key[0] != only:
            continue
        have[key] = r
        g = lambda c: (r.get(c) or "").strip()
        kind = g("kind")
        if kind not in KINDS:
            bad["a kind outside the list"].append(key)
        if g("original") not in ORIGINAL:
            bad["an 'original' value outside the list"].append(key)
        for lang in ("english", "german"):
            if g(lang) not in TRANSLATION[lang]:
                bad["a '%s' value outside the list" % lang].append(key)
        if kind in ("blank", "cover", "binding"):
            if not (g("original") == g("english") == g("german") == "no text on the page"):
                bad["a blank page, cover or binding not recorded as 'no text on the page' in all three editions"].append(key)
            continue
        if g("original") not in ("read against the scan, as it stood", "read against the scan, corrected"):
            bad["a page with print on it not read against its scan in this run"].append(key)
        for col in ("transcription made by", "read against the scan by", "not checked on this page"):
            if not g(col):
                bad["no '%s'" % col].append(key)
        if not is_int(g("lines read")) or (kind == "text" and int(g("lines read")) == 0):
            bad["no number of printed lines read against the scan"].append(key)
        if not (is_int(g("differences found")) and is_int(g("differences fixed"))) or g("differences found") != g("differences fixed"):
            bad["differences found against the scan not all fixed, or not counted"].append(key)
        elif g("original") == "read against the scan, as it stood" and g("differences found") != "0":
            bad["'as it stood' with differences found"].append(key)
        elif g("original") == "read against the scan, corrected":
            if g("differences found") == "0":
                bad["'corrected' with no difference found"].append(key)
            if not g("corrections checked by") or g("corrections checked by") == g("read against the scan by"):
                bad["corrections of the original not checked against the scan by a second worker"].append(key)
        for lang in ("english", "german"):
            v = g(lang)
            by, chk = g(lang + " read or translated by"), g(lang + " checked by")
            listed = (key[0], key[1], lang) in untr
            if v == "not translated yet":
                if not listed:
                    bad["'not translated yet' in %s for a page records/UNTRANSLATED.tsv does not list" % lang].append(key)
                elif phase != "qa":
                    bad["a page of records/UNTRANSLATED.tsv not yet translated into %s (phase 2)" % lang].append(key)
                continue
            if listed and v != "translated in this run":
                bad["a page of records/UNTRANSLATED.tsv recorded in %s as neither 'not translated yet' nor 'translated in this run'" % lang].append(key)
                continue
            if v == "translated in this run":
                if not listed:
                    bad["'translated in this run' in %s for a page that had a translation" % lang].append(key)
                if not by or not chk or by == chk:
                    bad["%s translated in this run, without a translator and a second worker who read it against its source" % lang].append(key)
            elif v in ("read against the original, as it stood", "read against the original, corrected"):
                if not by:
                    bad["%s read against the original, with no reader" % lang].append(key)
                if v.endswith("corrected") and (not chk or chk == by):
                    bad["%s corrections not checked by a second worker" % lang].append(key)
            elif v not in ("already in English", "already in present-day German"):
                bad["a %s page with print on it neither read, translated nor already in the language" % lang].append(key)
    for r in tsv(pkg / "records" / "LEAVES.tsv") or []:
        if only and r["volume"] != only:
            continue
        if (r["volume"], r["scan page"]) not in have:
            bad["a scan page of records/LEAVES.tsv with no row"].append((r["volume"], r["scan page"]))
    for what, keys in bad.items():
        problems.append("PAGE_RECORD.tsv: %d rows with %s (first: %s)" % (len(keys), what, ", ".join("%s p.%s" % k for k in keys[:6])))
    return problems


def row_problems(pkg, out, only):
    problems = []
    for name, reason_col in (("CHANGES_ORIGINAL.tsv", "what the scan shows"), ("CHANGES_EN.tsv", "why"), ("CHANGES_DE.tsv", "why")):
        rows = [r for r in tsv(out / name) or [] if not only or r.get("volume") == only]
        ph = [r for r in rows if (r.get("after") or "").strip().lower() in PLACEHOLDERS]
        if ph:
            problems.append("%s: %d rows whose 'after' is a placeholder, not the text (first: %s)" % (
                name, len(ph), "; ".join("%s p.%s %r" % (r.get("volume"), r.get("scan page"), r.get("after")) for r in ph[:3])))
        own = [r for r in rows if (r.get("kind") or "").strip() != "standard"]
        texts = collections.Counter(re.sub(r"\s+", " ", (r.get(reason_col) or "")).strip().lower() for r in own)
        empty = texts.pop("", 0)
        if empty:
            problems.append("%s: %d rows (other than kind standard) with no '%s'" % (name, empty, reason_col))
        rep = {t: n for t, n in texts.items() if n > 3}
        if rep:
            problems.append("%s: %d '%s' texts used on more than three rows, which say it for no place (first: %r)" % (
                name, len(rep), reason_col, next(iter(rep))[:80]))
        std = [r for r in rows if (r.get("kind") or "").strip() == "standard" and not (r.get(reason_col) or "").strip()]
        if std:
            problems.append("%s: %d rows of kind standard that name no row of the standard" % (name, len(std)))
    want = [r for r in tsv(pkg / "records" / "DOUBTS_ALL.tsv") or [] if not only or r.get("volume") == only]
    done_rows = tsv(out / "DOUBTS_DONE.tsv") or []
    done = {r.get("id") for r in done_rows}
    missing = [r["id"] for r in want if r["id"] not in done]
    if missing:
        problems.append("DOUBTS_DONE.tsv: %d places of records/DOUBTS_ALL.tsv without their row (first: %s)" % (
            len(missing), ", ".join(missing[:8])))
    texts = collections.Counter(re.sub(r"\s+", " ", (r.get("what the scan shows") or "")).strip().lower()
                                for r in done_rows if not only or r.get("volume") == only)
    if texts.get("", 0):
        problems.append("DOUBTS_DONE.tsv: %d rows with no 'what the scan shows'" % texts[""])
    texts.pop("", None)
    rep = [t for t, n in texts.items() if n > 3]
    if rep:
        problems.append("DOUBTS_DONE.tsv: %d 'what the scan shows' texts used on more than three rows (first: %r)" % (len(rep), rep[0][:80]))
    return problems


def overlay(pkg, out):
    files = {}
    for base in (pkg / "repo", out / "repo"):
        if base.exists():
            for f in base.rglob("*"):
                if f.is_file():
                    files[f.relative_to(base).as_posix()] = f
    for r in tsv(out / "DELETED.tsv") or []:
        files.pop(r.get("path", ""), None)
    return files


def leaves(files, prefix):
    s = set()
    for p, f in files.items():
        if p.startswith(prefix) and p.endswith(".tex"):
            t = re.sub(r"(?<!\\)%[^\n]*", "", f.read_text(encoding="utf-8", errors="replace"))
            s.update(int(x) for x in LEAF.findall(t))
    return s


def main():
    pkg, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    only = sys.argv[sys.argv.index("--volume") + 1] if "--volume" in sys.argv else None
    phase = sys.argv[sys.argv.index("--phase") + 1] if "--phase" in sys.argv else "all"
    if phase not in ("qa", "translation", "all"):
        sys.exit("--phase is qa, translation, or left out for the whole task")
    problems = []

    def need(cond, msg):
        if not cond:
            problems.append(msg)

    for f in STANDARDS:
        p = out / "standards" / f
        need(p.exists() and p.stat().st_size > 200, "the standard: standards/%s missing or empty" % f)
    need((out / "QA_ACCOUNT.md").exists() and (out / "QA_ACCOUNT.md").stat().st_size > 2000,
         "QA_ACCOUNT.md missing or short (the account of what phase 1 checked and did not, and of every shortcut named in the prompt)")
    vols = [v for v in tsv(pkg / "records" / "VOLUMES.tsv") or [] if not only or v["volume"] == only]
    need(vols, "no volume %r in records/VOLUMES.tsv" % only)
    files = overlay(pkg, out)
    eds = tsv(out / "EDITIONS.tsv")
    need(eds is not None, "EDITIONS.tsv missing (volume, edition, folder under repo/, main file, engine)")
    where = {(r.get("volume"), r.get("edition")): (r.get("folder") or "").strip("/") + "/" for r in eds or []}
    rec = {(r.get("volume"), r.get("scan page")): r for r in tsv(out / "PAGE_RECORD.tsv") or []}
    untr = {(r["volume"], r["scan page"], r["language"]) for r in tsv(pkg / "records" / "UNTRANSLATED.tsv") or []}
    builds = tsv(out / "BUILDS.tsv")
    need(builds is not None, "BUILDS.tsv missing (volume, edition, main file, engine, pages, errors, overfull over 2pt, missing characters)")
    built = {(r.get("volume"), r.get("edition")): r for r in builds or []}
    for v in vols:
        name, n = v["volume"], int(v["scan pages"])
        cover = v["GDZ cover sheet is page 1"] == "yes"
        existing = [ed for ed, col in (("english", "English in repo/"), ("german", "German in repo/"))
                    if (v.get(col) or "").strip() and not (v.get(col) or "").strip().startswith("(not")]
        eds_needed = ["original"] + (existing if phase == "qa" else ["english", "german"])
        for ed in eds_needed:
            folder = where.get((name, ed))
            if not folder:
                problems.append("%s: no %s edition in EDITIONS.tsv" % (name, ed))
                continue
            have = leaves(files, folder)
            missing = []
            for p in range(2 if cover else 1, n + 1):
                r = rec.get((name, str(p)))
                if r and (r.get("kind") or "").strip() in ("blank", "cover", "binding"):
                    continue
                if ed != "original" and phase == "qa" and (name, str(p), ed) in untr:
                    continue
                if p not in have:
                    missing.append(p)
            if missing:
                problems.append("%s %s: %d scan pages without \\SourceLeaf in %s (first: %s)" % (name, ed, len(missing), folder, missing[:8]))
            if ed != "original":
                rep = out / ("REPORT_%s_%s.tsv" % (ed, name))
                need(rep.exists(), "no %s (tools/check_parts.py over the %s edition of %s)" % (rep.name, ed, name))
            b = built.get((name, ed))
            if builds is not None and not b:
                problems.append("BUILDS.tsv: %s %s not built" % (name, ed))
            for col in ("errors", "overfull over 2pt", "missing characters"):
                if b and (b.get(col) or "0").strip() not in ("0", ""):
                    problems.append("BUILDS.tsv: %s %s has %s = %s" % (name, ed, col, b.get(col)))
    rows, left, read = check_pages.evaluate(pkg, out, only)
    for kind, k in sorted(left.items()):
        first = [r for r in rows if r[3] == kind and not r[5]][:3]
        problems.append("page check: %d %s defects without an exception (first: %s)" % (
            k, kind, "; ".join("%s %s p.%s %s" % (r[0], r[1], r[2], r[4][:60]) for r in first)))
    problems.extend(record_problems(pkg, out, only, phase))
    problems.extend(row_problems(pkg, out, only))
    for f in ("WORKFLOW.md", "SOURCE_SLIPS.tsv", "DOUBTS_DONE.tsv", "CHANGES_ORIGINAL.tsv", "CHANGES_EN.tsv", "CHANGES_DE.tsv",
              "TERMS_ADDED.tsv", "NOTES.tsv", "OTHER_RIGHTS.tsv", "RIGHTS.tsv", "FINISHED_VOLUMES.tsv", "PROGRESS.tsv",
              "TYPESETTING.md", "README.md", "OPEN_DECISIONS.md", "CHECK_EVENTS.tsv", "FEEDBACK.md", "CHANGED_FILES.tsv",
              "PAGE_RECORD.tsv", "ILLUSTRATIONS.tsv", "CHECK_PAGES.tsv", "ASTRA_NOTES_DONE.tsv"):
        need((out / f).exists(), "%s missing" % f)
    if phase == "all":
        for v in (ALL_VOLUMES if not only else [only]):
            c = out / "COMMENTARY" / ("%s.md" % v.replace(".", ""))
            need(c.exists() and c.stat().st_size > 1000, "phase 3: COMMENTARY/%s missing or short" % c.name)
    if problems:
        print("NOT COMPLETE (phase %s%s): %d open points" % (phase, ", volume %s" % only if only else "", len(problems)))
        for p in problems[:400]:
            print(" -", p)
        if len(problems) > 400:
            print(" ... and %d more" % (len(problems) - 400))
        sys.exit(1)
    print("complete (phase %s%s)" % (phase, ", volume %s" % only if only else ""))


if __name__ == "__main__":
    main()
