# Contributing to the prompt catalog

Write an original brief with a concrete production problem. Name the pulse, who carries the tune and one audible change. Avoid copied lyrics, named-artist imitation, private details and promotional copy. See the [shared guidelines](https://github.com/ai-song-generator/.github/blob/main/CONTRIBUTING.md).

## Add a template

1. Add a unique lowercase, hyphenated ID to [genres.json](templates/genres.json). Keep released IDs stable. Use one tempo such as `84 BPM` inside the inclusive range. List the sections in performance order. Use [the catalog schema](templates/genres.schema.json) for field types.
2. Add the same ID to [edits.json](examples/edits.json). Give it a real use case, a short independent `before` brief, an actionable `edit` and an explicit `voice` of `vocal` or `instrumental`. Check the voice against the musical directions yourself. Give each new brief useful `aliases`, a `variation` that changes one audible choice, a `why` explaining the trade-off and a `fix` for a specific problem. Keep the same tempo and editor settings in both ideas. Exactly one entry carries `featured: true` for the README.
3. The example prompt becomes the editor idea by default. [Draft overrides](examples/edits.schema.json) may supply `style`, `title` or a shorter `prompt`. Preserve the tempo and intent. Count UTF-16 code units, with limits of 200 for the idea, 100 for Styles and 30 for the title.
4. To propose a [listening comparison](guides/listening.md), use a unique plan ID and a known template ID. Keep settings fixed except for one switch, BPM value, arrangement cue word or appended detail. The validator checks the shape of the edit. Review the meaning by ear only if you choose to run a separate experiment.

## Check your change

From the repository root with Python 3.9+, run

```sh
python3 catalog.py --write
python3 catalog.py
python3 -m unittest discover -s tests -v
```

The search, renderer and checker run offline. To include all four JSON Schema tests as CI does, install the pinned development dependency in a virtual environment.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
```

On Windows use `.venv\Scripts\python.exe`. Review the generated changes to [README](README.md), [examples](examples/try.md) and [data exports](guides/data.md). Check both A and B links for the correct idea, Styles, Title and Instrumental switch. Keep all 40 existing A links compatible with the v1.2.0 fixtures. Test new aliases with `--query` and make sure a vocal brief never appears in an instrumental search. No audio generation is required.

The [v1.0.0](tests/v1.0.0.sha256.json) and [v1.1.0](tests/v1.1.0.sha256.json) fixtures lock the first 16 rows and their published URLs. Leave these fixtures intact when adding prompts. Discuss changes to released data or the schema in an issue first.

For security concerns, [report privately](https://github.com/ai-song-generator/.github/blob/main/SECURITY.md).

## First contributions

- Add a search term a writer actually tried. Include the expected ID and a query that should remain distinct.
- Try a [workshop exercise](guides/workshop.md) and suggest one more specific troubleshooting step. Avoid claiming a listening result without an observation.
- Check one translated guide against the offline CLI. Keep command names and template IDs in English.

## Prepare exports

Use `python3 -m pip install --only-binary=:all: -r requirements-quality.txt` in the development environment. Run `ruff check .` and `python3 scripts/check_docs.py`. Node.js 18+ runs the optional JavaScript example test. For coverage, run `coverage erase`, `coverage run -m unittest discover -s tests`, `coverage combine` and `coverage report -m` in sequence.

For a release, update `VERSION`, the changelog and pinned examples. Regenerate the catalog. Use `python3 scripts/build_release.py ../prompt-assets` with a fresh directory. Inside it run `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS`. The script only assembles files locally. Publish the reviewed commit after checks pass and verify downloads against the manifest.

## Cross-platform checks

The required workflow checks Linux and Windows, then runs coverage and a release rehearsal. [macOS compatibility](.github/workflows/macos.yml) runs separately for each branch push and for pull requests from forks. On a same-repository PR, read the push result for that commit. If a job is stuck waiting for a runner, a maintainer can select **Actions → macOS compatibility → Run workflow** and choose another image for the same branch. Verify the commit SHA. If GitHub cannot allocate a Mac, run the suite from a clean checkout on macOS before releasing. Investigate any actual test failure before publishing. Record the tested commit, Python version and architecture.
