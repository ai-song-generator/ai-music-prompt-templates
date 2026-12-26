# AI Music Prompt Templates

Eight editable music prompts by Songbounce. Pick a tempo, choose who carries the melody and decide where the arrangement changes.

**[Compare all eight prompts](examples/try.md)** · [Download the v1.0.0 JSON](https://github.com/ai-song-generator/ai-music-prompt-templates/releases/download/v1.0.0/genres-v1.0.0.json) · [Writing guide](guides/prompt-writing-guide.md)

<!-- example:start -->
## R&B / Neo-Soul at 84 BPM

> Late-night neo-soul at 84 BPM. Warm electric piano chords, laid-back pocket drums, rounded bassline, and an intimate lead vocal with light harmonies on the chorus. Leave space between phrases.

**Structure**: `Intro → Verse 1 → Chorus → Verse 2 → Chorus → Bridge → Outro`

[Open this draft in Songbounce](https://songbounce.com/ai-music-generator?utm_source=github&utm_medium=referral&utm_campaign=open_tools&utm_content=prompt_rnb-neo-soul#draft?mode=idea&prompt=Late-night+neo-soul+at+84+BPM.+Warm+electric+piano+chords%2C+laid-back+pocket+drums%2C+rounded+bassline%2C+and+an+intimate+lead+vocal+with+light+harmonies+on+the+chorus.+Leave+space+between+phrases.) · Suggested range 76–92 BPM
<!-- example:end -->

Opening a draft fills in the editor. You can change the text before generating audio. Sign in and check the credit cost before you generate. Keep private lyrics out of shared links.

## Use the data locally

[templates/genres.json](templates/genres.json) is the source for the examples. Read it directly with Python 3.9+ using only the standard library.

```python
import json
from pathlib import Path

catalog = json.loads(Path("templates/genres.json").read_text(encoding="utf-8"))
for genre in catalog["genres"]:
    if genre["id"] == "lofi-instrumental":
        print(genre["example_prompt"])
```

Use `id` as the stable key. The [JSON Schema](templates/genres.schema.json) describes the data format. Tempo ranges and section orders are suggestions. The links load the prompt and relevant editor settings, leaving the section outline as a reference.

Run `python3 catalog.py` to check the examples, or see the [contribution guide](CONTRIBUTING.md) to make changes. To check your own lyric sections locally, use [Lyric Structure Tools](https://github.com/ai-song-generator/lyric-structure-tools).

[Changelog](CHANGELOG.md) · [MIT license](LICENSE)
