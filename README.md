# AI Music Prompt Templates

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

[![Checks](https://github.com/ai-song-generator/ai-music-prompt-templates/actions/workflows/templates.yml/badge.svg)](https://github.com/ai-song-generator/ai-music-prompt-templates/actions/workflows/templates.yml)
[![Release](https://img.shields.io/github/v/release/ai-song-generator/ai-music-prompt-templates)](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/latest)
![Python 3.9 or later](https://img.shields.io/badge/python-3.9%2B-3973a6)
[![MIT](https://img.shields.io/badge/license-MIT-9cc955)](LICENSE)

**40 original music briefs, each with two ways to arrange it.** Find a sound, compare one creative choice and copy the idea into your own workflow. Includes 22 vocal and 18 instrumental arrangements, editable drafts and troubleshooting notes.

**[Browse all 40](examples/try.md)** · [Download JSON](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/download/v1.3.1/catalog.json) · [CSV](dist/prompts.csv) · [JSONL](dist/prompts.jsonl) · [Data guide](guides/data.md)

![Offline search, editor fields and a lyric outline from the command line](assets/demo.gif)

## Where do you want to start?

| I need… | Try | What to change |
| --- | --- | --- |
| Music under a speaking voice | [Podcast intro](examples/try.md#template-jazz-podcast) | Where to leave space for the host |
| A verse that builds without a tempo change | [Acoustic folk](examples/try.md#template-acoustic-folk) | Which verse gets the shaker |
| Music that survives repeated playback | [Puzzle game](examples/try.md#template-chiptune-puzzle) | The transition back to the first loop |
| A melody for two characters | [Folk duet](examples/try.md#template-folk-duet) | Who leads and when voices meet |
| Room for a line of dialogue | [Cinematic piano](examples/try.md#template-emotional-piano) | When the accompaniment steps back |

[Study three production problems](guides/workshop.md) or start with the editable example below. Variations show intended changes in writing. Actual results depend on the model, settings and take.

<!-- example:start -->
## R&B / Neo-Soul at 84 BPM

> Late-night neo-soul at 84 BPM. Warm electric piano chords, laid-back pocket drums, rounded bassline, and an intimate lead vocal with light harmonies on the chorus. Leave space between phrases.

**Structure**: `Intro → Verse 1 → Chorus → Verse 2 → Chorus → Bridge → Outro`

[Open this draft in Songbounce](https://songbounce.com/ai-music-generator?utm_source=github&utm_medium=referral&utm_campaign=open_tools&utm_content=prompt_rnb-neo-soul#draft?mode=idea&prompt=Late-night+neo-soul+at+84+BPM.+Warm+electric+piano+chords%2C+laid-back+pocket+drums%2C+rounded+bassline%2C+and+an+intimate+lead+vocal+with+light+harmonies+on+the+chorus.+Leave+space+between+phrases.) · Suggested range 76–92 BPM
<!-- example:end -->

Try delaying the harmonies until the second chorus. The link fills in the idea, leaving the suggested section order here for reference. Opening a draft does not generate audio. Sign in and check the credit cost before generating. Keep private lyrics out of shared links.

## Find a prompt offline

[Download and unpack the catalog](https://github.com/ai-song-generator/ai-music-prompt-templates/archive/refs/tags/v1.3.1.zip). In the extracted directory, use Python 3.9+ with no extra packages.

```sh
python3 catalog.py find --query "cinematic piano"
python3 catalog.py find --query "钢琴纯音乐"
python3 catalog.py find --query "ボーカルなし"
python3 catalog.py find --query "dúo de folk" --voice vocal
python3 catalog.py find --similar-to acoustic-folk
python3 catalog.py find --bpm 84 --voice instrumental
```

Use `--query` for keywords in English, Chinese, Japanese or Spanish. Try `pódcast` or `podcast`. A search for `instrumental`, `纯音乐`, `ボーカルなし` or `sin voz` returns the 18 instrumental briefs. The search uses curated terms and aliases. The prompts are in English.

Use English tags for `--use`, `--instrument` and `--mood`. Narrow by `--voice` or exact `--id`. The BPM filter searches an inclusive suggested range. The original tempo stays intact. If an exact ID conflicts with the tempo or voice, text output explains the mismatch on stderr. JSON output still returns an empty array.

## Copy the right fields

```sh
python3 catalog.py find --id pop --format editor
python3 catalog.py find --id acoustic-folk --variation b --format editor
python3 catalog.py find --id jazz-podcast --format copy
python3 catalog.py find --id lofi-instrumental --format url
python3 catalog.py find --id acoustic-folk --variation b --format url
python3 catalog.py find --query rap --format json
```

Use `editor` for separate Idea, Styles, Title and Instrumental settings. The general `copy` format keeps the full text, which can exceed an editor's idea limit. In the Pop draft, Styles holds the genre so the idea fits in 200 characters.

[Open either draft](examples/try.md) or use `--format url` to print a link offline. The default is A. Add `--variation b` to try the edit with the same settings. In acoustic folk, A brings in the shaker in verse two and B brings it in a verse earlier.

## Turn a brief into a lyric draft

```sh
python3 catalog.py find --id acoustic-folk --format outline > folk.txt
```

Choose one vocal template. Write your own lines below each label, mark any silent introduction as `[Instrumental Intro]` and leave blank lines between sections. Check the completed file locally with [Lyric Structure Tools](https://github.com/ai-song-generator/lyric-structure-tools). An empty outline is a writing aid. It will trigger warnings until filled.

[Work through Last Bus In](https://github.com/ai-song-generator/lyric-structure-tools/blob/main/docs/prompt-to-lyrics.md) to see the folk outline filled in. Fix two empty sections, then find the line where a postcard gets a reply.

## Compare six arrangements offline

```sh
python3 examples/prepare_listening.py ../listening-session
```

Prepare 12 written inputs and a blank CSV with shuffled track codes. [Follow the six comparisons](guides/six-comparisons.md) to check shaker timing, a cello response, a podcast cue, guitar texture, a loop boundary and a chorus reply. No audio is included or generated.

## Reuse or contribute

[Data contracts and JavaScript example](guides/data.md) · [Writing guide](guides/prompt-writing-guide.md) · [Four listening plans](guides/listening.md)

The [original genre data](templates/genres.json) and its v1.0.0 schema remain available. The [joined catalog](dist/catalog.json) includes both directions, editor settings, a draft URL and notes for each brief. Run `python3 catalog.py` to check sources and generated files.

[Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)
