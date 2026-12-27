"""Prepare six catalog comparisons and a blank listening sheet offline."""

import argparse
import csv
import json
from pathlib import Path
from random import SystemRandom

CATALOG = Path(__file__).resolve().parent.parent / "dist" / "catalog.json"
SCENES = (
    "acoustic-folk",
    "emotional-piano",
    "jazz-podcast",
    "lofi-instrumental",
    "chiptune-puzzle",
    "rnb-neo-soul",
)


def prepare(catalog, rounds):
    """Use the published editor settings on both sides. Vary only the idea."""
    templates = {row["id"]: row for row in catalog["templates"]}
    entries = []
    for scene in SCENES:
        row = templates[scene]
        original = row["editor"]
        variation = row["variation"]
        if not isinstance(variation, str) or not variation.strip() or variation == original["prompt"]:
            raise ValueError(f"{scene} needs two distinct ideas")
        for number in range(1, rounds + 1):
            for side, idea in (("A", original["prompt"]), ("B", variation)):
                entries.append(
                    {
                        "template_id": scene,
                        "round": number,
                        "side": side,
                        "editor": {**original, "prompt": idea},
                    }
                )

    # Assign codes only after shuffling so odd/even codes cannot identify A or B.
    SystemRandom().shuffle(entries)
    return {
        "status": "planned",
        "catalog_version": catalog["catalog_version"],
        "tracks": {f"T{i:03d}": entry for i, entry in enumerate(entries, start=1)},
    }


def write_session(directory, key):
    directory.mkdir()
    with (directory / "key.json").open("x", encoding="utf-8") as target:
        json.dump(key, target, ensure_ascii=False, indent=2)
        target.write("\n")
    with (directory / "observations.csv").open("x", encoding="utf-8", newline="") as target:
        sheet = csv.writer(target)
        sheet.writerow(["code", "template_id", "status", "time", "cue", "notes"])
        for code, entry in key["tracks"].items():
            sheet.writerow([code, entry["template_id"], "", "", "", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new directory under an existing parent")
    parser.add_argument("--rounds", type=int, choices=(1, 2), default=1, help="pairs per scene (default 1)")
    parser.add_argument(
        "--catalog", type=Path, default=CATALOG, help="local catalog.json from this release"
    )
    args = parser.parse_args()
    try:
        catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
        key = prepare(catalog, args.rounds)
        write_session(args.directory, key)
    except FileExistsError:
        parser.error("choose a new directory to keep previous sessions intact")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(f"cannot prepare session: {error}")
    print(f"Prepared {len(key['tracks'])} planned inputs. Keep key.json private. No audio was generated.")


if __name__ == "__main__":
    main()
