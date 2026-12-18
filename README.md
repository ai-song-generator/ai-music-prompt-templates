# AI Music Prompt Templates

Structured, open-source prompt templates, genre metadata, and songwriting frameworks for AI music creation. Maintained by [Songbounce](https://songbounce.com/).

These templates work across modern text-to-song and lyrics-to-music workflows. They focus on concrete musical attributes—tempo, vocal delivery, instrumentation, and song structure—rather than vague buzzwords.

## Contents

- [`templates/genres.json`](./templates/genres.json) — Machine-readable templates for 8 genres (Pop, R&B / Neo-Soul, K-Pop / Synth-Pop, Acoustic Folk, Hip-Hop / Boom Bap, Country Pop, Indie Rock, and Lo-Fi Instrumental).
- [`guides/prompt-writing-guide.md`](./guides/prompt-writing-guide.md) — Practical guide to turning a short scene or mood into a singable prompt.
- [`CONTRIBUTING.md`](./CONTRIBUTING.md) — How to submit a new genre template or refine an existing prompt.

## Quick Example (R&B / Neo-Soul)

- **BPM Range**: 76–92
- **Structure**: `Intro - Verse 1 - Pre-Chorus - Chorus - Verse 2 - Chorus - Outro`
- **Prompt**:
  > Late-night contemporary R&B at 84 BPM. Warm electric piano chords, soft brushed snare, deep rounded bassline, and an intimate lead vocal with light harmonies in the chorus. Leave a beat of silence after the hook line.

## Related Resources

- [`lyric-structure-tools`](https://github.com/ai-song-generator/lyric-structure-tools) — Zero-dependency Python CLI to check section tags, line lengths, and syllable pacing before generating audio.
- [Songbounce](https://songbounce.com/) — Web workspace for turning lyrics, ideas, or hummed melodies into songs.

## License

MIT License. See [`LICENSE`](./LICENSE).
