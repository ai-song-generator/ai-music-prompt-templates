"""Search and verify editable music prompts offline. Run without arguments to check all files."""

import argparse
import csv
import json
import re
import sys
import unicodedata
from difflib import get_close_matches
from io import StringIO
from pathlib import Path
from urllib.parse import urlencode

VERSION = "1.3.1"
ROOT = Path(__file__).resolve().parent
EDITOR = "https://songbounce.com/ai-music-generator"
LIMITS = {"style": 100, "title": 30, "prompt": 200}
VOICES = ("vocal", "instrumental")
ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
BPM = re.compile(r"\b([1-9][0-9]*) BPM\b")
START = "<!-- example:start -->"
END = "<!-- example:end -->"
CORE_FIELDS = (
    "id",
    "name",
    "bpm_range",
    "moods",
    "vocals",
    "instruments",
    "recommended_structure",
    "example_prompt",
)
NOTE_FIELDS = ("use", "voice", "before", "edit", "aliases", "variation", "why", "fix", "featured")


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


def draft_fields(row, note=None, *, variation="a"):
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
    if variation not in ("a", "b"):
        raise ValueError(f"{key}: choose variation a or b")
    if variation == "b" and "variation" not in note:
        raise ValueError(f"{key}: no B idea is available")
    idea = note["variation"] if variation == "b" else draft.get("prompt", row["example_prompt"])
    check_fields({"prompt": idea}, key)
    return {**fields, "prompt": idea}


def draft_url(row, note=None, *, variation="a"):
    fields = draft_fields(row, note, variation=variation)
    campaign = urlencode(
        {
            "utm_source": "github",
            "utm_medium": "referral",
            "utm_campaign": "open_tools",
            "utm_content": "prompt_" + row["id"] + ("_b" if variation == "b" else ""),
        }
    )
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


def check_list(items, key, field):
    if not isinstance(items, list) or not items:
        raise ValueError(f"{key}: expected a nonempty list in {field}")
    for item in items:
        require_text(item, f"{key}: {field}")
    if field == "recommended_structure":
        if any("[" in label or "]" in label for label in items):
            raise ValueError(f"{key}: use plain section names without brackets")
    elif len({item.casefold() for item in items}) != len(items):
        raise ValueError(f"{key}: duplicate entry in {field}")


def validate(data, edits):
    if not isinstance(data, dict) or set(data) != {"schema_version", "maintained_by", "genres"}:
        raise ValueError("Unexpected or missing catalog fields")
    if data["schema_version"] != "1.0.0" or data["maintained_by"] != "Songbounce":
        raise ValueError("Unexpected schema version or maintainer")
    if not isinstance(data["genres"], list) or not data["genres"] or not isinstance(edits, dict):
        raise ValueError("Expected a list of templates and a map of editorial notes")
    ids = set()
    for row in data["genres"]:
        if not isinstance(row, dict) or set(row) != set(CORE_FIELDS):
            raise ValueError("Unexpected or missing template fields")
        key = row["id"]
        if not isinstance(key, str) or key in ids or not ID.fullmatch(key):
            raise ValueError(f"Invalid or duplicate id: {key}")
        ids.add(key)
        note = edits.get(key)
        if not isinstance(note, dict) or note.keys() - {*NOTE_FIELDS, "draft"}:
            raise ValueError(f"{key}: missing or invalid editorial note")
        if not isinstance(note.get("featured", False), bool):
            raise ValueError(f"{key}: featured must be a boolean")
        for field in ("use", "before", "edit"):
            require_text(note.get(field), f"{key}: editorial note {field}")
        for field in ("why", "fix"):
            if field in note:
                require_text(note[field], f"{key}: {field}")
        if "aliases" in note:
            check_list(note["aliases"], key, "aliases")
        for field in ("name", "vocals", "example_prompt"):
            require_text(row[field], f"{key}: {field}")
        if any(c in row["name"] for c in "[]|<>\\") or "|" in note["use"]:
            raise ValueError(f"{key}: invalid Markdown table or link label")
        for field in ("moods", "instruments", "recommended_structure"):
            check_list(row[field], key, field)
        fields = draft_fields(row, note)
        if tempo(row, fields["prompt"]) != tempo(row):
            raise ValueError(f"{key}: draft tempo differs from the catalog")
        if "variation" in note:
            alternate = note["variation"]
            check_fields({"prompt": alternate}, key)
            if tempo(row, alternate) != tempo(row):
                raise ValueError(f"{key}: keep the variation at the example tempo")
            if words(alternate) in (words(row["example_prompt"]), words(fields["prompt"])):
                raise ValueError(f"{key}: variation must change the idea")
        if row["example_prompt"].casefold().startswith(note["before"].casefold()):
            raise ValueError(f"{key}: write an independent brief for Before")
    if ids != set(edits):
        raise ValueError("Expected one editorial note per template")
    if sum(note.get("featured", False) for note in edits.values()) != 1:
        raise ValueError("Choose exactly one featured example for the README")


