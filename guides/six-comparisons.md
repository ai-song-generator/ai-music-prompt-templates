# Six arrangements to compare by ear

**Planned only.** These are listening questions for six pairs in the [catalog](../examples/try.md). There are no recordings, ratings or winners. You can inspect all twelve inputs and prepare the sheets offline.

## Prepare a session

From the project root, use Python 3.9 or later. Choose a new output directory. On Windows, `py -3` can replace `python3`.

```sh
python3 catalog.py --check
python3 examples/prepare_listening.py ../listening-session
```

If you downloaded just `prepare_listening.py` and `catalog.json` from the [same release](https://github.com/ai-song-generator/ai-music-prompt-templates/releases), put them together and run `python3 prepare_listening.py session --catalog catalog.json`.

| File | Who needs it | Contents |
| --- | --- | --- |
| `key.json` | Session organizer | Catalog version, randomized track codes, rounds, A/B assignments and exact editor fields |
| `observations.csv` | Listener | Codes and scene IDs in playback order, with empty columns for observations |

Add `--rounds 2` for two pairs per scene (24 inputs). Each run assigns new codes. Save the key to reproduce the mapping. The ideas and settings come from the same catalog in either order. A new run refuses to overwrite an existing session.

## Decide what to listen for

Give listeners the scene and the question in the last column. Keep the A/B column and the key with the organizer. Times are relative to the start of each take.

| Scene | A → B | What should the listener mark? |
| --- | --- | --- |
| [Acoustic folk](../examples/try.md#template-acoustic-folk) · 92 BPM | Shaker enters in verse two → verse one | Mark both verse starts and the first sustained shaker pattern. Which verse contains it? If verse two cannot be located, flag the comparison. |
| [Cinematic piano](../examples/try.md#template-emotional-piano) · 68 BPM | Cello doubles the top notes → answers each phrase | On the reprise, mark two piano phrase endings. Does the cello follow the top notes at the same time, enter in the gaps or do both? |
| [Podcast intro](../examples/try.md#template-jazz-podcast) · 88 BPM | Short muted trumpet call → one note | After the two opening bars, count distinct horn attacks. Mark the last tail relative to a fixed host entrance. A long single note can still obscure a word. |
| [Lo-fi instrumental](../examples/try.md#template-lofi-instrumental) · 74 BPM | Muted guitar melody → chords | Mark the first four bars with clear guitar. Is it carrying a single moving line or striking several notes together? If the piano masks it, mark it unclear. |
| [Puzzle game soundtrack](../examples/try.md#template-chiptune-puzzle) · 104 BPM | Pickup into the loop → short rest | Join the end to the start twice without a crossfade. Mark the last attack and the next downbeat. Is there a pickup, a gap or a fade? Log any click separately. |
| [R&B / neo-soul](../examples/try.md#template-rnb-neo-soul) · 84 BPM | Light chorus harmonies → hummed reply | Mark the first chorus lead phrase and the next vocal entrance. Do voices overlap on the words or hum in the space after them? Note a missing lead. |

For example, inspect the two guitar ideas without opening an editor.

```sh
python3 catalog.py find --id lofi-instrumental --format editor
python3 catalog.py find --id lofi-instrumental --variation b --format editor
```

Both ideas say 74 BPM and keep Instrumental on. The words “melody” and “chords” distinguish the two. The older [reading-pace plan](listening.md) tests tempo instead. Its results would answer a different question. The folk pair here repeats the existing shaker test and should only be counted once.

## If you later make recordings

1. **Fix the conditions.** Decide the number of rounds and takes first. Check any cost before generating. Use `editor` from the key in idea mode, leaving absent fields empty. Keep the same model, version, duration and other settings within a pair. Match the seed if supported. Record the date, settings and unavailable controls privately. The written inputs are reproducible. The sound can vary.
2. **Keep every take.** Use only the code on the playback file. Remove identifying metadata from listening copies. For multiple outputs, suffix codes with `-1`, `-2` and so on, duplicate the corresponding CSV rows and shuffle those rows. Preserve the original code in the private log. Record failures too.
3. **Listen before revealing.** Match playback levels. Give each listener a fresh CSV and the same cue definitions. Use `heard`, `absent`, `unclear` or `unavailable` for status. Add a time or range in `mm:ss`, describe the cue and note distractions. Leave time blank for a missing cue. A solo organizer who remembers the assignments should label the review unblinded.
4. **Compare within each round.** Freeze notes before opening the key. Match codes by scene, round and take number. Count pairs that followed the requested direction, went the other way or sounded the same. Report missing, ambiguous and unmatched takes separately with the total attempted. A preference for a take is a separate judgment.

Keep the key, recordings and notes private unless cleared for sharing. For more practice with dialogue and arrangement choices, see [three production exercises](workshop.md).
