# Contributing to the prompt catalog

Use a small, original example to explain the arrangement you want to change. Describe the tempo, instrumentation, vocal delivery and dynamics. Avoid named-artist imitation, promotional copy and private lyrics. Follow the [shared guidelines](https://github.com/ai-song-generator/.github/blob/main/CONTRIBUTING.md).

## Edit an example

1. Edit [genres.json](templates/genres.json) for musical fields and [edits.json](examples/edits.json) for use cases and editing notes. Keep existing IDs stable. For a new genre or a format change, start by discussing the scope in an issue.
2. Use a single BPM value inside the recommended range. Match the instrumental setting to the vocal direction. Keep each idea within the editor limit of 200 UTF-16 code units.
3. With Python 3.9 or later, run these commands from the repository root. Only the schema test needs the optional development dependency. The catalog and generator work offline with the standard library.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements-dev.txt
.venv/bin/python catalog.py --write
.venv/bin/python catalog.py
.venv/bin/python -m unittest discover -s tests -v
```

On Windows, use `.venv\Scripts\python.exe` in place of `.venv/bin/python`.

4. Review both generated Markdown changes. Open the affected public draft and check the text, style and instrumental setting before submitting the pull request. There is no need to generate audio.

For security concerns, [report privately](https://github.com/ai-song-generator/.github/blob/main/SECURITY.md).
