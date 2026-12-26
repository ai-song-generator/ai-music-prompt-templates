# Contributing to the prompt catalog

Write an original brief with a concrete production problem. Name the pulse, who carries the tune and one audible change. Avoid copied lyrics, named-artist imitation, private details and promotional copy. See the [shared guidelines](https://github.com/ai-song-generator/.github/blob/main/CONTRIBUTING.md).

## Add a template

1. Add a unique lowercase, hyphenated ID to [genres.json](templates/genres.json). Keep released IDs stable. Use one tempo such as `84 BPM` inside the inclusive range. List the sections in performance order. Use [the catalog schema](templates/genres.schema.json) for field types.
2. Add the same ID to [edits.json](examples/edits.json). Give it a real use case, a short independent `before` brief, an actionable `edit` and an explicit `voice` of `vocal` or `instrumental`. Check the voice against the musical directions yourself. Exactly one entry carries `featured: true` for the README.
3. The example prompt becomes the editor idea by default. [Draft overrides](examples/edits.schema.json) may supply `style`, `title` or a shorter `prompt`. Preserve the tempo and intent. Count UTF-16 code units, with limits of 200 for the idea, 100 for Styles and 30 for the title.
4. To propose a [listening comparison](guides/listening.md), use a unique plan ID and a known template ID. Keep settings fixed except for one switch, BPM value, arrangement cue word or appended detail. The validator checks the shape of the edit. Review the meaning by ear only if you choose to run a separate experiment.

## Check your change

From the repository root with Python 3.9+, run

```sh
python3 catalog.py --write
python3 catalog.py
python3 -m unittest discover -s tests -v
```

The search, renderer and checker run offline. To include all three JSON Schema tests as CI does, install the pinned development dependency in a virtual environment.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
```

On Windows use `.venv\Scripts\python.exe`. Review the generated changes to [README](README.md) and [examples](examples/try.md). Open the affected public draft and check its idea, Styles and Instrumental switch. No audio generation is required.

The [compatibility fixture](tests/v1.0.0.sha256.json) locks each original row and its published URL to the v1.0.0 tag. Leave this fixture intact when adding prompts. Discuss changes to released data or the schema in an issue first.

For security concerns, [report privately](https://github.com/ai-song-generator/.github/blob/main/SECURITY.md).