def validate_plans(data, edits, plans):
    rows = {row["id"]: row for row in data["genres"]}
    if (
        not isinstance(plans, dict)
        or set(plans) != {"schema_version", "experiments"}
        or plans["schema_version"] != "1.0.0"
        or not isinstance(plans["experiments"], list)
        or not plans["experiments"]
    ):
        raise ValueError("Invalid listening plan format")
    seen = set()
    for plan in plans["experiments"]:
        if not isinstance(plan, dict) or set(plan) != {
            "id",
            "template_id",
            "status",
            "variable",
            "question",
            "listen_for",
            "a",
            "b",
        }:
            raise ValueError("Expected a planned comparison without results")
        key = plan["id"]
        if (
            not isinstance(key, str)
            or not ID.fullmatch(key)
            or key in seen
            or not isinstance(plan["template_id"], str)
            or plan["template_id"] not in rows
        ):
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
            if (
                not isinstance(case, dict)
                or "prompt" not in case
                or not isinstance(case.get("instrumental"), bool)
            ):
                raise ValueError(f"{key}: instrumental must be a boolean")
            check_fields({k: v for k, v in case.items() if k != "instrumental"}, key)
            tempo(row, case["prompt"])
            if any(case.get(f) != draft.get(f) for f in ("style", "title")):
                raise ValueError(f"{key}: keep style and title fixed")
        variable = plan["variable"]
        left, right = a["prompt"], b["prompt"]
        if variable == "instrumental":
            valid = (
                left == right and a["instrumental"] != b["instrumental"] and tempo(row, left) == tempo(row)
            )
        else:
            valid = (
                a["instrumental"] == b["instrumental"] == ("instrumental" in draft)
                and left != right
                and draft["prompt"] in (left, right)
            )
            if variable == "tempo":
                valid = (
                    valid
                    and tempo(row, left) != tempo(row, right)
                    and BPM.sub("", left) == BPM.sub("", right)
                )
            elif variable == "arrangement":
                # Keep everything but one cue word fixed, including the tempo.
                x, y = left.split(), right.split()
                valid = (
                    valid
                    and tempo(row, left) == tempo(row, right)
                    and left == draft["prompt"]
                    and right == edits[row["id"]].get("variation")
                    and len(x) == len(y)
                    and sum(i != j for i, j in zip(x, y)) == 1
                )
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
## {row["name"]} at {tempo(row)} BPM

> {row["example_prompt"]}

**Structure**: `{arrangement(row)}`

[Open this draft in Songbounce]({draft_url(row, edits[row["id"]])}) · Suggested range {row["bpm_range"].replace("-", "–")} BPM
{END}{text.split(END)[1]}"""


def copy_block(label, value):
    """Every block holds one field and exposes GitHub's copy button."""
    fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", value)), default=0))
    return ["", f"**{label}**", "", f"{fence}text", value, fence]


