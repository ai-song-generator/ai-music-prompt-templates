"""Assemble release downloads and a reproducible SHA256SUMS manifest offline."""

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new output directory")
    target = parser.parse_args().directory
    version = subprocess.check_output(
        [sys.executable, "-I", "catalog.py", "--version"], cwd=ROOT, text=True
    ).strip()
    files = {
        "catalog.json": "dist/catalog.json",
        "catalog.schema.json": "dist/catalog.schema.json",
        "prompts.csv": "dist/prompts.csv",
        "prompts.jsonl": "dist/prompts.jsonl",
        f"genres-v{version}.json": "templates/genres.json",
        "genres.schema.json": "templates/genres.schema.json",
        "edits.json": "examples/edits.json",
        "edits.schema.json": "examples/edits.schema.json",
        "listening.json": "examples/listening.json",
        "listening.schema.json": "examples/listening.schema.json",
        "prepare_listening.py": "examples/prepare_listening.py",
        "LICENSE": "LICENSE",
    }
    target.mkdir(parents=True)
    manifest = []
    for name, source in sorted(files.items()):
        raw = (ROOT / source).read_bytes()
        (target / name).write_bytes(raw)
        manifest.append(f"{hashlib.sha256(raw).hexdigest()}  {name}\n")
    (target / "SHA256SUMS").write_bytes("".join(manifest).encode("ascii"))
    print(f"Built {len(files)} files for {version} in {target}")


if __name__ == "__main__":
    main()
