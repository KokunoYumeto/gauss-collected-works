#!/usr/bin/env python3
"""Build Volume VIII from eleven historical components and editorial appendices.

The default action is a read-only plan. --execute requires every known VIII
place to have a DONE row. Component PDFs and auxiliaries stay in scratch.
The original folio policy, translated continuous folios and translated CMEX
text mapper are retained. New References matter is configured separately from
the eleven historical components and is reported separately in build results.
"""
import argparse
import concurrent.futures
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

# The retained location is out/scripts/c4_build_VIII.py.
SCRIPT = Path(__file__).resolve()
ROOT = SCRIPT.parents[2] if SCRIPT.parent.name == "scripts" else SCRIPT.parent
OUT = ROOT / "out"
sys.path.insert(0, str(OUT / "scripts"))
import c3_records as records
from c3_tex_env import environment, ensure_xelatex
from c3_build import resource_measurement

records.WHO = "GPT-6 Astra (OpenAI), ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker "
BASES = {
    "original": "original-language/volume-VIII",
    "english": "translations/volume_VIII/english",
    "german": "translations/volume_VIII/german",
}
SKIP_DIRS = {"build", "__pycache__", ".git", "node_modules"}
SKIP_SUFFIXES = {
    ".aux", ".log", ".toc", ".out", ".fls", ".fdb_latexmk", ".synctex",
    ".gz", ".zip", ".7z", ".tar", ".xdv", ".dvi", ".pyc", ".pyo",
}


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def atomic_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                     prefix=path.name + ".", delete=False) as f:
        f.write(text)
        pending = Path(f.name)
    pending.replace(path)


def safe_relative(value):
    p = Path(value)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError("Unsafe supplied relative path: " + str(value))
    return p


def active_files(base):
    """Resolve out/repo over repo without changing either source tree."""
    inputs = {}
    for top in (ROOT / "repo" / base, OUT / "repo" / base):
        if not top.is_dir():
            continue
        for p in top.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(top)
            if any(x in SKIP_DIRS for x in rel.parts) or p.suffix.lower() in SKIP_SUFFIXES:
                continue
            # A previously assembled reader is not an input asset.
            if p.suffix.lower() == ".pdf" and len(rel.parts) == 1:
                continue
            inputs[rel] = p
    for required in ("volume.json", "assemble_reader.py"):
        if Path(required) not in inputs:
            raise FileNotFoundError(base + "/" + required)
    return inputs


def configured_components(volume):
    """Keep the historical catalog distinct from newly supplied paratext."""
    if len(volume["parts"]) != 11:
        raise ValueError("Expected the supplied eleven VIII components")
    seen = set()
    result = []
    for p, editorial in ([(p, False) for p in volume["parts"]]
                         + [(p, True) for p in volume.get("editorial_appendices", [])]):
        part = safe_relative(p["id"])
        if len(part.parts) != 1 or p["id"] in seen:
            raise ValueError("Invalid or repeated VIII component id")
        seen.add(p["id"])
        directory = safe_relative(p["directory"]) if editorial else Path("parts") / part
        if editorial and (not directory.parts or directory.parts[0] != "editorial_references"):
            raise ValueError("New VIII References matter must stay outside the historical parts")
        main = directory / safe_relative(p["main"])
        result.append(dict(p, directory=str(directory), editorial=editorial, entry=str(main)))
    return result


def describe(edition):
    inputs = active_files(BASES[edition])
    volume = json.loads(inputs[Path("volume.json")].read_text(encoding="utf-8"))
    for p in configured_components(volume):
        main = Path(p["entry"])
        if main not in inputs:
            raise FileNotFoundError(BASES[edition] + "/" + str(main))
    translated = edition != "original"
    if translated and Path("pdf_text_mapping.py") not in inputs:
        raise FileNotFoundError("The supplied translated CMEX mapper is missing")
    if translated and not volume.get("continuous_folios"):
        raise ValueError("The supplied translated continuous-folio setting changed")
    if not translated and volume.get("continuous_folios", False):
        raise ValueError("Do not change the supplied original folio policy")
    return inputs, volume


def require_done():
    known = {k for k, v in records.places().items() if v["volume"] == "VIII"}
    done = {r["id"] for r in records.read_tsv("PLACES_DONE.tsv")
            if r["volume"] == "VIII"}
    missing = sorted(known - done)
    if missing:
        raise RuntimeError("VIII places remain open; no compiler started: " + ", ".join(missing))