def examples(rows, edits):
    lines = [
        "# Editable music prompts",
        "",
        "Choose a title to compare the writing, or open A or B in the Songbounce editor. "
        "Each B idea keeps the tempo and editor settings of A. No audio results are implied.",
        "",
        "Each code block copies one editor field. Leave omitted fields empty. "
        "Opening a draft never generates audio. Check credits before generating and keep private lyrics out of links.",
        "",
        "| Compare | Use case | Voice | BPM (range) | Open draft |",
        "| --- | --- | --- | ---: | --- |",
    ]
    for row in rows:
        key, name = row["id"], row["name"]
        note = edits[key]
        span = row["bpm_range"].replace("-", "–")
        links = f"[A]({draft_url(row, note)})"
        if "variation" in note:
            links += f" · [B]({draft_url(row, note, variation='b')})"
        lines.append(
            f"| [{name}](#template-{key}) | {note['use']} | {note['voice'].title()} "
            f"| {tempo(row)} ({span}) | {links} |"
        )
    for row in rows:
        key = row["id"]
        note = edits[key]
        fields = draft_fields(row, note)
        lines += [
            "",
            f'<a name="template-{key}"></a>',
            "",
            f"## {row['name']}",
            "",
            f"**Brief** · {note['before']}",
            "",
            f"**{tempo(row)} BPM** · Instrumental **{'on' if 'instrumental' in fields else 'off'}** "
            f"· {arrangement(row)}",
        ]
        for field, label in (("style", "Styles"), ("title", "Title")):
            if field in fields:
                lines += copy_block(label, fields[field])
        lines += copy_block("Idea A", fields["prompt"])
        if "why" in note:
            lines += ["", f"**Why these choices** · {note['why']}"]
        lines += ["", f"**Try one edit** · {note['edit']}"]
        if "variation" in note:
            lines += copy_block("Idea B", note["variation"])
        if "fix" in note:
            lines += ["", f"**Troubleshooting** · {note['fix']}"]
        lines += [
            "",
            f"- **Moods** · {', '.join(row['moods'])}",
            f"- **Instruments** · {', '.join(row['instruments'])}",
            f"- **Vocals** · {row['vocals']}",
            "",
            "[Back to the index](#editable-music-prompts)",
        ]
    lines += [
        "",
        "[Data downloads](../guides/data.md) · [Writing guide](../guides/prompt-writing-guide.md) "
        "· [Listening plans](../guides/listening.md)",
    ]
    return "\n".join(lines) + "\n"


# Split script boundaries such as "勉強用BGM" while keeping Latin words intact.
_CJK = "々ぁ-ゖゝ-ゟァ-ヺー-ヿ㐀-鿿"
_WORDS = re.compile(rf"[{_CJK}]+|[^\W_{_CJK}]+")
_CJK_WORD = re.compile(rf"[{_CJK}]+")


def fold(text):
    """Fold width, case and Latin accents. Keep Japanese voicing marks."""
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return unicodedata.normalize("NFC", re.sub(r"[\u0300-\u036f]", "", decomposed))


def words(text):
    """Use whole words so a query for rap does not match 'wrap'."""
    return _WORDS.findall(fold(text))


# Match longer phrases first so "no vocals" selects instrumentals. Keep ambiguous
# words such as 伴奏 standalone because a vocal arrangement can have 钢琴伴奏.
_VOICE_QUERY = re.compile(
    r"(?P<instrumental>\b(?:instrumentals?|instrumentales|(?:(?:with )?no|without) (?:vocals?|singing)|"
    r"sin (?:voz|voces|letra)|vocal free|伴奏)\b|"
    r"纯音乐|純音樂|纯器乐|純器樂|纯乐器|器乐|器樂|(?:无|没有|不要|不带)人声|(?:無|沒有|不要|不帶)人聲|"
    r"インストゥルメンタル|インスト曲|インスト|ボーカルなし|歌なし)"
    r"|(?P<vocal>\b(?:(?:with )?vocals?|con (?:voz|voces))\b|"
    r"有歌声|有唱|有声|有?人声|有?人聲|ボーカルあり|ボーカル|歌あり|歌もの)"
)


def query_parts(text):
    """Extract explicit voice choices and keep the other terms for ranking."""
    voices = set()

    def take_voice(match):
        voices.add(match.lastgroup)
        return " "

    terms = " ".join(words(text))
    return _VOICE_QUERY.sub(take_voice, terms).split(), voices


def matches_compound(term, weights):
    """A CJK query may join alias fragments without spaces, e.g. 婚礼小提琴."""
    if len(term) < 2 or not _CJK_WORD.fullmatch(term):
        return False
    # Require a complete cover by contiguous chunks of at least two characters.
    # This avoids matching a stray character from each of several unrelated tags.
    aliases = [word for word in weights if _CJK_WORD.fullmatch(word)]
    reachable = {0}
    for start in range(len(term) - 1):
        if start in reachable:
            for word in aliases:
                for end in range(start + 2, min(len(term), start + len(word)) + 1):
                    if term[start:end] not in word:
                        break
                    reachable.add(end)
    return len(term) in reachable


