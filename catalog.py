"""Search and verify editable music prompts offline. Run without arguments to check all files."""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import urlencode


ROOT = Path(__file__).resolve().parent
EDITOR = "https://songbounce.com/ai-music-generator"
LIMITS = {"style": 100, "title": 30, "prompt": 200}
VOICES = ("vocal", "instrumental")
ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
BPM = re.compile(r"\b([1-9][0-9]*) BPM\b")
START = "<!-- example:start -->"
END = "<!-- example:end -->"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field: {key}")
        result[key] = value
    return result


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def require_text(value, label):
    if not isinstance(value, str) or not value or not value.isprintable() or value.strip() != value:
        raise ValueError(f"{label}: expected a nonempty, trimmed line of text")


def check_fields(fields, key):
    if not isinstance(fields, dict) or not fields or fields.keys() - LIMITS.keys():
        raise ValueError(f"{key}: unknown or missing editor fields")
    for field, value in fields.items():
        require_text(value, f"{key}: {field}")
        # The editor counts both halves of a surrogate pair.
        if len(value.encode("utf-16-le")) // 2 > LIMITS[field]:
            raise ValueError(f"{key}: {field} exceeds {LIMITS[field]} UTF-16 code units")


def draft_fields(row, note=None):
    key = row["id"]
    if not isinstance(key, str) or not ID.fullmatch(key):
        raise ValueError(f"Invalid template ID: {key}")
    if note is None:
        note = load("examples/edits.json")[key]
    if note.get("voice") not in VOICES:
        raise ValueError(f"{key}: set voice to vocal or instrumental")
    draft = note.get("draft", {})
    if "draft" in note:
        check_fields(draft, key)
    fields = {"mode": "idea"}
    for field in ("style", "title"):
        if field in draft:
            fields[field] = draft[field]
    if note["voice"] == "instrumental":
        fields["instrumental"] = "true"
    idea = draft.get("prompt", row["example_prompt"])
    check_fields({"prompt": idea}, key)
    return {**fields, "prompt": idea}


def draft_url(row, note=None):
    fields = draft_fields(row, note)
    campaign = urlencode({
        "utm_source": "github",
        "utm_medium": "referral",
        "utm_campaign": "open_tools",
        "utm_content": "prompt_" + row["id"],
    })
    return f"{EDITOR}?{campaign}#draft?{urlencode(fields)}"


def bounds(row):
    span = row["bpm_range"]
    if not isinstance(span, str) or not re.fullmatch(r"[1-9][0-9]*-[1-9][0-9]*", span):
        raise ValueError(f"{row['id']}: expected a BPM range such as 76-92")
    return tuple(map(int, span.split("-")))


def tempo(row, prompt=None):
    values = BPM.findall(row["example_prompt"] if prompt is None else prompt)
    low, high = bounds(row)
    if len(values) != 1 or not low <= int(values[0]) <= high:
        raise ValueError(f"{row['id']}: expected one tempo within {low}-{high} BPM")
    return values[0]


def validate(data, edits):
    if data["schema_version"] != "1.0.0" or data["maintained_by"] != "Songbounce":
        raise ValueError("Unexpected schema version or maintainer")
    if not isinstance(data["genres"], list) or not data["genres"] or not isinstance(edits, dict):
        raise ValueError("Expected a list of templates and a map of editorial notes")
    ids = set()
    for row in data["genres"]:
        key = row["id"]
        if not isinstance(key, str) or key in ids or not ID.fullmatch(key):
            raise ValueError(f"Invalid or duplicate id: {key}")
        ids.add(key)
        note = edits.get(key)
        if not isinstance(note, dict) or note.keys() - {"use", "before", "edit", "voice", "featured", "draft"}:
            raise ValueError(f"{key}: missing or invalid editorial note")
        if not isinstance(note.get("featured", False), bool):
            raise ValueError(f"{key}: featured must be a boolean")
        for field in ("use", "before", "edit"):
            require_text(note.get(field), f"{key}: editorial note {field}")
        for field in ("name", "vocals", "example_prompt"):
            require_text(row[field], f"{key}: {field}")
        if any(c in row["name"] for c in "[]|<>\\") or "|" in note["use"]:
            raise ValueError(f"{key}: invalid Markdown table or link label")
        for field in ("moods", "instruments", "recommended_structure"):
            items = row[field]
            if not isinstance(items, list) or not items:
                raise ValueError(f"{key}: expected a list in {field}")
            for item in items:
                require_text(item, f"{key}: {field}")
        fields = draft_fields(row, note)
        if tempo(row, fields["prompt"]) != tempo(row):
            raise ValueError(f"{key}: draft tempo differs from the catalog")
        if row["example_prompt"].casefold().startswith(note["before"].casefold()):
            raise ValueError(f"{key}: write an independent brief for Before")
    if ids != set(edits):
        raise ValueError("Expected one editorial note per template")
    if sum(note.get("featured", False) for note in edits.values()) != 1:
        raise ValueError("Choose exactly one featured example for the README")


