# Comparison plan: one agent, 30 chord sequences, with and without the skill

Written before any take over these chords existed. The sha256 of this file is recorded with its time in the project's hash record; the takes come after it.

## Questions

1. Given the same request, does an OpenClaw agent write an eight-bar melody that sits closer to what sung sections of known songs do when it uses the `melody-book` skill than when it has no skill?
2. Does the second version of the book (note figures and note cards) add anything over the first (layouts and twelve cards)?
3. Does a third version, which also says for each line whether its last note is in the chord, keep the agent's notes closer to the chords than the second?

## Material

- 30 chord sequences, P01 to P30, in `progressions.json`: 15 from the Rolling Stone corpus and 15 from POP909, drawn by `draw.py` with seed 20261224 on 2026-12-24 at 01:02 KST. Each has a key, a tempo, a `kind` of the book and a `plan_seed`.
- Reference for a take: the 8-bar sung sections of the songs of its progression's kind (`rs200`: 99 songs; the three POP909 tempo kinds: 130 to 137 each).

## Arms

| arm | skill installed | what the agent can read |
|---|---|---|
| PLAIN | none | the request |
| A | `melody-book` at tag `book-a`, commit `4428b8c2bbfb8125942b97a686e9d3aa64e8ef1b` | layouts of 627 sections and twelve cards |
| B | tag `book-b`, commit `3af229c0d02487ef047a5c0f4a5acad727ffc037` | the same, plus eight note cards and three note figures for each layout |
| C | tag `book-c`, commit `b663ae0eedafc023e3c18dc74efdae8605565ca2` | as B, plus for each line of a layout whether its last note is in the chord |
| U | as C, not named in the request | as C |
| U-first | tag `book-first`, commit `eecb83d1663ecd81d659e583b597e026135bf434`, not named in the request | as A, with the first version of the steps: check and render as separate commands |

The agent is the same in every arm: OpenClaw 2026.12.18, model `openai/gpt-5.6-terra`, thinking medium. Each run gets a new container and a new session, with a limit of 15 minutes for the turn. The skill folder is exported from the builder's repository at the tag's commit; only `skills/melody-book` reaches the agent's workspace. A, B, C and U have the corpora fetched to a folder outside the workspace, so that `take.py finish` runs its copy check; PLAIN and U-first have none, since nothing in them uses the songs. Two boxes run the queue; each gets the same number of runs of every arm in a block, and the order inside a block is shuffled with seed 20261224. PLAIN, A, B and C run once for each of the 30 sequences, 120 runs. They are queued in three blocks of ten sequences, five from each corpus in every block (block 1: P01 P02 P03 P04 P05 P06 P11 P13 P14 P15; block 2: P07 P08 P09 P10 P12 P16 P17 P18 P19 P20; block 3: P21 to P30), the four arms mixed inside a block, so that a stop leaves whole blocks with every arm on the same sequences. The model account's allowance cannot be seen from here; if the run has to stop, the comparison is read on the blocks that are complete, and that number is stated with every result. The margins below belong to 30 sequences; with 20 the tie margin is 13 points and the spread mark .19, with 10 they are 18 points and .16, and with 10 sequences a test passes the limit only when all ten differences point the same way. U and U-first run the PLAIN request on the ten sequences of block 1, to count how often the agent opens and finishes the skill unasked; both stay outside the comparison.

Before this plan, version C was tried on six takes over private chord sets against thresholds fixed beforehand. It met three of four (line ends as the layout has them in 21 of 21 lines, against 8 of 19 for version B) and missed the fourth (notes outside the chord, mean .420 against a limit of .405, decided by one take, while two control cells that had not changed moved by more: .40 to .29 on that row, against .47 to .42 in the judged cells). Four cells cannot judge that row; thirty paired sequences can, so C is an arm here.

## Requests

PLAIN, U and U-first:

