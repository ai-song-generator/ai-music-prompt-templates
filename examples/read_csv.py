"""Read a single template from the published CSV with Python 3.9+."""

import argparse
import csv
import json
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "dist" / "prompts.csv"
JSON_FIELDS = {"moods", "instruments", "recommended_structure", "aliases", "editor", "featured"}


def read_template(template_id):
    with CATALOG.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["id"] == template_id:
                return {
                    key: json.loads(value) if key in JSON_FIELDS else value
                    for key, value in row.items()
                    if value != ""
                }
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template_id")
    args = parser.parse_args()
    template = read_template(args.template_id)
    if template is None:
        parser.error(f"unknown template ID: {args.template_id}")
    print("Sections:", " -> ".join(template["recommended_structure"]))
    print("Instrumental:", json.dumps(template["editor"]["instrumental"]))


if __name__ == "__main__":
    main()