def validate_plans(data, edits, plans):
    rows = {row["id"]: row for row in data["genres"]}
    if (set(plans) != {"schema_version", "experiments"} or plans["schema_version"] != "1.0.0"
            or not isinstance(plans["experiments"], list) or not plans["experiments"]):
        raise ValueError("Invalid listening plan format")
    seen = set()
    for plan in plans["experiments"]:
        if set(plan) != {"id", "template_id", "status", "variable", "question", "listen_for", "a", "b"}:
            raise ValueError("Expected a planned comparison without results")
        key = plan["id"]
        if not ID.fullmatch(key) or key in seen or plan["template_id"] not in rows:
            raise ValueError(f"{key}: invalid comparison ID or template")
        seen.add(key)
        if plan["status"] != "planned":
            raise ValueError(f"{key}: only planned comparisons belong in this file")
        for field in ("question", "listen_for"):
            require_text(plan[field], f"{key}: {field}")
        row = rows[plan["template_id"]]
        draft = draft_fields(row, edits[row["id"]])
        a, b = plan["a"], plan["b"]
        for case in (a, b):
            if not isinstance(case, dict) or not isinstance(case.get("instrumental"), bool):
                raise ValueError(f"{key}: instrumental must be a boolean")
            check_fields({k: v for k, v in case.items() if k != "instrumental"}, key)
            tempo(row, case["prompt"])
            if any(case.get(f) != draft.get(f) for f in ("style", "title")):
                raise ValueError(f"{key}: keep style and title fixed")
        variable = plan["variable"]
        left, right = a["prompt"], b["prompt"]
        if variable == "instrumental":
            valid = left == right and a["instrumental"] != b["instrumental"] and tempo(row, left) == tempo(row)
        else:
            valid = (a["instrumental"] == b["instrumental"] == ("instrumental" in draft)
                     and left != right and draft["prompt"] in (left, right))
            if variable == "tempo":
                valid = valid and BPM.sub("", left) == BPM.sub("", right)
            elif variable == "arrangement":
                # Keep everything but one cue word fixed, including the tempo.
                x, y = left.split(), right.split()
                valid = (valid and tempo(row, left) == tempo(row, right)
                         and len(x) == len(y) and sum(i != j for i, j in zip(x, y)) == 1)
            elif variable == "prompt-detail":
                valid = valid and right.startswith(left + " ") and tempo(row, left) == tempo(row, right)
            else:
                valid = False
        if not valid:
            raise ValueError(f"{key}: expected only the declared change ({variable})")


def arrangement(row):
    return " → ".join(row["recommended_structure"])


def readme(text, rows, edits=None):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("README example markers are missing or out of order")
    if edits is None:
        edits = load("examples/edits.json")
    row = next(r for r in rows if edits[r["id"]].get("featured"))
    return f"""{text.split(START)[0]}{START}
## {row['name']} at {tempo(row)} BPM

> {row['example_prompt']}

**Structure**: `{arrangement(row)}`

[Open this draft in Songbounce]({draft_url(row, edits[row["id"]])}) · Suggested range {row['bpm_range'].replace('-', '–')} BPM
{END}{text.split(END)[1]}"""