def relevance(row, note, query, *, original=None):
    """All query terms must match. Prefer names over scene descriptions."""
    if not query:
        return 1
    names = {"".join(words(value)) for value in (row["id"], row["name"], *note.get("aliases", []))}
    # An alias such as "bajo vocal" should still outrank an incidental hit for "bajo".
    if original in names:
        return 1001
    if "".join(query) in names:
        return 1000
    fields = [
        (1, [row["vocals"], row["example_prompt"], note["before"], *row["recommended_structure"]]),
        (3, [note["use"], *row["moods"], *row["instruments"], note["voice"]]),
        (6, note.get("aliases", [])),
        (8, [row["id"], row["name"]]),
    ]
    weights = {w: weight for weight, values in fields for value in values for w in words(value)}
    score = 0
    for term in set(query):
        if term in weights:
            score += weights[term]
        elif matches_compound(term, weights):
            score += 2
        else:
            return 0
    return score


def similarity(row, note, reference, other):
    if row["id"] == reference["id"] or note["voice"] != other["voice"]:
        return 0
    low, high = bounds(row)
    left, right = bounds(reference)
    score = 2 if max(left, low) <= min(high, right) else 0
    for field in ("instruments", "moods"):
        a = set(words(" ".join(row[field])))
        b = set(words(" ".join(reference[field])))
        score += len(a & b)
    return score


def matches(row, note, args):
    if args.id and row["id"] != args.id:
        return False
    if args.voice and note["voice"] != args.voice:
        return False
    low, high = bounds(row)
    if args.bpm is not None and not low <= args.bpm <= high:
        return False
    for query, values in (
        (args.mood, row["moods"]),
        (args.instrument, row["instruments"]),
        (args.use, [note["use"]]),
    ):
        if query and not any(fold(query) in fold(value) for value in values):
            return False
    return True


def no_hits(rows, edits, args):
    term = args.id or args.similar_to or args.query or args.instrument or args.mood or args.use
    if args.query:
        _, voices = query_parts(args.query)
        if len(voices) > 1 or (voices and args.voice and args.voice not in voices):
            return "Conflicting voice filters. Choose --voice vocal or --voice instrumental."
    if args.id:
        row = next((row for row in rows if row["id"] == args.id), None)
        if row:
            low, high = bounds(row)
            voice = edits[args.id]["voice"]
            if args.bpm is not None and not low <= args.bpm <= high:
                return f"{args.id} accepts {low} to {high} BPM inclusive, but you requested {args.bpm} BPM."
            if args.voice and args.voice != voice:
                return f"{args.id} is {voice}, but you requested {args.voice}."
    if term and not (args.query or args.id or args.similar_to) and not term.isascii():
        return "No matches. Try --query with a translated keyword instead of a field filter."
    if term:
        choices = {row["id"]: row["id"] for row in rows}
        if not (args.id or args.similar_to):
            for row in rows:
                key = row["id"]
                for value in (
                    row["name"],
                    *edits[key].get("aliases", []),
                    *row["moods"],
                    *row["instruments"],
                ):
                    choices.setdefault(fold(value), key)
        options = get_close_matches(fold(term), choices, n=4, cutoff=0.55)
        ids = list(dict.fromkeys(choices[o] for o in options))
        if ids:
            return "No matches. Try an ID on its own: " + ", ".join(ids[:3])
    if args.bpm is not None:
        return "No matches. Try another tempo or omit --bpm."
    return "No matches. Try one keyword such as --query piano or a category such as --voice vocal."