> Write a melody over these chords. 8 bars of 4/4 at T BPM in KEY. Chords: CHORDS. One line of melody only, no chords, bass or drums. Leave one free bar before bar 1 in the file; notes that start before bar 1 go in that bar. Save it as melody.mid.

CHORDS is the `chords_text` field of `progressions.json`: the chords with "one per bar", and "two where two are given" added where a bar has two. The 140 request files are hashed with this plan.

A, B and C: the same text with `$melody-book ` in front and, before the last sentence, "Use the kind KIND of the book with seed N." Kind and seed come from `progressions.json`, so the three arms draw the same three layouts for a sequence and no draw is the layout of the sequence's own song.

## What is measured

The file measured is `melody.mid` in the run's workspace, whether or not the reply attaches it.

**Broken takes.** No file; a file that cannot be read; fewer than 6 notes; a note that starts after bar 8; two notes with the same start time; a note that starts in the first two beats of the free bar (no layout starts that early, so bar 1 is in the wrong place). A broken take counts as a failure of its arm, with no second run. One exception: a run that the rig marks as cut off by the route (OpenClaw ends the turn with an error and no final reply) is run again, once, in a new container, whatever it had written by then; the cut-off run is kept and listed. Runs with a skill last longer than plain ones, so without this rule the connection would count against the skill arms more often.

**For every other take.** Every readable take of an arm is measured, also when the skill was never opened or its last step never ran; leaving such takes out would favour the skill arms.

1. Four relations: the share of moves that stay on the same pitch; the share of notes that start on a beat; the share of notes on the most used pitch; the share of notes in a straight run of three or more neighbouring scale steps. Moves are counted inside lines. A note is on a beat when it starts within a tenth of a beat of one. Two chord rows are reported beside them: the share of notes outside the chord, and the share of lines whose last note is outside it; "in the chord" means the root, third or fifth (for a sus chord, its three notes).
2. For each relation, the take's place among the songs of its kind, as a percentile, equal values counting half. Two numbers follow from it for an arm. **Shift**: how far the arm's mean place lies from 50%. Thirty songs drawn at random stay within about 10 points of 50% in 95 of 100 draws, so a shift under 10 points is what songs do. **Spread**: the mean distance of the takes from the middle song, |place − 50| / 100; songs drawn at random give .25, and a value under .20 means the takes are more alike than thirty songs would be. Spread is reported and decides nothing. (A first draft of this plan used the spread as the measure. It cannot see a whole arm drifting one way: takes that all sit at the 75th percentile have a spread of .25, the same as songs.)
3. Every other row of the relations table and all twenty cards, as rates beside the songs' rates, reported whole.
4. Copying. For A, B and C: the take's match with its layout's own song (share of that song's notes met in place on the half-beat grid and scale step, best shift) against the limit max(30%, min(p99, 50%)), where p99 is the 99th percentile of 1,000 random melodies written to that layout (`limits.json`). For all arms: the highest match with any other 8-bar stretch of the three corpora (leaving out the song the chords come from and, for A, B and C, the layout's song), reported and stopping nothing; and the match with the song the chords come from, in its own column. The layout is the one the reply names in its closing lines; where a reply names none, it is taken from the run's own record of the draw and marked as such. Layout n114 has a p99 above 50%; if it is chosen, the result reads "cannot decide" and is counted apart, outside the takes over the limit. Beside each count of takes over the limit stands how it reads with the lower of `limits.json` and a p99 computed with that sequence's own chords.
5. Odd in many ways at once: for 32 rows of the relations table, whether the take falls outside the band that holds 98 of 100 songs of its kind, and whether it has more such rows than 95 of 100 songs have (4% of the songs do). Reported for every arm; no arm is told about it.
6. For A, B, C, U and U-first, from the transcripts: whether the skill was opened, items of the plan found in the final file, the number of checks, whether the reply names kind, seed and layout, whether the audio is attached, seconds.