def stage(edition, inputs, resume=False):
    work = ROOT / "build" / "VIII_c4" / edition
    work.mkdir(parents=True, exist_ok=True)
    source = work / "source_tree"
    components = work / "components"
    for directory in (source, components):
        if directory.exists() and (directory == source or not resume):
            shutil.rmtree(directory)
        directory.mkdir(exist_ok=True)
    identities = {}
    for rel, origin in sorted(inputs.items(), key=lambda x: str(x[0])):
        target = source / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        # Assemblers resolve __file__, so materialize their unchanged Python
        # files in this merged tree. TeX and image inputs can remain symlinks.
        if origin.suffix == ".py":
            shutil.copyfile(origin, target)
        else:
            target.symlink_to(origin.resolve())
        identities[str(rel)] = {"path": str(origin.relative_to(ROOT)), "sha256": sha(origin)}
    return work, source, components, identities


def component_tree_hash(identities, identifier, directory=None):
    prefix = (directory or "parts/" + identifier) + "/"
    selected = {k: v for k, v in identities.items()
                if k.startswith(prefix) or not k.startswith("parts/")}
    material = "\n".join(k + "\0" + selected[k]["sha256"] for k in sorted(selected))
    return hashlib.sha256(material.encode()).hexdigest(), len(selected)


def log_diagnostics(log, returncode):
    errors = len(re.findall(r"^! ", log, re.M))
    if returncode and not errors:
        errors = 1
    over = [float(x) for x in re.findall(
        r"Overfull \\[hv]box \(([-.\d]+)pt too (?:wide|high)\)", log)]
    return {
        "errors": errors,
        "missing characters": len(re.findall(r"Missing character:", log, re.I)),
        "overfull over 2pt": sum(x > 2 for x in over),
        "largest overfull pt": max(over, default=0),
        "undefined references": len(re.findall(
            r"(?:Reference|Citation) .* undefined|There were undefined references", log)),
        "font warnings": len(re.findall(
            r"(?:Font shape .* not available|Some font shapes were not available)", log)),
    }


def run_component(engine, env, source, work, part, first_page, retained):
    import fitz
    identifier = part["id"]
    directory = work / identifier
    directory.mkdir()
    entry = part["main"]
    if first_page is not None:
        wrapper = directory / "reader_entry.tex"
        wrapper.write_text(
            rf"\AtBeginDocument{{\setcounter{{page}}{{{first_page}}}}}" + "\n"
            + rf"\input{{{entry}}}" + "\n", encoding="utf-8")
        entry = str(wrapper)
    args = [engine, "-interaction=nonstopmode", "-halt-on-error",
            "-file-line-error", "-no-shell-escape",
            "-output-directory=" + str(directory), "-jobname=source", entry]
    returncode = 0
    passes = []
    for n in (1, 2):
        transcript = directory / f"pass-{n}.txt"
        with transcript.open("wb") as stream:
            proc = subprocess.run(args, cwd=source / part["directory"],
                                  env=env, stdout=stream, stderr=subprocess.STDOUT)
        returncode = proc.returncode
        passes.append({"pass": n, "return code": returncode, "transcript sha256": sha(transcript)})
        if returncode:
            break
    raw_log = directory / "source.log"
    log = raw_log.read_text(errors="replace") if raw_log.exists() else transcript.read_text(errors="replace")
    if returncode:
        text = transcript.read_text(errors="replace")
        if text not in log:
            log += "\nActual failed process transcript:\n" + text
    log_group = "editorial_appendices" if part["editorial"] else "parts"
    log_path = retained / log_group / (identifier + ".log")
    atomic_text(log_path, log)
    diagnostic = log_diagnostics(log, returncode)
    pdf = directory / "source.pdf"
    pages = 0
    if not returncode and pdf.exists():
        with fitz.open(pdf) as doc:
            pages = len(doc)
    result = {
        "id": identifier, "entry": part["entry"], "editorial": part["editorial"],
        "command": args, "continuous first folio": first_page,
        "passes": passes, "pages": pages, "return code": returncode,
        **diagnostic, "log": str(log_path.relative_to(OUT)), "log sha256": sha(log_path),
        "scratch pdf": str(pdf.relative_to(ROOT)) if pages else None,
        "pdf sha256": sha(pdf) if pages else None,
    }
    return result, pdf


def run_logged(args, cwd, env, destination):
    with destination.open("wb") as stream:
        run = subprocess.run(args, cwd=cwd, env=env, stdout=stream, stderr=subprocess.STDOUT)
    if run.returncode:
        raise RuntimeError(f"Process failed ({run.returncode}); see {destination}")


