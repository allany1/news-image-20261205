#!/usr/bin/env python3
"""Copy this repo's entry image to the judging output path.

The repository holds exactly one PNG file (entry.png). This program
locates it, copies its bytes unchanged to /output/entry.png, and then
repeats the copy to prove the result is stable: both runs must hash
to the same SHA-256. The output is byte-identical by construction --
the file is copied, never re-rendered. Standard library only,
no network, no clock.
"""

import hashlib
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def repo_png():
    """Return the repo's single PNG, preferring entry.png by name."""
    pngs = sorted(p for p in ROOT.glob("*.png") if p.is_file())
    if not pngs:
        raise SystemExit("no PNG file found in repository root")
    for want in ("entry.png",):
        if (ROOT / want) in pngs:
            return ROOT / want
    if len(pngs) != 1:
        raise SystemExit(
            "expected exactly one PNG in repository root, found %d"
            % len(pngs))
    return pngs[0]


def sha256(path):
    """Hex SHA-256 of a file, streamed so large files stay cheap."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    src = repo_png()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / "entry.png"
    first = None
    for run in (1, 2):
        shutil.copyfile(src, dest)
        digest = sha256(dest)
        print("run %d: %s -> %s sha256=%s" % (run, src.name, dest, digest))
        if first is None:
            first = digest
        elif digest != first:
            raise SystemExit("non-deterministic output: digests differ")
    print("ok: two runs produced identical bytes")


if __name__ == "__main__":
    main()
