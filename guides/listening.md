# Plan a listening comparison

For the published catalog variations, [prepare six A/B pairs and a blank listening sheet](six-comparisons.md). The four tests below use their own inputs. Only the shaker pair is shared.

**All four comparisons are untested.** The [plan file](../examples/listening.json) contains the exact A and B inputs for idea mode. It includes no audio, ratings or results. The [schema](../examples/listening.schema.json) accepts planned comparisons only.

| ID | Change | What to mark |
| --- | --- | --- |
| `voice-switch` | Keep the same 84 BPM neo-soul brief and switch Instrumental from off to on. Both sides omit a lead direction to avoid contradicting the switch. | At the first hook, identify the lead and any sung words or wordless voice. An unvoiced A makes the vocal comparison inconclusive. |
| `reading-pace` | Keep the lo-fi arrangement and change 74 BPM to 82 BPM. | Tap the pulse for 16 beats. Log the measured tempo and whether you followed the guitar or drums first. |
| `shaker-entry` | Move the acoustic shaker from verse two to verse one. | Mark the shaker entrance and the start of verse two. Count the offset in beats. |
| `chorus-detail` | Add one sentence asking for a sparse pop verse. Keep Styles and every other word fixed. | Count parts at the end of verse one and the start of the chorus. Note the first claps and harmonies. |

## Run a pair

1. Choose a question before listening. Copy `a` and `b` from the same plan. Each contains the literal idea text, the Instrumental switch as a boolean and any Styles value. Leave omitted fields empty. Save the catalog version and plan ID.
2. If you choose to generate, check the cost first. Keep the model, version, duration and other settings identical. Use the same seed within each pair if available. Record unavailable controls. Decide how many pairs to make in advance and keep every take.
3. Hide the labels, shuffle the order and match playback loudness. Listen once for the cue, then replay to mark times. Record an absent or ambiguous cue explicitly. Reveal the labels only after taking notes.
4. Compare observations within each pair. A model can ignore a prompt or vary across runs. Keep inconclusive pairs and report how often the intended change was audible.

Use one row per take in a private log. Keep any playback references private until you have permission to share them.

| Plan and version | Model and settings | Pair / blind label | Cue and timestamp | Uncertain or missing | A or B after reveal |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

`python3 catalog.py` checks both input lengths, tempo ranges and the declared difference in each pair. It never requests audio.
