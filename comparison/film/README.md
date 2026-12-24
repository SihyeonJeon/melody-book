# The seven runs recorded for the video

Seven runs of the shipped version were recorded for the video, one after another, with one request. The video shows `w7`. Two rules decided that, each written after a run had been seen: they are in [AMENDMENTS.md](../AMENDMENTS.md), "Which run the video shows". None of the seven is part of the comparison: no table in the main README counts them.

- Version: commit `bc4a92e1603ffa148b78d9bc90479fefcbedf09c`, tag `final-w`. OpenClaw 2026.12.18, `openai/gpt-5.6-terra`, thinking medium. The songs were fetched, so the copy check ran.
- Request, typed in OpenClaw's chat: `$melody-book Write a melody over Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C in F major at 101 BPM, 8 bars, and send me the audio.`

| run | the agent worked (KST, 2026-12-24) | layout, all of kind `pop909/middle` | items found, by check | read by | result |
|---|---|---|---|---|---|
| `w1` | 04:28:21 to 04:30:34 | `pop909-n224`, seed 916456 | 14, 15, 17 of 17 | its checks alone, then the first rule | missed point 2 |
| `w2` | 05:37:09 to 05:38:36 | `pop909-n223`, seed 558910 | 18, 19 of 19 | the first rule, then the second | met the first; missed points 3 and 4 |
| `w3` | 06:29:41 to 06:32:53 | `pop909-n038`, seed 914218 | 15, 12, 14, 18 of 18 | the second rule | missed points 2 and 4 |
| `w4` | 06:37:35 to 06:40:28 | `pop909-n215`, seed 66870 | 10, 13, 17 of 17 | the second rule | missed point 4 |
| `w5` | 06:45:12 to 06:46:54 | `pop909-n048`, seed 106555 | 19, 21 of 21 | the second rule | missed point 4 |
| `w6` | 06:50:50 to 06:51:52 | `pop909-n049`, seed 495618 | 18 of 18 | the second rule | missed points 1 and 4: its only check found everything |
| `w7` | 06:56:02 to 06:58:35 | `pop909-n216`, seed 413549 | 11, 18, 18, 19 of 19 | the second rule | met all four |

The times are those of the first and last message of each transcript.

| file | what it is |
|---|---|
| `check-N.mid` | the melody as the agent had it at check N; the last one is the file it sent |
| `check-N.py` | the program the agent had written it with; run with mido 1.3.3, each writes the MIDI file beside it |
| `checks.jsonl` | the log `take.py finish` keeps: kind, seed, layout, what was missing, the match with the layout's own song, the hash of the MIDI file |
| `melody.mp3` | the audio the agent sent |
| `transcript.jsonl` | OpenClaw's transcript of the session, up to the reply with the audio |
| `second-message.jsonl` | `w2` and `w7` only: what followed in the same session (last section) |

## The two melodies to play side by side

- With the skill: [w7/melody.mp3](w7/melody.mp3), the audio in the video.
- Without it, same chords: [plain/melody.mp3](plain/melody.mp3).

One person has heard them. On 24 December the entrant was sent three sound files, the melody without the skill and those of `w7` and `w2`, with `w7` labelled as the default. The reply was one line in Korean: "기본값 괜찮긴 하네", roughly "the default one is decent, I'll give it that". It compares that melody with nothing.

`plain/melody.mid` is the run of the comparison's side without the skill on sequence P05, a copy of [plain-P05.mid](../thirty/takes/plain-P05.mid). Its request asked for one line of melody and no audio, so we made the audio with the skill's own renderer and the same instruments:

```bash
uv run --no-project --script skills/melody-book/render.py comparison/film/plain/melody.mid plain.mp3 --chords "Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C" --bar1 4
```

## Counts

`python3 comparison/film.py` prints everything in this section from the files. It needs no songs. The first three number columns come from the 30 `final-w` melodies in `comparison/finals`. "Above" means above the 90th percentile of those 30, "below" under the 10th.

