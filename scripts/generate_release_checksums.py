#!/usr/bin/env python3
"""Write portable checksums for release assets downloaded into one directory."""

import argparse
import hashlib
from pathlib import Path


def checksums(root: Path) -> str:
    files = sorted((path for path in root.rglob("*") if path.is_file()), key=lambda path: path.name)
    if not files or len({path.name for path in files}) != len(files):
        raise ValueError("Release artifacts must be nonempty and have unique filenames")
    lines = []
    for path in files:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        lines.append(f"{digest.hexdigest()}  {path.name}\n")
    return "".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--output", type=Path, default=Path("SHA256SUMS"))
    args = parser.parse_args()
    args.output.write_text(checksums(args.root), encoding="utf-8")


if __name__ == "__main__":
    main()
