"""Validate the public catalog and render the editable examples offline."""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import urlencode


ROOT = Path(__file__).resolve().parent
EDITOR = "https://songbounce.com/ai-music-generator"
IDEA_LIMIT = 200
START = "<!-- example:start -->"
END = "<!-- example:end -->"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def draft_fields(row):
    idea = row["example_prompt"]
    fields = {"mode": "idea"}
    if row["id"] == "pop":
        # Preserve the full copyable text in the catalog and fit the idea field.
        style, separator, idea = idea.partition(" at ")
        if not separator or not style:
            raise ValueError("pop: expected a style followed by ' at ' and a tempo")
        fields["style"] = style
    if row["id"] == "lofi-instrumental":
        fields["instrumental"] = "true"
    # The browser counts UTF-16 code units, including both halves of an emoji.
    if not idea.strip() or len(idea.encode("utf-16-le")) // 2 > IDEA_LIMIT:
        raise ValueError(f"{row['id']}: the idea must fit in {IDEA_LIMIT} characters")
    return {**fields, "prompt": idea}


def draft_url(row):
    campaign = urlencode({
        "utm_source": "github",
        "utm_medium": "referral",
        "utm_campaign": "open_tools",
        "utm_content": "prompt_" + row["id"],
    })
    return f"{EDITOR}?{campaign}#draft?{urlencode(draft_fields(row))}"


def tempo(row):
    values = re.findall(r"\b([1-9][0-9]*) BPM\b", row["example_prompt"])
    bounds = row["bpm_range"]
    if not re.fullmatch(r"[1-9][0-9]*-[1-9][0-9]*", bounds):
        raise ValueError(f"{row['id']}: expected a BPM range such as 76-92")
    low, high = map(int, bounds.split("-"))
    if len(values) != 1 or not low <= int(values[0]) <= high:
        raise ValueError(f"{row['id']}: expected one tempo within {bounds} BPM")
    return values[0]


def validate(data, edits):
    if data["schema_version"] != "1.0.0" or data["maintained_by"] != "Songbounce":
        raise ValueError("Unexpected schema version or maintainer")
    ids = set()
    for row in data["genres"]:
        key = row["id"]
        if key in ids or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", key):
            raise ValueError(f"Invalid or duplicate id: {key}")
        ids.add(key)
        for field in ("use", "edit"):
            value = edits.get(key, {}).get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key}: expected an editorial note for {field}")
        for field in ("name", "vocals", "example_prompt"):
            if not isinstance(row[field], str) or not row[field].strip():
                raise ValueError(f"{key}: expected text in {field}")
        for field in ("moods", "instruments", "recommended_structure"):
            items = row[field]
            if not isinstance(items, list) or not items or not all(
                isinstance(item, str) and item.strip() for item in items
            ):
                raise ValueError(f"{key}: expected nonempty entries in {field}")
        instrumental = key == "lofi-instrumental"
        if instrumental != row["vocals"].lower().startswith("none") or (
            instrumental != ("no vocals" in row["example_prompt"].lower())
        ):
            raise ValueError(f"{key}: vocal direction conflicts with the draft")
        tempo(row)
        draft_fields(row)
    if len(ids) != 8 or ids != set(edits) or not {"pop", "rnb-neo-soul", "lofi-instrumental"} <= ids:
        raise ValueError("Expected eight genres with matching editorial notes")


def arrangement(row):
    return " → ".join(row["recommended_structure"])


def readme(text, rows):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("README example markers are missing or out of order")
    row = next(r for r in rows if r["id"] == "rnb-neo-soul")
    return f"""{text.split(START)[0]}{START}
## {row['name']} at {tempo(row)} BPM

> {row['example_prompt']}

**Structure**: `{arrangement(row)}`

[Open this draft in Songbounce]({draft_url(row)}) · Suggested range {row['bpm_range'].replace('-', '–')} BPM
{END}{text.split(END)[1]}"""


def examples(rows, edits):
    lines = [
        "# Eight editable music prompts",
        "",
        "Choose a draft or scroll down to copy the text. Opening a draft does "
        "not generate audio. Sign in and check the credit cost before generating.",
        "",
        "| Editable draft | Use case | Example BPM | Suggested range |",
        "| --- | --- | ---: | ---: |",
    ]
    for row in rows:
        use = edits[row["id"]]["use"]
        bounds = row["bpm_range"].replace("-", "–")
        lines.append(f"| [Open {row['name']} example]({draft_url(row)}) | {use} | {tempo(row)} | {bounds} |")
    lines += [
        "",
        "Seven examples use vocals. Lo-Fi enables **Instrumental**. "
        "The ranges and outlines are starting points. Try changing one detail at a time.",
        "",
        "Each **Before** is the opening sentence of the **After** prompt. "
        "Compare the two to see where each sound enters. "
        "Use the mood and instrument lists to try alternatives.",
    ]
    for row in rows:
        prompt = row["example_prompt"]
        lines += [
            "",
            f"## {row['name']}",
            "",
            f"**Before** · {prompt.partition('.')[0]}.",
            "",
            "**After**",
            "",
            f"> {prompt}",
            "",
            edits[row["id"]]["edit"],
            "",
            f"- **Moods** · {', '.join(row['moods'])}",
            f"- **Instruments** · {', '.join(row['instruments'])}",
            f"- **Vocals** · {row['vocals']}",
            f"- **Structure** · {arrangement(row)}",
        ]
        fields = draft_fields(row)
        if "style" in fields:
            lines += ["", f"The draft puts **{fields['style']}** in Styles to keep the idea within 200 characters."]
    lines += [
        "",
        "[Source JSON](../templates/genres.json) · [Writing guide](../guides/prompt-writing-guide.md)",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh both Markdown examples")
    args = parser.parse_args()
    try:
        data = load("templates/genres.json")
        edits = load("examples/edits.json")
        validate(data, edits)
        rows = data["genres"]
        outputs = {
            "README.md": readme((ROOT / "README.md").read_text(encoding="utf-8"), rows),
            "examples/try.md": examples(rows, edits),
        }
        for path, text in outputs.items():
            target = ROOT / path
            if args.write:
                target.write_text(text, encoding="utf-8")
            elif not target.exists() or target.read_text(encoding="utf-8") != text:
                raise ValueError(f"{path} is stale. Run python3 catalog.py --write")
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"Catalog error: {error}\n")
    print(f"Verified {len(rows)} templates, README and draft examples.")


if __name__ == "__main__":
    main()
