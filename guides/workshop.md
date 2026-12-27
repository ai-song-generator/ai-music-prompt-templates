# Three decisions to make before keeping a take

Run these commands from the repository root to print the editor fields offline. Each pair uses the [catalog](../examples/try.md) labels. Open A or B directly from the catalog, or change `--format editor` to `--format url` below to print a link.

The exercises below are untested. If you generate audio, check the cost first. Keep the model, duration and available settings fixed within each pair. Match playback levels and hide the labels until you have written down what you heard.

## Can the host start on time?

[Podcast intro](../examples/try.md#template-jazz-podcast) · 88 BPM · Instrumental on

```sh
python3 catalog.py find --id jazz-podcast --format editor
python3 catalog.py find --id jazz-podcast --format editor --variation b
```

Both ideas give brushed snare and upright bass two opening bars. A asks for **a short muted trumpet call**. B asks for **one muted trumpet note**. A single note can still ring over the voice.

1. Record the first sentence of your introduction. Place that recording at the same planned start time over both takes.
2. On the first pass, ask a listener to repeat the opening words. On the second, mark the last audible trumpet sound and the host's first syllable.
3. If both openings are clear, choose the cue that makes the show easiest to recognize. If the horn masks a word in both, try ending it just before the first syllable. Keep the host in place so you can judge that edit.

## Does verse two feel like a turn in the story?

[Acoustic folk](../examples/try.md#template-acoustic-folk) · 92 BPM · Instrumental off

```sh
python3 catalog.py find --id acoustic-folk --format editor
python3 catalog.py find --id acoustic-folk --format editor --variation b
python3 catalog.py find --id acoustic-folk --format outline
```

A brings the shaker in on **verse two**. B starts it on **verse one**. Both keep the soft harmony on the final chorus.

Use the outline to locate the first chorus and the verse that follows it. Mark the start of that verse before listening specifically for the shaker. Tap along with the guitar and count how many beats early or late the shaker enters.

- If the delayed entrance helps you find the new verse, keep that cue. If the first verse needs more movement, try the early entrance.
- If you cannot separate the shaker from the guitar, mark the timing as unclear. Try a dry shaker on the offbeats in both ideas for a fresh comparison.

**Comparing older notes?** The [shaker-entry listening plan](listening.md) used the reverse order before v1.3.0. Match takes by verse number when comparing results across versions.

## Can the puzzle loop restart without breaking the pulse?

[Puzzle chiptune](../examples/try.md#template-chiptune-puzzle) · 104 BPM · Instrumental on

```sh
python3 catalog.py find --id chiptune-puzzle --format editor
python3 catalog.py find --id chiptune-puzzle --format editor --variation b
```

Loop A and Loop B are sections of the music. Both versions move from a square wave tune in Loop A to soft noise clicks in Loop B and ask for no fade.

| Version | End of Loop B | What to check at the return to Loop A |
| --- | --- | --- |
| A | A pickup leads into the tune | Does the lead-in make the first beat sound doubled? |
| B | A short rest precedes the tune | Can you keep tapping through the gap? |

Place two copies of one complete cycle end to end. Tap with the triangle bass across the join, then repeat with the other version. If the bass lands late in both, check the cut points for extra silence before editing the prompts. If only the rest interrupts your count, let the clicks continue a little longer and keep the next downbeat in place.

## Record one observation per take

Write down a missing cue explicitly. If neither take follows the requested change, leave the decision open.

| Template and take | Cue heard and time | Effect on speech, story or pulse | Version after reveal | Keep or retry |
| --- | --- | --- | --- | --- |
| | | | | |
| | | | | |

[Prepare a listening sheet](six-comparisons.md) for these exercises and three more catalog pairs.
