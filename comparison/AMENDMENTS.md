# What was added to the plan, and when

`thirty/PLAN.md` was fixed before the first run. Everything below came later. Each entry gives the time on our server's clock (KST, 2026-12-24), what had been measured by then, and what was added. The times are from our own log; the working files behind them are private.

**Words used here.** The book has versions A, B, C and D, run from the tags `book-a` to `book-d`. A final is a version with the last changes to the commands, run from a tag `final-…`; the one that ships is the repository's skill folder. A row is one thing that is counted, such as the share of notes on a beat. A melody's place on a row is its percentile among the songs of its kind; a version's shift is the distance of its mean place from 50%, in points. Nearer and further mean a shift smaller or larger by a margin: 18 points on 10 sequences, 13 on 20, 10 on 30 (PLAN.md). Two shifts that both lie within the margin are a tie. Unfinished: the last check still had an item of the layout missing. After a sixth check the melody and the audio exist all the same.

| time | measured by then | added |
|---|---|---|
| 01:52 | no melody over the 30 sequences | the plan, the file `thirty/PLAN.md` |
| 02:17 | the first 10 sequences (P01 to P06, P11, P13 to P15) | a guard on three rows |
| 02:36 | 20 sequences | version D and how it is judged |
| 02:42 | all 120 runs | a final round on the commit that ships; five tests |
| 03:04 | the 120 runs; one version-A melody seen as moving notes | the one-way row, which a final has to improve; finals of A, B and D |
| 03:15 | twelve final runs started, none ended | `final-w` |
| 03:20 | version D; no final | `final-m` |
| 03:22 | the same | nine tests in place of seven |

## The guard (02:17)

By the plan's own rule neither B nor C replaced A. The plan let B in only if A was closer on none of the four relations. A was closer on one, straight runs of neighbouring steps: shift 3 against 16. The plan asked of C to be closer than A on notes outside the chord, and the two tied: 7 against 3. Both had 4 unfinished runs against 1, where two more were allowed.

The guard was added before that was known, after the first 10 sequences showed B and C further from the songs than A on three rows that no version printed then: leaps of a fourth or more among changes of pitch (H1), one-step moves among changes of pitch (H2), and notes outside the chord that go on by one step, among those that change the step (H3b). Rule: B or C replaces A only if it is further than A on at most one of the three, on the other 20 sequences. It blocked both as well: B's shift was larger by 16 points on H1 and 15 on H2, C's by 17 on H1 and 14 on H3b. D, `final-n` and `final-m` print these three figures.

## Version D (02:36)

