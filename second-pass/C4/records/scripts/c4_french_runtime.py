"""Restore the pinned TeX Live 2025 French runtime needed by Hexagon II.4.

Upstream packages and local formats are inputs/runtime state outside out/.
Only this reproducible installer is part of the continuation deliverable.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import urllib.request

from c3_tex_env import environment

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "texmf-c3"
SCRATCH = ROOT / "_c4_french_runtime"
BASE = "https://ftp.math.utah.edu/pub/tex/historic/systems/texlive/2025/tlnet-final/archive/"
PACKAGES = {
    "babel-french": (16916, "edf87e3c89b40d88344c4a0b12470308dec0996e92c30e7c88c47d82fa6d1e32"),
    "hyphen-french": (11420, "77a89831bbda967aea80bd71c1e3809afaa9a37c4dba7ecc838ce89377ba1d78"),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def install() -> None:
    SCRATCH.mkdir(exist_ok=True)
    for name, (size, digest) in PACKAGES.items():
        path = SCRATCH / (name + ".tar.xz")
        if not path.exists() or path.stat().st_size != size or sha(path) != digest:
            with urllib.request.urlopen(BASE + path.name, timeout=45) as source, path.open("wb") as target:
                shutil.copyfileobj(source, target, 1024 * 1024)
        if path.stat().st_size != size or sha(path) != digest:
            raise RuntimeError("Upstream package identity differs: " + name)
        count = 0
        with tarfile.open(path) as archive:
            for member in archive.getmembers():
                relative = Path(member.name)
                if not relative.parts or relative.parts[0] != "tex":
                    continue
                if not member.isfile() or relative.is_absolute() or ".." in relative.parts:
                    raise RuntimeError("Unexpected runtime package member: " + member.name)
                destination = LOCAL / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source, destination.open("wb") as target:
                    shutil.copyfileobj(source, target)
                count += 1
        print(name, size, digest, "installed runtime files", count, flush=True)

    config = LOCAL / "tex/generic/config/language.dat"
    before = config.read_text()
    lines = [line for line in before.splitlines() if line.strip() and not line.startswith("%")]
    french = [line for line in lines if line.split()[0] == "french"]
    if french and french != ["french loadhyph-fr.tex"]:
        raise RuntimeError("Unexpected existing French hyphenation configuration")
    if not french:
        temporary = config.with_suffix(".french-tmp")
        temporary.write_text(before.rstrip() + "\nfrench loadhyph-fr.tex\n")
        temporary.replace(config)

    env = environment()
    build = SCRATCH / "format"
    build.mkdir(exist_ok=True)
    command = ["pdftex", "-ini", "-etex", "-no-shell-escape", "-interaction=nonstopmode",
               "-halt-on-error", "-jobname=pdflatex", "pdflatex.ini"]
    run = subprocess.run(command, cwd=build, env=env, capture_output=True, text=True)
    (build / "format-build.txt").write_text(run.stdout + run.stderr)
    if run.returncode or not (build / "pdflatex.fmt").exists():
        raise RuntimeError("French-enabled pdfLaTeX format failed: " + run.stdout[-2500:] + run.stderr[-1000:])
    target = LOCAL / "web2c/pdflatex.fmt"
    temporary = target.with_suffix(".french-tmp")
    shutil.copyfile(build / "pdflatex.fmt", temporary)
    os.replace(temporary, target)
    for name in ("french.ldf", "french3.ldf", "loadhyph-fr.tex", "hyph-fr.tex", "hyph-fr.ec.tex"):
        found = subprocess.check_output(["kpsewhich", name], env=env, text=True).strip()
        if not found or not Path(found).is_file():
            raise RuntimeError("Installed runtime file cannot be found: " + name)
        print(name, found, sha(Path(found)), flush=True)
    print("French-enabled local pdfLaTeX format ready", sha(target), flush=True)


if __name__ == "__main__":
    install()
