#!/usr/bin/env python3
"""Restore the input-identical Volume I scan-185 close-up after a C3 overlay."""

from hashlib import sha256
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "out/knowledge/CHEATSHEET/cases/G006/I_s0185_ordinal_first.png"
TARGET = ROOT / "out/knowledge/CHEATSHEET/cases/C3-I-NOTATION/I185-enumerator.png"
EXPECTED_SIZE = 2148
EXPECTED_SHA256 = "d086ea27bef0481262a7e0a521c103760d78c00699c0ce441e72b4e031b59ba8"


def verified_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    digest = sha256(data).hexdigest()
    if len(data) != EXPECTED_SIZE or digest != EXPECTED_SHA256:
        raise SystemExit(f"Alias integrity mismatch: {path} ({len(data)} bytes; {digest})")
    return data


def main() -> None:
    data = verified_bytes(SOURCE)
    if TARGET.exists():
        verified_bytes(TARGET)
        print(f"Verified existing alias: {TARGET.relative_to(ROOT)}")
        return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with TARGET.open("xb") as stream:
        stream.write(data)
    verified_bytes(TARGET)
    print(f"Restored alias: {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
