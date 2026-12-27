# Changelog

## [v1.3.1](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/tag/v1.3.1)

- Find instrumental briefs with `vocal-free`, `vocal free` and additional Chinese search terms.
- [Read a CSV row with Python](guides/data.md#read-the-csv-in-python) and keep repeated sections in order and the Instrumental switch as a Boolean.
- [Prepare six listening comparisons](guides/six-comparisons.md) offline. Save the exact A/B ideas and a shuffled, blank CSV. All six are plans with no recordings or results.
- Take the folk outline through [a complete lyric review](https://github.com/ai-song-generator/lyric-structure-tools/blob/main/docs/prompt-to-lyrics.md). All 40 template IDs, existing draft links and four earlier listening plans are preserved.

Thanks to @jayantkjais for [#8](https://github.com/ai-song-generator/ai-music-prompt-templates/pull/8) and @leofratu for [#10](https://github.com/ai-song-generator/ai-music-prompt-templates/pull/10).

## [v1.3.0](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/tag/v1.3.0)

- Search 40 English briefs with 700 additional Chinese, Japanese and Spanish aliases. Instrumental queries filter by the vocal setting, even when a vocal brief mentions instruments.
- Open either idea from [the catalog](examples/try.md) or print a B link with `--variation b --format url`. All 40 original A links and the exported `url` field keep their meaning.
- Align the shaker listening plan with the acoustic folk example. A enters in verse two and B in verse one. Match previous notes by verse number.
- Allow manual macOS retries on alternate images while keeping automatic branch checks.

## [v1.2.0](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/tag/v1.2.0)

- Expand to 40 original briefs, each with a second idea, a rationale and a troubleshooting step. Keep all 16 earlier rows and draft URLs.
- Search across fields and aliases, suggest related briefs and export editor fields or a vocal section outline.
- Ship a [combined JSON document and schema, CSV and JSONL](guides/data.md) alongside the original genre format. Preserve the existing `find --format json` output.
- Walk through [three production decisions](guides/workshop.md). Add Chinese, Japanese and Spanish guides. Listening plans remain untested.

## [v1.1.0](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/tag/v1.1.0)

- Added eight briefs for a podcast, documentary, game, sports replay, wedding, dance class, farewell duet and night ride. The [download](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/download/v1.1.0/genres-v1.1.0.json) keeps the v1.0.0 schema, original rows and IDs. All eight original draft URLs are unchanged.
- Added offline search by BPM range, mood, instrument, voice, use case or exact ID. Export full prompts, draft URLs or JSON with editor settings.
- Replaced opening-sentence excerpts with original creative briefs. [Editorial notes](examples/edits.json) now specify voice and draft settings explicitly.
- Added [four untested listening plans](guides/listening.md), schema checks and compatibility tests for published links. No audio or listening results accompany this release.

## [v1.0.0](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/tag/v1.0.0)

First versioned release of the eight existing Songbounce prompts.

- The [JSON download](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/download/v1.0.0/genres-v1.0.0.json) matches [templates/genres.json at v1.0.0](https://github.com/ai-song-generator/ai-music-prompt-templates/blob/v1.0.0/templates/genres.json) byte for byte. All IDs, fields and prompts are unchanged.
- The [examples](examples/try.md) pair a short brief with the full prompt, a use case and an editable draft. The Pop draft splits out Styles. The Lo-Fi draft enables Instrumental.
- The README now uses the R&B / Neo-Soul arrangement from the catalog, with a bridge after the second chorus.
- Added a JSON Schema, a local checker and tests for the catalog and draft links.

The Git tag identifies a release. The `schema_version` field identifies the JSON format and stays at `1.0.0` for this release.
