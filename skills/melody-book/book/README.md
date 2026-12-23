# The book

What 8-bar sung sections of 561 songs do, and at which place, beside what the agent writes when it is given only chords, tempo and key. Python 3, standard library only.

    python3 book.py kinds
    python3 book.py cards --kind rs200/verse
    python3 book.py plan --kind cantopop --n 3 --seed 1
    python3 book.py check melody.mid --plan ID --key C --chords "F | G | Am Em | C"

`check` says found or not found for each card and each item of a plan. It gives no score. When a melody starts before bar 1, leave a free bar at the start of the file and add `--bar1 4`.

## Files

- `book.py`: the commands, and the test behind each card.
- `cards.json`: 12 cards with their rates in each kind of song.
- `plans.json`: 627 layouts, one per song and section.
- `kinds.json`: the kinds, with the number of songs in each.
- `SHA256SUMS`: hashes of the files above.

## How the numbers were made

- One sung section of 8 bars of 4 beats per song: 99 songs from RS200, 403 from POP909, 59 from the Cantopop corpus. Songs in 12/8 are left out. In 30 Cantopop songs written in 2/4, two written bars count as one.
- RS200 has no note lengths, so a stop is measured from one note start to the next in every corpus. Checked against the phrase marks in the Cantopop corpus: 85% of the stops stand at a mark, and 47% of the marks have a stop.
- The agent's side is 35 melodies over three chord sequences.
- p values are not corrected for the number of comparisons, except in "Gap to the stock agent", where p must be under .05/12.
- Nothing in the cards has been judged by ear.

## What a plan leaves out, and how that was tested

A plan names no song. It has no pitches, no intervals in order, no words and no note counts. Line starts are given to the half beat, last notes to the beat.

Test: for 90 plans, 60 melodies each were written at random so that they agree with the plan. They were then compared with the song the plan came from and with other songs of the same corpus. Values are medians over the plans; the highest is in brackets.

- Notes met in place and scale step: 15% with the plan's own song (26%), 12% with other songs (17%).
- Places met, pitch ignored, on a half-beat grid: 73% with its own song (85%), 54% with other songs (68%).

An earlier version also gave the number of notes in each bar. It met 90% of the places, so the counts were taken out.

## Four figures about the whole section

- Runs: how many moves from note to note in ten are part of a run of three or more moves the same way. A repeated pitch counts as a move and ends a run, while a run goes on over a line break.
- Turns: how many changes of pitch in ten turn back, repeated pitches skipped.
- Repeats, new in this version: how many moves from note to note in ten stay on the same pitch.
- Beats, new in this version: how many notes in ten start on one of the four beats of a bar.

A figure is left out where the section has too few moves to count (under 8): runs and repeats in 1 of the 627 layouts, turns in 6.

Each pair was added after thirty melodies had been written, to thirty chord sequences, with the version before it. Averages; for the songs, each chord sequence brings the mean of its own kind of song, and all thirty count alike.

| | Songs | Places alone | Places, runs and turns |
|---|---|---|---|
| Moves in runs of three or more | 19% | 42% | 22% |
| Changes of pitch that turn back | 57% | 48% | 57% |
| Moves that stay on the same pitch | 25% | 7% | 10% |
| Notes that start on a beat | 45% | 56% | 56% |

`check` prints what the melody has. An item is found when it is within 1 in 10 or within one note.

## How much of its song a plan gives away

Melodies were written at random to agree with a plan, 100 or 200 for each of 40 plans per row, and compared with the plan's own song. The match is the share of the song's notes met in place (half-beat grid) and scale step, after the best single shift. "With chords" means that the pitches were weighed by the chords the way the songs weigh them; "without" ignores the chords.

| Kind | Plan | Median | 95th percentile | 99th percentile | Melodies over 30% |
|---|---|---|---|---|---|
| `rs200/chorus` | places, without | 18% | 32% | 50% | 7.5% |
| `rs200/chorus` | places, with chords | 18% | 32% | 50% | 7.1% |
| `rs200/chorus` | places and the four figures, without | 19% | 35% | 50% | 8.8% |
| `rs200/chorus` | places and the four figures, with chords | 18% | 36% | 50% | 9.2% |
| `pop909/fast` | places, without | 16% | 27% | 35% | 2.0% |
| `pop909/fast` | places, with chords | 16% | 27% | 35% | 2.2% |
| `pop909/fast` | places and the four figures, without | 16% | 28% | 36% | 2.5% |
| `pop909/fast` | places and the four figures, with chords | 16% | 27% | 33% | 2.2% |
| `cantopop` | places, without | 15% | 25% | 31% | 1.1% |
| `cantopop` | places, with chords | 15% | 26% | 32% | 1.5% |
| `cantopop` | places and the four figures, without | 15% | 25% | 32% | 1.3% |
| `cantopop` | places and the four figures, with chords | 15% | 25% | 31% | 1.1% |

- Of the random melodies, 93% have the run figure within the limits of `check`, 90% the turns, 96% the repeats and 82% the notes on a beat. The rows with the figures are a little low for that reason.
- The match depends on the number of notes in the song, so each layout has a limit of its own.

## Credits

- Rolling Stone corpus v2.1, Trevor de Clercq and David Temperley, CC BY 4.0, https://rockcorpus.midside.com/
- A Corpus of Cantonese Popular Music, 2000-2020, Jason Yin Hei Lee, CC BY 4.0, https://github.com/jasonleeubc/Cantopop-corpus
- POP909 (Wang et al. 2020), section labels by Dai et al., chords from POP909-CL (Yao et al.), MIT, https://github.com/AndyWeasley2004/POP909-CL-Dataset

The figures here were measured from these corpora. The songs belong to their owners; no notes or words of any song are in this folder.