D is B plus those three figures for each layout. Rule, fixed before any agent wrote with it: D replaces A when it is nearer on three or more of seven rows (the plan's four relations, H1, H2, H3b), further on at most one of nine (these and the two chord rows), has no more melodies over the copy limit, at most two more unfinished runs, and is further on at most four of 19 rows that no version printed. Result: A stood. D was further on two of the nine and left 15 of 30 runs unfinished against 1.

| shift in points | A | D | D is |
|---|---|---|---|
| same pitch again | 38 | 5 | nearer |
| notes on a beat | 20 | 4 | nearer |
| most used pitch | 17 | 4 | nearer |
| straight runs of neighbouring steps | 3 | 7 | tied |
| H1, leaps of a fourth or more | 0 | 2 | tied |
| H2, one-step moves | 17 | 5 | nearer |
| H3b, outside notes that go on by a step | 14 | 7 | tied |
| notes outside the chord | 3 | 14 | further |
| line ends outside the chord | 3 | 13 | further |

It was further on none of the 19 rows and nearer on five. Neither version had a melody over the copy limit.

Ten more runs of A went in between D's, on the first ten sequences. On the nine rows above, none differed from A's first runs by 18 points. The one-way row (below) is a tenth: its shift was 22 in A's first runs and 40 in the repeats (means 37% and 53%, paired p .20). With ten sequences that row moved by 18 points between two sets of the same version.

## The final round (02:42, changed 03:04 to 03:22)

Three changes to the commands came out of the 120 runs: a message that says how much of a returning bar is shared, a draw that passes over two layouts with an empty half, and a step that shows an agent what the user said about earlier melodies. So the commit that ships was itself run on the 30 sequences. Fixed at 02:42: five tests of `final-a` against the agent without the skill, on the four relations and on notes outside the chord, at .05/5; ten runs with `final-a` installed and not named in the request, which decide nothing; and if `final-a` missed the floor below and no other final qualified, `book-a` with the other two changes would ship, stated as not run.

Then one more row, after one version-A melody had been seen as moving notes. <!-- PENDING: what was seen, in the entrant's words --> We counted the share of moves from note to note that lie in a stretch of three or more moves in one direction, of any size: songs 19%, the agent without the skill 62%, A 42%, B 14%, C 15% (means; `places.py` prints them). The plan's row for runs counts neighbouring scale steps only and had A in the middle of the songs. The one-way row was made after the 120 melodies existed; the final round is its first test on new ones.

Finals, each run once on each of the 30 sequences:

- `final-a`: A's book.
- `final-b`: B's book.
- `final-n`: D's book.
- `final-w`: A's book plus two figures for each layout, the one-way share and the share of changes of pitch that turn back.
- `final-m`: `final-n`, with the third of D's figures (H3b) shown and no longer counted as missing. It was made after D's unfinished runs were read: seven of the 15 missed only that figure. That makes the floor below an easier test for it than for the others.

The rule. Points 1 to 3 were fixed at 03:04, before any final run started:

1. Floor for every final: at most 3 unfinished or unreadable runs in 30, and no melody over the copy limit.
2. The entrant's judgement by ear on blinded clips, if given by 12:00, chooses among the finals that meet the floor. <!-- PENDING: whether it was given, and what it chose -->
3. Otherwise a final replaces `final-a` when it is nearer to the songs on the one-way row, its own shift there is at most 15, it is further on at most 5 of nine other rows (the plan's four relations, the two chord rows, H1, H2, H3b), and further on at most 4 of the 19 rows. `final-w` prints a figure close to one of the 19 (turns).
4. Among several: the one further on the fewest of the nine, then the smaller mean shift over the one-way row and the nine, then `final-m`, then `final-n`. (`final-m` entered this line at 03:20.)
5. Tests on the one-way row: each final against the agent without the skill, and each other final against `final-a`. Seven tests at .05/7 at 03:04; nine at .05/9 since 03:22, with five finals. They have no part in the choice.

The numbers 15 and 5 in point 3 were chosen after A, B and C had been measured. Our own draws from those melodies, which a reader cannot rerun from this repository: a final that is A again replaces `final-a` in 0.2% of cases; one like B in 88% before the floor and in about 37% with it, at B's 4 unfinished runs in 30.

`python3 comparison/rule.py comparison/finals` prints this rule's result from the files.

## Result

| | `final-a` | `final-b` | `final-n` | `final-w` | `final-m` |
|---|---|---|---|---|---|
| unfinished runs, at most 3 | 1 | 4 | 6 | 1 | 4 |
| melodies over the copy limit, none | 0 | 0 | 0 | 0 | 0 |
| shift on the one-way row, at most 15 | 23.9 | 11.8 | 5.0 | 4.2 | 5.9 |
| nearer than `final-a` there | - | yes | yes | yes | yes |
| further than `final-a` on the nine, at most 5 | - | 1 | 2 | 0 | 2 |
| further than `final-a` on the 19, at most 4 | - | 1 | 2 | 1 | 0 |
| mean shift over the one-way row and the nine | 15.7 | 11.8 | 5.1 | 13.9 | 7.8 |
| replaces `final-a` | - | no | no | yes | no |

`final-w` ships by point 3; it is the only one that meets every condition. It is further than `final-a` on one row of the 19, the share of notes on the first step of the major scale of the key signature (shift 15 against 4), and further from the songs than the agent without the skill on none of the 29. `final-n` and `final-m` are nearer to the songs over the ten rows and missed the floor.

Tests on the one-way row, limit .0056: every final differs from the agent without the skill (p at most .0003). Against `final-a`, `final-b` and `final-n` differ (p at most .0003), `final-m` does not (p .026), and `final-w` sits at the limit: 20 points on 30 sequences, p .0055 when every combination of signs is counted, .0050 in the program fixed before the runs, which draws 20,000 of them. `final-a` against the agent without the skill, limit .01: different on repeated pitches, notes on a beat and notes outside the chord; not on the most used pitch (p .058) or straight runs (p .33).