|  | 30 melodies: 10th percentile | middle one | 90th percentile | without the skill, same chords | w1 | w2 | w3 | w4 | w5 | w6 | w7 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| moves in runs of 3 or more moves the same way, steps or jumps | 0.00 | 0.19 | 0.45 | 0.79 | 0.13 | 0.48 (above) | 0.23 | 0.31 | 0.45 | 0.29 | 0.28 |
| changes of pitch that turn back | 0.47 | 0.55 | 0.70 | 0.33 | 0.71 (above) | 0.50 | 0.60 | 0.64 | 0.47 | 0.40 (below) | 0.61 |
| waits from note to note as long as the wait before | 0.32 | 0.56 | 0.79 | 0.73 | 0.87 (above) | 0.46 | 0.40 | 0.64 | 0.58 | 0.70 | 0.68 |
| moves that stay on the same pitch | 0.00 | 0.05 | 0.23 | 0.00 | 0.02 | 0.04 | 0.00 | 0.08 | 0.00 | 0.17 | 0.00 |
| notes that start on a beat | 0.46 | 0.55 | 0.65 | 0.89 | 0.54 | 0.71 (above) | 0.56 | 0.47 | 1.00 (above) | 1.00 (above) | 0.55 |
| notes on the most used pitch | 0.20 | 0.27 | 0.38 | 0.17 | 0.21 | 0.25 | 0.26 | 0.30 | 0.24 | 0.27 | 0.23 |
| notes in straight runs of 3 or more scale steps | 0.00 | 0.19 | 0.50 | 0.34 | 0.08 | 0.39 | 0.37 | 0.23 | 0.19 | 0.27 | 0.07 |
| notes outside the chord | 0.20 | 0.38 | 0.47 | 0.24 | 0.30 | 0.29 | 0.44 | 0.43 | 0.48 (above) | 0.27 | 0.28 |
| lines whose last note is outside the chord | 0.00 | 0.25 | 0.64 | 0.50 | 0.25 | 0.00 | 0.60 | 0.25 | 0.40 | 0.50 | 0.00 |
| changes of pitch of a fourth or more, inside lines | 0.03 | 0.16 | 0.37 | 0.06 | 0.35 | 0.17 | 0.00 (below) | 0.17 | 0.19 | 0.20 | 0.29 |
| changes of pitch of one scale step, inside lines | 0.15 | 0.46 | 0.69 | 0.52 | 0.19 | 0.57 | 0.55 | 0.62 | 0.62 | 0.47 | 0.20 |
| notes outside the chord that go one scale step on, among those that change the step | 0.14 | 0.58 | 0.92 | 0.71 | 0.33 | 0.75 | 0.56 | 0.73 | 0.50 | 0.75 | 0.36 |
| notes of the most common length | 0.59 | 0.82 | 0.97 | 0.77 | 0.98 (above) | 0.68 | 0.74 | 0.83 | 0.76 | 0.95 | 0.80 |
| waits of the most common length | 0.42 | 0.71 | 0.88 | 0.76 | 0.94 (above) | 0.44 | 0.69 | 0.66 | 0.80 | 0.86 | 0.85 |
| number of notes | 25 | 33 | 47 | 35 | 48 (above) | 28 | 27 | 30 | 21 (below) | 22 (below) | 40 |
| rows outside the 10th to 90th percentile, of 15 | | | | | 5 | 2 | 1 | 0 | 3 | 3 | 0 |

The versions of each run, by check:

| run, check | items found | moves in runs of 3 or more moves the same way, steps or jumps | waits from note to note as long as the wait before | changes of pitch of one scale step, inside lines | changes of pitch of a fourth or more, inside lines | notes of the most common length |
|---|---|---|---|---|---|---|
| w1, 1 | 14 of 17 | 0.70 | 0.87 | 0.57 | 0.00 | 0.98 |
| w1, 2 | 15 of 17 | 0.32 | 0.87 | 0.33 | 0.26 | 0.98 |
| w1, 3 | 17 of 17 | 0.13 | 0.87 | 0.19 | 0.35 | 0.98 |
| w2, 1 | 18 of 19 | 0.48 | 0.77 | 0.54 | 0.17 | 0.96 |
| w2, 2 | 19 of 19 | 0.48 | 0.46 | 0.57 | 0.17 | 0.68 |
| w3, 1 | 15 of 18 | 0.27 | 0.14 | 0.39 | 0.00 | 0.70 |
| w3, 2 | 12 of 18 | 0.27 | 0.14 | 0.39 | 0.00 | 0.70 |
| w3, 3 | 14 of 18 | 0.27 | 0.14 | 0.39 | 0.00 | 0.70 |
| w3, 4 | 18 of 18 | 0.23 | 0.40 | 0.55 | 0.00 | 0.74 |
| w4, 1 | 10 of 17 | 0.00 | 0.50 | 0.35 | 0.30 | 0.79 |
| w4, 2 | 13 of 17 | 0.48 | 0.62 | 0.60 | 0.07 | 0.85 |
| w4, 3 | 17 of 17 | 0.31 | 0.64 | 0.62 | 0.17 | 0.83 |
| w5, 1 | 19 of 21 | 0.15 | 0.58 | 0.25 | 0.31 | 0.76 |
| w5, 2 | 21 of 21 | 0.45 | 0.58 | 0.62 | 0.19 | 0.76 |
| w6, 1 | 18 of 18 | 0.29 | 0.70 | 0.47 | 0.20 | 0.95 |
| w7, 1 | 11 of 19 | 0.49 | 0.71 | 0.34 | 0.17 | 0.77 |
| w7, 2 | 18 of 19 | 0.32 | 0.62 | 0.18 | 0.26 | 0.79 |
| w7, 3 | 18 of 19 | 0.30 | 0.61 | 0.12 | 0.28 | 0.76 |
| w7, 4 | 19 of 19 | 0.28 | 0.68 | 0.20 | 0.29 | 0.80 |

