# Changelog

## [v1.0.0](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/tag/v1.0.0)

First versioned release of the eight existing Songbounce prompts.

- The [JSON download](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/download/v1.0.0/genres-v1.0.0.json) matches [templates/genres.json at v1.0.0](https://github.com/ai-song-generator/ai-music-prompt-templates/blob/v1.0.0/templates/genres.json) byte for byte. All IDs, fields and prompts are unchanged.
- The [examples](examples/try.md) pair a short brief with the full prompt, a use case and an editable draft. The Pop draft splits out Styles. The Lo-Fi draft enables Instrumental.
- The README now uses the R&B / Neo-Soul arrangement from the catalog, with a bridge after the second chorus.
- Added a JSON Schema, a local checker and tests for the catalog and draft links.

The Git tag identifies a release. The `schema_version` field identifies the JSON format and stays at `1.0.0` for this release.