def examples(rows, edits):
    lines = [
        "# Editable music prompts",
        "",
        "Open a draft or scroll down to copy the prompt. **Before** is the creative brief. "
        "**After** translates it into musical cues. These are text edits, with no audio results.",
        "",
        "Links fill the editor. Sign in and check the credit cost before you generate. "
        "Keep private lyrics out of shared links.",
        "",
        "| Editable draft | Use case | Voice | BPM | Range |",
        "| --- | --- | --- | ---: | ---: |",
    ]
    for row in rows:
        note = edits[row["id"]]
        span = row["bpm_range"].replace("-", "–")
        lines.append(f"| [Open {row['name']} example]({draft_url(row, note)}) | {note['use']} "
                     f"| {note['voice'].title()} | {tempo(row)} | {span} |")
    for row in rows:
        note = edits[row["id"]]
        lines += [
            "",
            f"## {row['name']}",
            "",
            f"**Before** · {note['before']}",
            "",
            "**After**",
            "",
            f"> {row['example_prompt']}",
            "",
            f"**Try one edit** · {note['edit']}",
            "",
            f"- **Moods** · {', '.join(row['moods'])}",
            f"- **Instruments** · {', '.join(row['instruments'])}",
            f"- **Vocals** · {row['vocals']}",
            f"- **Structure** · {arrangement(row)}",
        ]
        fields = draft_fields(row, note)
        for field, label in (("style", "Styles"), ("title", "Title")):
            if field in fields:
                lines.append(f"- **{label} in the editor** · {fields[field]}")
        if fields["prompt"] != row["example_prompt"]:
            lines.append(f"- **Idea in the editor** · {fields['prompt']}")
    lines += [
        "",
        "[Source JSON](../templates/genres.json) · [Writing guide](../guides/prompt-writing-guide.md) "
        "· [Listening plans](../guides/listening.md)",
    ]
    return "\n".join(lines) + "\n"


def matches(row, note, args):
    if args.id and row["id"] != args.id:
        return False
    if args.voice and note["voice"] != args.voice:
        return False
    low, high = bounds(row)
    if args.bpm is not None and not low <= args.bpm <= high:
        return False
    for query, values in ((args.mood, row["moods"]), (args.instrument, row["instruments"]),
                          (args.use, [note["use"]])):
        if query and not any(query.casefold() in value.casefold() for value in values):
            return False
    return True


def find(rows, edits, args):
    hits = [row for row in rows if matches(row, edits[row["id"]], args)]
    if args.format == "json":
        print(json.dumps([
            {**row, "voice": edits[row["id"]]["voice"], "use": edits[row["id"]]["use"],
             "draft": draft_fields(row, edits[row["id"]]), "url": draft_url(row, edits[row["id"]])}
            for row in hits
        ], ensure_ascii=False, indent=2))
        return
    if not hits:
        raise ValueError("No matches. Try a wider search.")
    for row in hits:
        note = edits[row["id"]]
        if args.format == "copy":
            print(row["example_prompt"])
        elif args.format == "url":
            print(draft_url(row, note))
        else:
            print(f"{row['id']}  {note['voice']}  {tempo(row)} BPM ({row['bpm_range']})  {note['use']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh the generated Markdown")
    search = parser.add_subparsers(dest="command").add_parser("find", help="filter templates")
    search.add_argument("--id", help="exact template ID")
    search.add_argument("--voice", choices=VOICES)
    search.add_argument("--bpm", type=int, help="target tempo within the inclusive range")
    search.add_argument("--mood", help="partial mood tag")
    search.add_argument("--instrument", help="part of an instrument name")
    search.add_argument("--use", help="part of a use case")
    search.add_argument("--format", choices=["list", "copy", "json", "url"], default="list")
    args = parser.parse_args()
    try:
        data = load("templates/genres.json")
        edits = load("examples/edits.json")
        validate(data, edits)
        rows = data["genres"]
        if args.command == "find":
            if args.write or (args.bpm is not None and args.bpm <= 0):
                parser.error("find requires a positive tempo if supplied and cannot use --write")
            return find(rows, edits, args)
        plans = load("examples/listening.json")
        validate_plans(data, edits, plans)
        outputs = {
            "README.md": readme((ROOT / "README.md").read_text(encoding="utf-8"), rows, edits),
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
    print(f"Verified {len(rows)} templates, {len(plans['experiments'])} plans, README and draft examples.")


if __name__ == "__main__":
    main()