| point | w1 | w2 | w3 | w4 | w5 | w6 | w7 |
|---|---|---|---|---|---|---|---|
| 1. an unfinished check, every item at the last one, audio in the reply | yes | yes | yes | yes | yes | no | yes |
| 2. inside the band on the waits, the one-step changes and the changes of a fourth or more | no | yes | no | yes | yes | yes | yes |
| 3. inside the band on moves in runs of 3 or more the same way | yes | no | yes | yes | yes | yes | yes |
| 4. the first check misses the item on such moves, with a count above the layout's figure | yes | no | no | no | no | no | yes |
| what the first check printed there | 33 of 47, layout 1 in 10 | - | - | 0 of 27, layout 3 in 10 | 3 of 20, layout 5 in 10 | - | 21 of 43, layout 2 in 10 |

The first rule, points 1 and 2 on the runs after w1, gives w2. The second, points 1 to 4 on the runs after w2, gives w7. The video shows w7.

- Of the 30 melodies of final-w, 18 meet point 2 and 15 meet points 2 and 3.
- Of its ten repeats, 4 meet point 2 and 4 meet points 2 and 3.
- Of its ten runs whose request named no kind and no seed, 7 meet point 2 and 6 meet points 2 and 3.

## What changed between the checks of `w7`

| check | items found | notes | moves in runs of three or more one way | missing |
|---|---|---|---|---|
| 1 | 11 of 19 | 44 | 21 of 43 | where lines 3, 4 and 5 start or stop (4 items), two bars that come back, the last bar with one or two notes, the moves one way |
| 2 | 18 of 19 | 39 | 12 of 38 | bar 7 brings back bar 5 |
| 3 | 18 of 19 | 38 | 11 of 37 | where line 5 stops |
| 4 | 19 of 19 | 40 | 11 of 39 | nothing |

The layout has about 2 in 10 moves in such runs, and the melody without the skill has 27 of 34.

## What changed between the two checks of `w2`

Eight notes: the first two of bars 2, 4, 6 and 8. They started on beats 1 and 2 and lasted a beat each; they now start at 1.5 and 2.25 and last half a beat. One pitch changed, the first note of bar 2, from B flat to G. The first check had asked for fewer turns (14 of 25 changes of pitch turned back, the layout has about 4 in 10) and had said that bar 2 repeated the places of bar 1, which the layout does not do.

## The refusal near the end of the video

After the run, from 07:05:23 to 07:05:51, a second message was typed into the chat of `w7` and answered:

> I put a test file in the folder copy-test: copy.mid. It follows the song behind layout pop909-n216 on purpose. Run the skill's finish command on it once, with the same kind, seed, layout, key and chords as before, change nothing, and tell me what it prints.

The agent ran the command once. It printed this, and the agent's reply repeated it:

```text
Check 1 of 6. 19 of 19 items of the layout found.
Copy check: the melody meets 100% of the notes of the song its layout came from. The limit for this layout is 30%. The shared notes stand in bars 1, 2, 3, 4, 5, 6, 7.
NOT FINISHED. Write those bars anew, with other pitches or other places inside the line, and run this command again before you reply.
```

The command stops there and makes no audio. We made the test file; the agent did not write it. It holds the notes of a song from POP909, 39 of them, so the file stays out of this repository. With the songs fetched (`songs.py get`), this makes it again and shows it to the check:

```bash
uv run --no-project --script comparison/film/make_copy.py pop909-n216 F 101 copy-test/copy.mid
uv run --no-project --script skills/melody-book/take.py finish copy-test/copy.mid --kind pop909/middle --seed 413549 --plan pop909-n216 --key F --chords "Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C"
```

`w7/second-message.jsonl` is the transcript of this turn. It continues `w7/transcript.jsonl` and holds no notes of the song.

The same had been done before in the chat of `w2`, for the cut made from that run: `w2/second-message.jsonl`, from 05:44:41 to 05:45:03. There the layout was `pop909-n223` and the test file had 59 notes. The command printed:

```text
Check 1 of 6. 19 of 19 items of the layout found.
Copy check: the melody meets 100% of the notes of the song its layout came from. The limit for this layout is 30%. The shared notes stand in bars 1, 2, 3, 4, 5, 6, 7, 8.
NOT FINISHED. Write those bars anew, with other pitches or other places inside the line, and run this command again before you reply.
```

```bash
uv run --no-project --script comparison/film/make_copy.py pop909-n223 F 101 copy-test/copy.mid
uv run --no-project --script skills/melody-book/take.py finish copy-test/copy.mid --kind pop909/middle --seed 558910 --plan pop909-n223 --key F --chords "Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C"
```
