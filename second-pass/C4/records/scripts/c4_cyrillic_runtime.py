"""Restore the TeX Live 2025 Cyrillic runtime for the supplied VIII form.

Only this program and its small result belong to the deliverable. The upstream
package and installed font files are runtime inputs, never upload contents.
"""
from __future__ import annotations

import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import urllib.request

from c3_tex_env import environment
from c4_greek_runtime import merge_map

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "texmf-c3"
SCRATCH = ROOT / "_c4_cyrillic_runtime"
URL = "https://ftp.math.utah.edu/pub/tex/historic/systems/texlive/2025/tlnet-final/archive/cyrillic.tar.xz"
SIZE = 15772
SHA256 = "c41a4015b43948ab104e397c24f55750e5b11619ba249a86b78e3b91d538a2a9"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def install():
    SCRATCH.mkdir(exist_ok=True)
    package = SCRATCH / "cyrillic.tar.xz"
    if not package.is_file() or package.stat().st_size != SIZE or sha(package) != SHA256:
        with urllib.request.urlopen(URL, timeout=45) as source, package.open("wb") as target:
            shutil.copyfileobj(source, target, 1024 * 1024)
    if package.stat().st_size != SIZE or sha(package) != SHA256:
        raise RuntimeError("The pinned TeX Live 2025 Cyrillic package differs")
    installed = 0
    with tarfile.open(package) as archive:
        for member in archive:
            relative = Path(member.name)
            if not member.isfile() or relative.parts[:3] != ("tex", "latex", "cyrillic"):
                continue
            if relative.is_absolute() or ".." in relative.parts:
                raise RuntimeError("Unexpected runtime path: " + member.name)
            target = LOCAL / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as source, target.open("wb") as destination:
                shutil.copyfileobj(source, destination, 1024 * 1024)
            installed += 1
    env = environment()
    map_path = subprocess.check_output(["kpsewhich", "cyrillic.map"], env=env, text=True).strip()
    if not map_path:
        raise RuntimeError("The installed AMS Washington Type 1 map is absent")
    result = {
        "UTC": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "package": {"URL": URL, "bytes": SIZE, "sha256": SHA256, "installed_files": installed},
        "map": merge_map(Path(map_path)),
        "files": [],
    }
    for name in ("ot2enc.def", "ot2enc.dfu", "ot2wncyr.fd", "x2enc.def",
                 "wncyr10.pfb", "wncyi10.pfb", "wncyb10.pfb"):
        found = subprocess.check_output(["kpsewhich", name], env=env, text=True).strip()
        if not found or not Path(found).is_file():
            raise RuntimeError("Missing installed Cyrillic runtime file: " + name)
        result["files"].append({"name": name, "path": found, "sha256": sha(Path(found))})
    result["status"] = "Runtime installed; production character extraction and actual page views remain separate checks."
    target = ROOT / "out/analysis/C4_CYRILLIC_RUNTIME_INSTALL.json"
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    install()