def find(rows, edits, args):
    query, voices = query_parts(args.query or "")
    if args.query is not None and not query and not voices:
        raise ValueError("Enter at least one word or number for --query.")
    original = "".join(words(args.query)) if voices and query else None
    reference = next((r for r in rows if r["id"] == args.similar_to), None)
    if args.similar_to and not reference:
        raise ValueError(no_hits(rows, edits, args))
    scores = []
    for row in rows:
        note = edits[row["id"]]
        if (voices and voices != {note["voice"]}) or not matches(row, note, args):
            continue
        score = (
            similarity(row, note, reference, edits[reference["id"]])
            if reference
            else relevance(row, note, query, original=original)
        )
        if score:
            scores.append((score, row))
    scores.sort(key=lambda pair: pair[0], reverse=True)
    hits = [row for _, row in (scores[:3] if reference else scores)]
    if args.format == "json":
        # Keep the original wire representation for consumers of v1.1.0.
        print(
            json.dumps(
                [
                    {
                        **row,
                        "voice": edits[row["id"]]["voice"],
                        "use": edits[row["id"]]["use"],
                        "draft": draft_fields(row, edits[row["id"]]),
                        "url": draft_url(row, edits[row["id"]]),
                    }
                    for row in hits
                ],
                ensure_ascii=False,
                indent=2,
            )
        )
        return
    if not hits:
        raise ValueError(no_hits(rows, edits, args))
    if args.format == "outline":
        if len(hits) != 1:
            raise ValueError("Choose one vocal template with --id to export an outline.")
        if edits[hits[0]["id"]]["voice"] != "vocal":
            raise ValueError("An instrumental arrangement has no lyric outline. Choose --voice vocal.")
        print("\n\n".join(f"[{label}]" for label in hits[0]["recommended_structure"]))
        return
    if args.variation == "b" and any("variation" not in edits[r["id"]] for r in hits):
        raise ValueError("At least one match has no B idea. Choose a different template.")
    for row in hits:
        note = edits[row["id"]]
        alternate = note.get("variation") if args.variation == "b" else None
        if args.format == "copy":
            print(alternate or row["example_prompt"])
        elif args.format == "url":
            print(draft_url(row, note, variation=args.variation or "a"))
        elif args.format == "editor":
            fields = draft_fields(row, note, variation=args.variation or "a")
            if len(hits) > 1:
                print(f"--- {row['id']} ---")
            print(f"Idea: {fields['prompt']}")
            print(f"Styles: {fields.get('style', '')}")
            print(f"Title: {fields.get('title', '')}")
            print(f"Instrumental: {'on' if 'instrumental' in fields else 'off'}")
        else:
            print(f"{row['id']}  {note['voice']}  {tempo(row)} BPM ({row['bpm_range']})  {note['use']}")


def document(rows, edits):
    templates = []
    for row in rows:
        note = edits[row["id"]]
        payload = draft_fields(row, note)
        editor = {**payload, "instrumental": note["voice"] == "instrumental"}
        templates.append(
            {
                **{key: row[key] for key in CORE_FIELDS},
                **{key: note[key] for key in NOTE_FIELDS if key in note},
                "editor": editor,
                "url": draft_url(row, note),
            }
        )
    return {
        "schema_version": "1.0.0",
        "catalog_version": VERSION,
        "maintained_by": "Songbounce",
        "templates": templates,
    }


def document_schema():
    """Reuse field definitions from the two source schemas in a standalone file."""
    base = load("templates/genres.schema.json")
    definitions = base["definitions"]
    genre = definitions.pop("genre")
    notes = load("examples/edits.schema.json")
    note = next(iter(notes["patternProperties"].values()))
    draft = note["properties"]["draft"]
    controls = {
        "mode": {"const": "idea"},
        "instrumental": {"type": "boolean"},
        **draft["properties"],
    }
    # JS validators compile patterns in Unicode mode, where an escaped hyphen
    # outside a character class is invalid.
    prefix = re.escape(EDITOR).replace(r"\-", "-")
    properties = {
        **genre["properties"],
        **{key: note["properties"][key] for key in NOTE_FIELDS},
        "editor": {
            "type": "object",
            "additionalProperties": False,
            "required": ["mode", "prompt", "instrumental"],
            "properties": controls,
        },
        "url": {"type": "string", "pattern": "^" + prefix + r"\?[^#]+#draft\?mode=idea&.+$"},
    }
    definitions["template"] = {
        "type": "object",
        "additionalProperties": False,
        "required": [*genre["required"], *note["required"], "editor", "url"],
        "properties": properties,
        "if": {"properties": {"voice": {"const": "instrumental"}}},
        "then": {"properties": {"editor": {"properties": {"instrumental": {"const": True}}}}},
        "else": {"properties": {"editor": {"properties": {"instrumental": {"const": False}}}}},
    }
    return {
        "$schema": base["$schema"],
        "title": "Music prompt catalog with editor settings",
        "type": "object",
        "additionalProperties": False,
        "required": ["schema_version", "catalog_version", "maintained_by", "templates"],
        "properties": {
            "schema_version": {"const": "1.0.0"},
            "catalog_version": {"type": "string", "pattern": r"^[0-9]+\.[0-9]+\.[0-9]+$"},
            "maintained_by": {"const": "Songbounce"},
            "templates": {"type": "array", "minItems": 1, "items": {"$ref": "#/definitions/template"}},
        },
        "definitions": definitions,
    }


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def csv_text(records):
    # JSON cells retain commas in instrument labels and repeated structure entries.
    columns = (*CORE_FIELDS, *NOTE_FIELDS, "editor", "url")
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for item in records:
        row = {k: v if isinstance(v, str) else compact(v) for k, v in item.items()}
        # Spreadsheet readers can interpret formulas even inside quoted fields.
        if any(v.startswith(("=", "+", "-", "@")) for v in row.values()):
            raise ValueError(f"{item['id']}: CSV text must start with a safe character")
        writer.writerow(row)
    return stream.getvalue()


