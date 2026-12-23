# The book

What 8-bar sung sections of 561 songs do, and at which place, beside what the agent writes when it is given only chords, tempo and key. Python 3, standard library only.

    python3 book.py kinds
    python3 book.py cards --kind rs200/verse
    python3 book.py plan --kind cantopop --n 3 --seed 1
    python3 book.py check melody.mid --plan ID --key C --chords "F | G | Am Em | C"

`check` says found or not found for each card and each item of a plan. It gives no score. When a melody starts before bar 1, leave a free bar at the start of the file and add `--bar1 4`.

## Files

- `book.py`: the commands, and the test behind each card.
- `cards.json`: 20 cards, 12 about lines and bars and 8 about notes, with their rates in each kind of song.
- `plans.json`: 627 layouts, one per song and section.
- `kinds.json`: the kinds, with the number of songs in each.
- `SHA256SUMS`: hashes of the files above.

## How the numbers were made

- One sung section of 8 bars of 4 beats per song: 99 songs from RS200, 403 from POP909, 59 from the Cantopop corpus. Songs in 12/8 are left out. In 30 Cantopop songs written in 2/4, two written bars count as one.
- RS200 has no note lengths, so a stop is measured from one note start to the next in every corpus. Checked against the phrase marks in the Cantopop corpus: 85% of the stops stand at a mark, and 47% of the marks have a stop.
- The agent's side is 35 melodies over three chord sequences.
- p values are not corrected for the number of comparisons, except in "Gap to the stock agent", where p must be under .05/12 for the first twelve cards and .05/20 for the note cards.
- The note cards were chosen from 12 that were counted; the thresholds were set after the agent's melodies had been counted. They say how much, and the place in the section is left open: with the bars in another order the rates stay close.
- A note counts as inside the chord when it belongs to the triad. Moves are counted inside lines only.
- Nothing in the cards has been judged by ear.

## What a plan says, and what it leaves out

- Places: where each line starts (to the half beat) and ends (to the beat), which bars come back, where the highest note falls and how it is reached, how full the last bar is.
- Notes: for each line how often it stays on a pitch (never, under a third of its moves, a third or more); for the section how many notes in ten fall between two beats and how many belong to the most used pitch.
- Moves, new in this version: of the changes of pitch inside lines, how many in ten go one scale step and how many go a fourth or more; of the notes outside the chord that move to another pitch, how many in ten go one scale step.
- Left out: the song's name, pitches, intervals in order, words, note counts.

The three note figures were taken because the agent's own melodies lie furthest from the songs there. Jumps per line, the number of different pitches and whether a line ends in the chord were tried too. On `rs200/chorus` the first two give more of the song away than any of the three, for a smaller gap, and the gap at line ends was small.

A scale step is counted in the major scale of the key signature. A share is left out where the section has fewer than 8 changes of pitch (14 of the 627 layouts) or fewer than 4 notes outside the chord that move on (26 layouts); the 77 Cantopop layouts have no chords and so never have the third figure. The three were added after twenty melodies written with the note figures: of their changes of pitch 34% went one step and 29% a fourth or more, against 60% and 14% in the songs, and 48% of their notes outside the chord that moved on went one step, against 72%. `check` tests them when `--key` is given, the third also needs `--chords`; an item is found when it is within 1 in 10 or within one note, and `check` prints what the melody has.

## How much of its song a plan gives away

Melodies were written at random to agree with a plan, 100 or 200 for each of 40 plans per row, and compared with the plan's own song. The match is the share of the song's notes met in place (half-beat grid) and scale step, after the best single shift. "With chords" means that the pitches were weighed by the chords the way the songs weigh them; "without" ignores the chords.

| Kind | Plan | Median | 95th percentile | 99th percentile | Melodies over 30% |
|---|---|---|---|---|---|
| `rs200/chorus` | places, without | 18% | 32% | 50% | 7.5% |
| `rs200/chorus` | places, with chords | 18% | 32% | 50% | 7.1% |
| `rs200/chorus` | places and notes, without | 20% | 36% | 50% | 10.6% |
| `rs200/chorus` | places and notes, with chords | 20% | 36% | 50% | 10.2% |
| `rs200/chorus` | places, notes and moves, without | 21% | 37% | 50% | 13.0% |
| `rs200/chorus` | places, notes and moves, with chords | 21% | 38% | 50% | 13.7% |
| `pop909/fast` | places, without | 16% | 27% | 35% | 2.0% |
| `pop909/fast` | places, with chords | 16% | 27% | 35% | 2.2% |
| `pop909/fast` | places and notes, without | 17% | 28% | 36% | 2.8% |
| `pop909/fast` | places and notes, with chords | 17% | 28% | 36% | 3.0% |
| `pop909/fast` | places, notes and moves, without | 18% | 29% | 36% | 3.9% |
| `pop909/fast` | places, notes and moves, with chords | 18% | 29% | 36% | 4.1% |
| `cantopop` | places, without | 15% | 25% | 31% | 1.1% |
| `cantopop` | places, with chords | 15% | 26% | 32% | 1.5% |
| `cantopop` | places and notes, without | 16% | 27% | 35% | 2.6% |
| `cantopop` | places and notes, with chords | 16% | 26% | 35% | 2.4% |
| `cantopop` | places, notes and moves, without | 16% | 28% | 38% | 3.1% |
| `cantopop` | places, notes and moves, with chords | 16% | 28% | 36% | 3.0% |

- The random melodies keep the per-line figure in 93 to 96% of lines and the two section figures in 64 to 100% of melodies, lowest for the notes between beats on `rs200/chorus`. The rows for places and notes are a little low for that reason.
- Weighing by the chords changes little. The three note figures add up to 3 points to the share over 30%.
- The rows with moves show what this kit prints. Without chords the third move figure plays no part.
- The match depends on the number of notes in the song. For `rs200/chorus` with places alone, 49% of random melodies pass 30% on songs with under 16 notes, 19% on 16 to 23 notes, 5% on 24 to 31 and 3% on longer ones.
- So a melody that passes 30% on a short song may have met it by chance, and one limit for all plans is wrong.

## Credits

- Rolling Stone corpus v2.1, Trevor de Clercq and David Temperley, CC BY 4.0, https://rockcorpus.midside.com/
- A Corpus of Cantonese Popular Music, 2000-2020, Jason Yin Hei Lee, CC BY 4.0, https://github.com/jasonleeubc/Cantopop-corpus
- POP909 (Wang et al. 2020), section labels by Dai et al., chords from POP909-CL (Yao et al.), MIT, https://github.com/AndyWeasley2004/POP909-CL-Dataset

The figures here were measured from these corpora. The songs belong to their owners; no notes or words of any song are in this folder.