def build_one(edition, engine, env, resume=False):
    import fitz
    inputs, volume = describe(edition)
    retained = OUT / "builds" / "VIII" / edition
    retained.mkdir(parents=True, exist_ok=True)
    result_json = retained / "process_result.json"
    previous = json.loads(result_json.read_text()) if resume and result_json.exists() else {}
    prior_parts = {p["id"]: p for p in (previous.get("components", [])
                                      + previous.get("editorial_appendices", []))}
    work, source, components, identities = stage(edition, inputs, resume)
    summary = {
        "volume": "VIII", "edition": edition,
        "source precedence": "out/repo over repo",
        "started UTC": datetime.now(timezone.utc).isoformat(),
        "continuous_folios": bool(volume.get("continuous_folios", False)),
        "catalog": identities["volume.json"],
        "assembler": identities["assemble_reader.py"],
        "mapper": identities.get("pdf_text_mapping.py") if edition != "original" else None,
        "components": [], "editorial_appendices": [], "status": "in progress",
    }
    try:
        next_page = 1
        pdfs = []
        for part in configured_components(volume):
            print(f"VIII {edition}: {part['id']}", flush=True)
            tree_hash, count = component_tree_hash(identities, part["id"], part["directory"])
            first_page = next_page if volume.get("continuous_folios") else None
            old = prior_parts.get(part["id"])
            pdf = components / part["id"] / "source.pdf"
            old_log = OUT / old["log"] if old else None
            reusable = (
                old is not None and old.get("input tree sha256") == tree_hash
                and old.get("continuous first folio") == first_page
                and old.get("command", [None])[0] == engine
                and old.get("return code") == 0 and old.get("pages", 0) > 0
                and not any(old.get(k, 0) for k in (
                    "errors", "missing characters", "overfull over 2pt",
                    "undefined references", "font warnings"))
                and pdf.exists() and sha(pdf) == old.get("pdf sha256")
                and old_log.exists() and sha(old_log) == old.get("log sha256")
            )
            if reusable:
                part_result = dict(old, reused_current_component=True,
                                   reuse_source_check="Exact current input-tree, folio, engine, PDF and complete log identities match.")
                print(f"VIII {edition}: reusing clean current {part['id']}", flush=True)
            else:
                directory = components / part["id"]
                if directory.exists():
                    shutil.rmtree(directory)
                part_result, pdf = run_component(
                    engine, env, source, components, part, first_page, retained)
            part_result.update({"input tree sha256": tree_hash, "input files": count,
                                "editorial": part["editorial"],
                                "driver": identities[part_result["entry"]]})
            result_group = "editorial_appendices" if part["editorial"] else "components"
            summary[result_group].append(part_result)
            atomic_text(result_json, json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
            if part_result["return code"] or not part_result["pages"]:
                raise RuntimeError("Component failed: " + part["id"])
            pdfs.append(str(pdf))
            next_page += part_result["pages"]
        # Source identities must still match when the read-only run finishes.
        changed = [rel for rel, v in identities.items() if sha(inputs[Path(rel)]) != v["sha256"]]
        if changed:
            raise RuntimeError("Source changed during VIII build: " + ", ".join(changed))
        reader_inputs = work / "reader_inputs.json"
        reader_inputs.write_text(json.dumps(pdfs), encoding="utf-8")
        unmapped = work / "reader-unmapped.pdf"
        mapped = work / "reader.pdf"
        for path in (unmapped, mapped):
            if path.exists():
                path.unlink()
        assembly_log = retained / "assembly.log"
        run_logged([sys.executable, str(source / "assemble_reader.py"),
                    "--inputs", str(reader_inputs), "--output", str(unmapped)],
                   source, env, assembly_log)
        summary["assembly"] = json.loads(assembly_log.read_text().splitlines()[-1])
        summary["historical pages"] = sum(c["pages"] for c in summary["components"])
        summary["editorial appendix pages"] = sum(c["pages"] for c in summary["editorial_appendices"])
        summary["editorial appendix ranges"] = summary["assembly"].get("editorial_appendices", [])
        selected = unmapped
        if edition != "original":
            mapping_log = retained / "text_mapping.log"
            run_logged([sys.executable, str(source / "pdf_text_mapping.py"),
                        str(unmapped), str(mapped)], source, env, mapping_log)
            summary["text mapping log sha256"] = sha(mapping_log)
            selected = mapped
        with fitz.open(selected) as doc:
            names = doc.resolve_names()
            anchors = {name for name in names if name.startswith("native-")}
            if "native_anchors" in volume:
                expected = {f"native-{leaf}" for leaf in volume["native_anchors"]}
                if anchors != expected:
                    raise RuntimeError("Native destinations differ from supplied volume.json")
            if any("page" not in d or not 0 <= d["page"] < len(doc) for d in names.values()):
                raise RuntimeError("Assembled destination outside the reader")
            pages = len(doc)
            summary.update({"pages": pages, "native anchors": len(anchors),
                            "destinations": len(names), "bookmarks": len(doc.get_toc()),
                            "page labels": doc.get_page_labels()})
        # Publish one current reader; no component PDF is duplicated under out.
        final = retained / ("VIII_" + edition + ".pdf")
        pending = final.with_suffix(".pending.pdf")
        shutil.copyfile(selected, pending)
        pending.replace(final)
        all_results = summary["components"] + summary["editorial_appendices"]
        counts = {key: sum(c[key] for c in all_results)
                  for key in ("errors", "missing characters", "overfull over 2pt",
                              "undefined references", "font warnings")}
        summary.update(counts)
        summary.update({"output": str(final.relative_to(OUT)), "pdf sha256": sha(final),
                        "status": "clean" if not any(counts.values()) else "diagnostics require attention"})
        row = {"volume": "VIII", "edition": edition,
               "main file": BASES[edition] + "/volume.json",
               "engine": "xelatex", "pages": str(pages),
               **{k: str(counts[k]) for k in ("errors", "overfull over 2pt", "missing characters")}}
        records.append_tsv("BUILDS.tsv", row)
        records.event("C4-BUILD-VIII-" + edition, "restore",
                      f"Built eleven historical components and {len(summary['editorial_appendices'])} "
                      f"separately configured editorial appendices with XeLaTeX, no shell escape; "
                      f"{pages} assembled pages, {counts}. Existing assembly, folio policy "
                      f"and translated text mapping retained. PDF SHA-256 {summary['pdf sha256']}. "
                      f"Per-part complete logs and identities: builds/VIII/{edition}. "
                      "Actual rendered review is a separate action.",
                      "computation or formal certificate")
        return not any(counts.values())
    except Exception as exc:
        summary.update({"status": "failed", "error": str(exc)})
        print(f"VIII {edition}: {exc}", file=sys.stderr, flush=True)
        return False
    finally:
        summary["finished UTC"] = datetime.now(timezone.utc).isoformat()
        atomic_text(result_json, json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
        lines = [f"Volume VIII / {edition}: {summary['status']}"]
        for c in summary["components"] + summary["editorial_appendices"]:
            lines.append(f"{c['id']}: {c['pages']} pages; errors {c['errors']}; "
                         f"missing {c['missing characters']}; overfull >2pt {c['overfull over 2pt']}; "
                         f"log {c['log']}; SHA-256 {c['log sha256']}")
        if "error" in summary:
            lines.append(summary["error"])
        atomic_text(retained / "build.log", "\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", action="append", choices=list(BASES))
    parser.add_argument("--jobs", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--execute", action="store_true",
                        help="compile only after every known VIII place has a DONE row")
    parser.add_argument("--resume", action="store_true",
                        help="reuse clean current components only when source, folio, engine, PDF and log identities still match")
    args = parser.parse_args()
    editions = list(dict.fromkeys(args.edition or BASES))
    plan = []
    for edition in editions:
        inputs, volume = describe(edition)
        plan.append({"edition": edition, "catalog": str(inputs[Path("volume.json")].relative_to(ROOT)),
                     "components": [p["id"] for p in volume["parts"]],
                     "editorial_appendices": [p["id"] for p in volume.get("editorial_appendices", [])],
                     "continuous_folios": bool(volume.get("continuous_folios", False)),
                     "text_mapping": edition != "original",
                     "configured_native_anchors": len(volume.get("native_anchors", [])),
                     "active_files": len(inputs),
                     "overlay_files": sum(p.is_relative_to(OUT) for p in inputs.values())})
    print(json.dumps({"execute": args.execute, "plan": plan}, ensure_ascii=False, indent=2), flush=True)
    if not args.execute:
        return 0
    require_done()
    if importlib.util.find_spec("fitz") is None or importlib.util.find_spec("fontTools") is None:
        raise RuntimeError("The inherited assembly dependencies are unavailable")
    engine = shutil.which("xelatex")
    if not engine:
        raise RuntimeError("XeLaTeX executable unavailable")
    # Keep the symlink basename xelatex, which determines the format.
    engine = str(Path(engine).absolute())
    resource_measurement("C4 Volume VIII historical components and editorial appendices: " + ", ".join(editions))
    ensure_xelatex()
    env = environment()
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(args.jobs, len(editions))) as pool:
        futures = [pool.submit(build_one, edition, engine, env, args.resume) for edition in editions]
        results = [f.result() for f in futures]
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
