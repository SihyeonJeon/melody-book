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

## Two figures about direction

New in this version. For the whole section a plan says how many moves from note to note in ten are part of a run of three or more moves the same way, and how many changes of pitch in ten turn back. A repeated pitch counts as a move and ends a run, while a run goes on over a line break. A figure is left out where the section has too few moves to count (under 8): the first in 1 of the 627 layouts, the second in 6.

They were added after thirty melodies had been written with the earlier layouts, to thirty chord sequences. On average 42% of their moves were part of such a run, against 20% in the songs of the same kinds, and 48% of their changes of pitch turned back, against 56%. They stayed on the same pitch in 7% of their moves, the songs in 24%. A plan leaves repeats unprinted: a melody that turns as often as the songs do and never repeats a pitch would still have about 41% of its moves in runs, if each move were drawn alike, and with the songs' share of repeats it would have 20%.

`check` prints what the melody has. An item is found when it is within 1 in 10 or within one note.

## How much of its song a plan gives away

Melodies were written at random to agree with a plan, 100 or 200 for each of 40 plans per row, and compared with the plan's own song. The match is the share of the song's notes met in place (half-beat grid) and scale step, after the best single shift. "With chords" means that the pitches were weighed by the chords the way the songs weigh them; "without" ignores the chords.

| Kind | Plan | Median | 95th percentile | 99th percentile | Melodies over 30% |
|---|---|---|---|---|---|
| `rs200/chorus` | places, without | 18% | 32% | 50% | 7.5% |
| `rs200/chorus` | places, with chords | 18% | 32% | 50% | 7.1% |
| `rs200/chorus` | places and direction, without | 19% | 34% | 50% | 8.7% |
| `rs200/chorus` | places and direction, with chords | 19% | 35% | 50% | 8.7% |
| `pop909/fast` | places, without | 16% | 27% | 35% | 2.0% |
| `pop909/fast` | places, with chords | 16% | 27% | 35% | 2.2% |
| `pop909/fast` | places and direction, without | 16% | 27% | 35% | 2.4% |
| `pop909/fast` | places and direction, with chords | 16% | 27% | 33% | 1.8% |
| `cantopop` | places, without | 15% | 25% | 31% | 1.1% |
| `cantopop` | places, with chords | 15% | 26% | 32% | 1.5% |
| `cantopop` | places and direction, without | 15% | 25% | 32% | 1.3% |
| `cantopop` | places and direction, with chords | 15% | 25% | 32% | 1.6% |

- 97% of the random melodies have the first figure within the limits of `check`, and 94% the second.
- The match depends on the number of notes in the song, so each layout has a limit of its own.

## Credits

- Rolling Stone corpus v2.1, Trevor de Clercq and David Temperley, CC BY 4.0, https://rockcorpus.midside.com/
- A Corpus of Cantonese Popular Music, 2000-2020, Jason Yin Hei Lee, CC BY 4.0, https://github.com/jasonleeubc/Cantopop-corpus
- POP909 (Wang et al. 2020), section labels by Dai et al., chords from POP909-CL (Yao et al.), MIT, https://github.com/AndyWeasley2004/POP909-CL-Dataset

The figures here were measured from these corpora. The songs belong to their owners; no notes or words of any song are in this folder.