def generated(rows, edits):
    result = document(rows, edits)
    records = result["templates"]
    return {
        "README.md": readme((ROOT / "README.md").read_text(encoding="utf-8"), rows, edits),
        "examples/try.md": examples(rows, edits),
        "dist/catalog.json": json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        "dist/catalog.schema.json": json.dumps(document_schema(), ensure_ascii=False, indent=2) + "\n",
        "dist/prompts.jsonl": "".join(compact(item) + "\n" for item in records),
        "dist/prompts.csv": csv_text(records),
    }


def sync(outputs, write=False):
    for path, text in outputs.items():
        target = ROOT / path
        if target.exists() and target.read_text(encoding="utf-8") == text:
            continue
        if not write:
            raise ValueError(f"{path} is stale. Run python3 catalog.py --write")
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes(text.encode("utf-8"))


def nonempty(value):
    if not value.strip():
        raise argparse.ArgumentTypeError("supply a nonempty value")
    return value.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--check", action="store_true", help="verify generated files (default)")
    operation.add_argument("--write", action="store_true", help="refresh Markdown and data downloads")
    parser.add_argument("--version", action="version", version=VERSION)
    search = parser.add_subparsers(dest="command").add_parser("find", help="filter templates")
    selector = search.add_mutually_exclusive_group()
    selector.add_argument("--id", type=nonempty, help="exact template ID")
    search.add_argument(
        "--query",
        type=nonempty,
        help="all words across fields, including English, Chinese, Japanese and Spanish aliases. "
        "Voice terms such as instrumental or no vocals select a category.",
    )
    selector.add_argument("--similar-to", type=nonempty, metavar="ID", help="up to three related templates")
    search.add_argument("--voice", choices=VOICES)
    search.add_argument("--bpm", type=int, help="target tempo within the inclusive range")
    search.add_argument("--mood", type=nonempty, help="partial mood tag")
    search.add_argument("--instrument", type=nonempty, help="part of an instrument name")
    search.add_argument("--use", type=nonempty, help="part of a use case")
    search.add_argument("--variation", choices=["a", "b"], help="choose A or B for copy, editor or url")
    search.add_argument(
        "--format",
        choices=["list", "copy", "json", "url", "editor", "outline"],
        default="list",
        help="outline needs exactly one vocal template",
    )
    args = parser.parse_args()
    try:
        data = load("templates/genres.json")
        edits = load("examples/edits.json")
        validate(data, edits)
        rows = data["genres"]
        if args.command == "find":
            if args.write or args.check or (args.bpm is not None and args.bpm <= 0):
                parser.error("find requires a positive tempo if supplied and cannot use --write or --check")
            if args.similar_to and args.query:
                parser.error("choose either --similar-to or --query")
            if args.variation and args.format not in {"copy", "editor", "url"}:
                parser.error("--variation needs --format copy, editor or url")
            return find(rows, edits, args)
        plans = load("examples/listening.json")
        validate_plans(data, edits, plans)
        sync(generated(rows, edits), args.write)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"Catalog error: {error}\n")
    print(f"Verified {len(rows)} templates, {len(plans['experiments'])} plans, Markdown and data exports.")


if __name__ == "__main__":
    # Keep redirected multilingual prompts readable on Windows.
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    main()
