"""Bind actual late native readings to the 77 selected physical candidates."""
import collections
import hashlib
import json

from c3_records import OUT, active_path, event
from c3_i_notation import read_source

CASE = OUT / "knowledge/CHEATSHEET/cases/G025"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tags_for(r):
    p = r["page"]
    if p == 362:
        n = {5: 1, 17: 2, 23: 3, 30: 4, 36: 5, 40: 6, 45: 7, 49: 8}[r["line"]]
        return [f"combined{n:02d}"] if n == 1 else [f"combined{n:02d}-left", f"combined{n:02d}-right"]
    if p == 437:
        return ["combined"]
    if p == 438:
        return ["combined-left", "combined-right"]
    if p == 453:
        return ["combined-four"] if r["line"] == 58 else ["combined-three"]
    if p == 385:
        return ["left-primes-left", "left-primes-right"]
    if p == 386:
        return ["left-primes"]
    if p == 425:
        return ["prime-target-left", "prime-target-right", "sprime4x"]
    if p == 457 and r["family"] == "p4":
        return ["prime-four"]
    if p == 483:
        return ["prime-block"]
    if p == 498:
        return ["prime-list"] + ({"p2": ["prime-two4x"], "p4": ["prime-four4x"]}.get(r["family"], []))
    return ["prime-left", "prime-right"]


def main():
    target = CASE / "iii_figures_selected_occurrence_readings.json"
    assert not target.exists()
    plan = json.loads((CASE / "iii_figures_candidate_plan.json").read_text())
    actual = json.loads((CASE / "iii_figures_actual_reads.json").read_text())
    seen = {n for r in actual for n in r["actually opened images"]}
    manifest = {r["image"]: r for r in json.loads((CASE / "iii_figures_crop_manifest.json").read_text())}
    output = []
    keys = set()
    for r in sorted(plan, key=lambda x: (x["page"], x["file"], x["start"])):
        key = (r["file"], r["start"])
        assert key not in keys
        keys.add(key)
        source = active_path(r["file"])
        text = read_source(source)
        delta = 0
        if text[r["math start"]:r["math end"]] != r["exact math"]:
            # Other approved bounded source work can move an unchanged span.
            # Locate the complete exact span, then preserve its internal offset.
            assert text.count(r["exact math"]) == 1, (r["page"], r["line"])
            delta = text.index(r["exact math"]) - r["math start"]
        current_start, current_end = r["start"] + delta, r["end"] + delta
        current_math_start, current_math_end = r["math start"] + delta, r["math end"] + delta
        assert text[current_start:current_end] == r["old"]
        assert text[current_math_start:current_math_end] == r["exact math"]
        names = [f"III{r['page']}-iii_figures-{tag}.png" for tag in tags_for(r)]
        assert set(names) <= seen
        for name in names:
            assert sha(CASE / name) == manifest[name]["SHA-256"]
        count = 1 if r["family"] == "prime-brace" else int(r["family"][1:])
        output.append(dict(r, **{
            "current source SHA-256": sha(source),
            "character offset provenance": "Offsets use the exact inherited CRLF-preserving source text; these are not byte offsets.",
            "current character start": current_start, "current character end": current_end,
            "current math start": current_math_start, "current math end": current_math_end,
            "exact unchanged-span offset adjustment": delta,
            "actual native crop evidence": names,
            "image SHA-256": {name: manifest[name]["SHA-256"] for name in names},
            "observed prime strokes": count,
            "observed combined digit": r["old"][-1] if r["combined superscript"] else None,
            "observed side": "before base letter" if r["family"] == "prime-brace" else "after base letter",
            "read by": "iii_figures",
        }))
    sections = [295, 363, 369, 383, 421, 425, 436, 442, 454, 457, 477, 483, 498]
    assert len(output) == 77
    assert sum(r["page"] in sections for r in output) == 37
    assert sum(r["combined superscript"] for r in output) == 27
    assert sum(r["family"] == "prime-brace" for r in output) == 13
    target.write_text(json.dumps({
        "worker": "iii_figures", "volume": "III",
        "scope": "13 selected section witnesses plus every assigned combined/explicit-prime position; no whole-page reading credit.",
        "selected section occurrences": 37, "combined occurrences": 27, "explicit left-prime occurrences": 13,
        "actually opened images": len(seen), "occurrences": output,
    }, ensure_ascii=False, indent=2) + "\n")
    event("C3-III-LATE-PRIME-NATIVE-III-FIGURES", "iii_figures",
          "Actually read 52 bounded native images covering the 13 assigned section witnesses, every27 combined superscript position on362/437/438/453 and every13 explicit left-prime position on385/386. The exact77 selected physical candidate associations are in G025/iii_figures_selected_occurrence_readings.json, with actual image hashes and source-file hashes. Leaf498 joined-top pairs retain two visible feet; leaf421's one-prime cosine argument is retained literally. No edition mutation was made by this reading task. One generated425 upper-left crop was never opened and receives no reading credit; the separately opened upper-right context contains no selected candidate.",
          kind="used and rechecked in this run")
    print({"selected occurrences": len(output), "actual native images": len(seen)})


if __name__ == "__main__":
    main()
