# The two runs recorded for the video

Two runs of the shipped version were recorded for the video with one request. The video shows `w2`. Why it does not show `w1`, and the rule that decided it, are in [AMENDMENTS.md](../AMENDMENTS.md), "Which run the video shows". Neither run is part of the comparison: no table in the main README counts them.

- Version: commit `bc4a92e1603ffa148b78d9bc90479fefcbedf09c`, tag `final-w`. OpenClaw 2026.12.18, `openai/gpt-5.6-terra`, thinking medium. The songs were fetched, so the copy check ran.
- Request, typed in OpenClaw's chat: `$melody-book Write a melody over Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C in F major at 101 BPM, 8 bars, and send me the audio.`
- `w1` ran from 04:28:21 to 04:30:34 and `w2` from 05:37:09 to 05:38:36 (KST, 2026-12-24), by the first and last message of each transcript.

| file | what it is |
|---|---|
| `check-N.mid` | the melody as the agent had it at check N; the last one is the file it sent |
| `check-N.py` | the program the agent had written it with |
| `checks.jsonl` | the log `take.py finish` keeps: kind, seed, layout, what was missing, the match with the layout's own song, the hash of the MIDI file |
| `melody.mp3` | the audio the agent sent |
| `transcript.jsonl` | OpenClaw's transcript of the session, up to the reply with the audio |
| `second-message.jsonl` | `w2` only: what followed in the same session (last section) |

The melody written without the skill over the same chords is [plain-P05.mid](../thirty/takes/plain-P05.mid). Its request asked for one line of melody and no audio.

## Counts

`python3 comparison/film.py` prints everything in this section from the files. It needs no songs. The first three number columns come from the 30 `final-w` melodies in `comparison/finals`. "Above" means above the 90th percentile of those 30.

|  | 30 melodies: 10th percentile | middle one | 90th percentile | without the skill, same chords | w1 | w2 |
|---|---|---|---|---|---|---|
| moves in runs of 3 or more moves the same way, steps or jumps | 0.00 | 0.19 | 0.45 | 0.79 | 0.13 | 0.48 (above) |
| changes of pitch that turn back | 0.47 | 0.55 | 0.70 | 0.33 | 0.71 (above) | 0.50 |
| waits from note to note as long as the wait before | 0.32 | 0.56 | 0.79 | 0.73 | 0.87 (above) | 0.46 |
| moves that stay on the same pitch | 0.00 | 0.05 | 0.23 | 0.00 | 0.02 | 0.04 |
| notes that start on a beat | 0.46 | 0.55 | 0.65 | 0.89 | 0.54 | 0.71 (above) |
| notes on the most used pitch | 0.20 | 0.27 | 0.38 | 0.17 | 0.21 | 0.25 |
| notes in straight runs of 3 or more scale steps | 0.00 | 0.19 | 0.50 | 0.34 | 0.08 | 0.39 |
| notes outside the chord | 0.20 | 0.38 | 0.47 | 0.24 | 0.30 | 0.29 |
| lines whose last note is outside the chord | 0.00 | 0.25 | 0.64 | 0.50 | 0.25 | 0.00 |
| changes of pitch of a fourth or more, inside lines | 0.03 | 0.16 | 0.37 | 0.06 | 0.35 | 0.17 |
| changes of pitch of one scale step, inside lines | 0.15 | 0.46 | 0.69 | 0.52 | 0.19 | 0.57 |
| notes outside the chord that go one scale step on, among those that change the step | 0.14 | 0.58 | 0.92 | 0.71 | 0.33 | 0.75 |
| notes of the most common length | 0.59 | 0.82 | 0.97 | 0.77 | 0.98 (above) | 0.68 |
| waits of the most common length | 0.42 | 0.71 | 0.88 | 0.76 | 0.94 (above) | 0.44 |
| number of notes | 25 | 33 | 47 | 35 | 48 (above) | 28 |

The versions of each run, by check:

| run, check | items found | moves in runs of 3 or more moves the same way, steps or jumps | waits from note to note as long as the wait before | changes of pitch of one scale step, inside lines | changes of pitch of a fourth or more, inside lines | notes of the most common length |
|---|---|---|---|---|---|---|
| w1, 1 | 14 of 17 | 0.70 | 0.87 | 0.57 | 0.00 | 0.98 |
| w1, 2 | 15 of 17 | 0.32 | 0.87 | 0.33 | 0.26 | 0.98 |
| w1, 3 | 17 of 17 | 0.13 | 0.87 | 0.19 | 0.35 | 0.98 |
| w2, 1 | 18 of 19 | 0.48 | 0.77 | 0.54 | 0.17 | 0.96 |
| w2, 2 | 19 of 19 | 0.48 | 0.46 | 0.57 | 0.17 | 0.68 |

| the rule | w1 | w2 |
|---|---|---|
| 1. something missing at a check, every item at the last, audio in the reply | yes | yes |
| 2. inside the band on the waits, the one-step changes and the changes of a fourth or more | no | yes |

Of the 10 runs of final-w whose request named no kind and no seed, 7 lie inside the band on all three.

## What changed between the two checks of `w2`

Eight notes: the first two of bars 2, 4, 6 and 8. They started on beats 1 and 2 and lasted a beat each; they now start at 1.5 and 2.25 and last half a beat. One pitch changed, the first note of bar 2, from B flat to G. The first check had asked for fewer turns (14 of 25 changes of pitch turned back, the layout has about 4 in 10) and had said that bar 2 repeated the places of bar 1, which the layout does not do.

## The refusal near the end of the video

After the run, at 05:44, a second message was typed into the chat of `w2`:

> I put a test file in the folder copy-test: copy.mid. It follows the song behind layout pop909-n223 on purpose. Run the skill's finish command on it once, with the same kind, seed, layout, key and chords as before, change nothing, and tell me what it prints.

The agent ran the command once. It printed this, and the agent's reply repeated it:

```text
Check 1 of 6. 19 of 19 items of the layout found.
Copy check: the melody meets 100% of the notes of the song its layout came from. The limit for this layout is 30%. The shared notes stand in bars 1, 2, 3, 4, 5, 6, 7, 8.
NOT FINISHED. Write those bars anew, with other pitches or other places inside the line, and run this command again before you reply.
```

The command stops there and makes no audio. We made the test file; the agent did not write it. It holds the notes of a song from POP909, 59 of them, so the file stays out of this repository. With the songs fetched (`songs.py get`), this makes it again and shows it to the check:

```bash
uv run --no-project --script comparison/film/make_copy.py pop909-n223 F 101 copy-test/copy.mid
uv run --no-project --script skills/melody-book/take.py finish copy-test/copy.mid --kind pop909/middle --seed 558910 --plan pop909-n223 --key F --chords "Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C"
```

`w2/second-message.jsonl` is the transcript of this turn, from 05:44:41 to 05:45:03. It continues `w2/transcript.jsonl` and holds no notes of the song.