When fewer than 80% of a take's notes have a chord under them, the chord rows are counted over the notes that do, and the means are given with and without such takes.

Measured by `measure_eval.py`, sha256 649e5d28e64629eb2fb502607fe3d66c28f7a922fd177f89d6428f51e974c0e3, written and tried on stand-in files before any take existed. It reads `relations.py`, `bands.py`, `small.json`, `cut.json` and `limits.json`; their hashes stand in the hash record beside this plan's.

## Tests

Sign-flip tests on the difference in place within a sequence, two-sided, 20,000 flips, or every possible flip when there are 14 sequences or fewer: A against PLAIN, B against PLAIN, C against PLAIN, B against A and C against B on the four relations (20 tests), and C against B on the two chord rows (2 tests). The limit is .05 / 22 = .0023. The mean places say which arm is nearer to 50%. A test uses the sequences that have a value in both arms, and that number is reported.

## What a gain can show

- Printed in the layouts of B and C: for each line how often it stays on a pitch, and for the section the notes between beats and the share of the most used pitch. Printed in C's layouts only: whether each line ends in the chord. Printed in the cards of B and C: the songs' mean for the same pitch again, for notes on a beat and for straight runs, how many songs give their most used pitch a quarter of the notes, and the rate of repeated rhythms with the same pitches. So B and C print all four relations in their cards and three of them in each layout as well.
- A's layouts print none of the four relations. A's twelve cards touch one of them in part ("Same pitch twice at the start" gives how many songs open most lines that way) and print no share for the others; two of them describe a line that steps into a last note inside the chord. The layouts of every skill arm say bar by bar which bars come back with the same pitches.
- The share of notes outside the chord is printed nowhere in any arm; one card of B and C mentions such notes without a share.

So a gain on a printed relation shows that the agent follows what the skill gives it. It does not show that the melody sounds better: no listener takes part in this comparison.

**Known risk, named beforehand.** In an earlier round on three chord sets kept outside this repository, the note figures were met and the same agent's notes moved away from the chords: more notes outside the chord and more lines ending outside it. Both rows are reported for every arm.

**Limits.** The card thresholds were set after looking at 35 plain takes of this model; the PLAIN arm is new data for them. One model, one run per cell, 30 sequences from two corpora of Western and Chinese pop. The bands of point 5 were chosen after the means of earlier takes had been seen.

## Which version ships

An arm is closer than another on a relation when its shift is smaller by at least 10 points; anything less is a tie. When both arms are within 10 points of 50%, it is a tie as well. (With 20 or 10 sequences, 13 or 18 points in both places.) The difference between two equal arms over 30 sequences has a standard error of about 7 to 8 points, so a gap of one point says nothing and one of 10 still comes up by chance now and then; a real gain smaller than the margin leaves the older version in place. A is the starting point.

B replaces A when all three hold:

1. B is closer on at least two of the four relations and A is closer on none;
2. B has no more takes over the copy limit than A;
3. B's failures exceed A's by two at most. A failure is a broken take, or a run whose last `finish` did not end in FINISHED; NO CHECKS LEFT counts as not finished.

C replaces B when all four hold:

1. C is closer on the share of notes outside the chord, and closer or tied on line ends outside the chord; a tie on notes outside the chord leaves B;
2. on none of the four relations is C's shift more than 5 points larger than B's, unless C's own shift is within the tie margin;
3. C has no more takes over the copy limit than B;
4. C's failures exceed B's by two at most.

If B fails against A, C is judged against A by the same four conditions. No test of C against A is among the 22, and that comparison is reported as untested.

These rules go by means with no significance test, so the choice between versions can rest on noise; the tests above say how firm each difference is.

## Credits

Rolling Stone corpus v2.1, Trevor de Clercq and David Temperley, CC BY 4.0. POP909 (Wang et al. 2020) with POP909-CL chords (Yao et al.), MIT. Cantopop corpus (Lee), CC BY 4.0.
