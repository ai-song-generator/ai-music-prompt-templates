# Use the music prompt catalog offline

Choose a template by its stable `id`. The files below contain written instructions, suggested arrangements and editorial notes. Actual model output varies. No audio, credentials or account are needed.

| File | Use it for |
| --- | --- |
| [catalog.json](../dist/catalog.json) | One document with version information and every template |
| [catalog.schema.json](../dist/catalog.schema.json) | Standalone JSON Schema, Draft 7 |
| [prompts.jsonl](../dist/prompts.jsonl) | Stream one complete template per line |
| [prompts.csv](../dist/prompts.csv) | Filter and compare the same records in a spreadsheet |

[Releases](https://github.com/ai-song-generator/ai-music-prompt-templates/releases) let you pin a specific version. Save the tag alongside any CSV or JSONL extract. Keep the [MIT license](../LICENSE) with redistributed copies.

## Read a template

`catalog_version` identifies the release. `schema_version` identifies the format of the combined document. The ordered `templates` array includes all original [genre fields](../templates/genres.schema.json).

| Field | Meaning |
| --- | --- |
| `name`, `aliases`, `use` | Display name, other search terms and the creative task |
| `bpm_range` | Inclusive low and high tempo suggestions. Filtering leaves the written tempo intact. |
| `recommended_structure` | Ordered section names. Keep every repeated occurrence. |
| `voice`, `vocals` | Vocal or instrumental classification and detailed performance direction |
| `before`, `example_prompt` | Starting brief and full prompt for a general text input |
| `editor` | Fields for idea mode. Use `prompt` for Idea, `style` for Styles and `title` for Title. Leave absent optional fields empty. The Instrumental switch is a Boolean. |
| `variation`, `edit` | The B idea and an explanation of the change. Replace only `editor.prompt` to try it. |
| `why`, `fix` | Why the arrangement was chosen and a potential fix for a specific listening problem |
| `url` | Link to the public A draft. Clicking it fills the editor. Generation is a separate action. |

Check for optional fields, including `variation`, before use. The [schema](../dist/catalog.schema.json) lists required properties. The local checker also validates unique IDs, matching tempos and editor limits in UTF-16 code units.

## Read the CSV in Python

Run the [standard library example](../examples/read_csv.py) with Python 3.9 or later.

```sh
python3 examples/read_csv.py acoustic-folk
```

```text
Sections: Intro -> Verse 1 -> Chorus -> Verse 2 -> Chorus -> Bridge -> Final Chorus -> Outro
Instrumental: false
```

Keep the sections as a list so both choruses stay in place. Decode the editor cell with `json.loads` before checking `instrumental`. The string `"false"` is truthy in Python, but the decoded Boolean is false.

## Find instrumentals in a tempo range

Run the [JavaScript example](../examples/read-catalog.mjs) with Node.js 18 or newer. It reads the local file and prints the matching editor settings.

```sh
node examples/read-catalog.mjs 84
```

The podcast jazz example falls within the range. Its original idea stays at 88 BPM.

## Prepare a B idea

Run this Python example from the repository root. The exported `url` field stays on A. To open B directly, use [the catalog](../examples/try.md) or print its link with `python3 catalog.py find --id acoustic-folk --variation b --format url`.

```python
import json
from pathlib import Path

data = json.loads(Path("dist/catalog.json").read_text(encoding="utf-8"))
folk = next(row for row in data["templates"] if row["id"] == "acoustic-folk")
if "variation" in folk:
    second = {**folk["editor"], "prompt": folk["variation"]}
    print(second["prompt"])
```

To print the same editor fields from the CLI, use `python3 catalog.py find --id acoustic-folk --format editor --variation b`. The variation is an editing suggestion. [Listening plans](listening.md) describe separately defined comparisons, with no recorded results.

## Preserve types and compatibility

- Files use UTF-8. In CSV, parse `moods`, `instruments`, `recommended_structure`, `aliases`, `editor` and `featured` as JSON when present. A blank cell means that an optional field is absent. Treat other columns as text so spreadsheets preserve ranges.
- The original [genres.json](../templates/genres.json) format and `find --format json` remain available. The CLI's `draft` retains URL parameter strings such as `"instrumental": "true"` and omits a disabled switch. Use the combined document's `editor.instrumental` for a Boolean on every record.
- Edit [genres.json](../templates/genres.json) and [edits.json](../examples/edits.json) in the source tree, then run `python3 catalog.py --write`. Run `python3 catalog.py --check` to confirm all generated files are current. See the [contribution guide](../CONTRIBUTING.md) for tests.
