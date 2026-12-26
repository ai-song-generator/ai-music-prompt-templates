# AI Music Prompt Templates

Find a starting point for a track, then change one musical decision. Songbounce’s 16 original briefs cover vocal hooks, duets, music under speech, game loops and more.

**[Browse the prompts and editable drafts](examples/try.md)** · [Download the v1.1.0 JSON](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/download/v1.1.0/genres-v1.1.0.json) · [Writing guide](guides/prompt-writing-guide.md)

<!-- example:start -->
## R&B / Neo-Soul at 84 BPM

> Late-night neo-soul at 84 BPM. Warm electric piano chords, laid-back pocket drums, rounded bassline, and an intimate lead vocal with light harmonies on the chorus. Leave space between phrases.

**Structure**: `Intro → Verse 1 → Chorus → Verse 2 → Chorus → Bridge → Outro`

[Open this draft in Songbounce](https://songbounce.com/ai-music-generator?utm_source=github&utm_medium=referral&utm_campaign=open_tools&utm_content=prompt_rnb-neo-soul#draft?mode=idea&prompt=Late-night+neo-soul+at+84+BPM.+Warm+electric+piano+chords%2C+laid-back+pocket+drums%2C+rounded+bassline%2C+and+an+intimate+lead+vocal+with+light+harmonies+on+the+chorus.+Leave+space+between+phrases.) · Suggested range 76–92 BPM
<!-- example:end -->

Try delaying the harmonies until the second chorus. The link fills in the idea, leaving the suggested section order here for reference. Opening a draft does not generate audio. Sign in and check the credit cost before generating. Keep private lyrics out of shared links.

## Find a prompt offline

[Download and unpack the catalog](https://github.com/ai-song-generator/ai-music-prompt-templates/archive/refs/tags/v1.1.0.zip). In the extracted directory, use Python 3.9+ with no extra packages. To get a copyable brief for a podcast intro, run

```sh
python3 catalog.py find --use podcast --format copy
```

> Instrumental jazz intro at 88 BPM. Two bars of brushed snare and upright bass, then a short muted trumpet call. Drop the horn under the host and let soft piano chords mark each new phrase.

Combine filters to narrow the list or export a draft.

```sh
python3 catalog.py find --bpm 84 --voice instrumental
python3 catalog.py find --mood warm --instrument piano --voice vocal --format json
python3 catalog.py find --id lofi-instrumental --format url
```

- `--bpm` matches the inclusive suggested range. It leaves the example tempo unchanged.
- `--mood`, `--instrument` and `--use` match partial text regardless of case. `--id` takes an exact ID.
- The default list shows IDs and use cases. `copy` prints full prompts, `url` prints draft links and `json` includes the editor fields. An empty JSON search returns `[]`.

## Work with the data

[genres.json](templates/genres.json) keeps the [v1.0.0 data format](templates/genres.schema.json). Join it to [edits.json](examples/edits.json) by `id` for use cases, voice settings and editor overrides. Run `python3 catalog.py` to check the catalog and generated examples.

[Four planned listening comparisons](guides/listening.md) isolate a voice setting, tempo, shaker entrance and prompt detail. They have no recorded results. For songs with lyrics, [Lyric Structure Tools](https://github.com/ai-song-generator/lyric-structure-tools) checks section labels locally.

[Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)
