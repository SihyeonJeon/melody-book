# Melody book

An OpenClaw skill that gives an agent a reference book for writing melodies. You send chords, a key and a tempo. The agent reads what 8-bar sung sections of 561 known songs do, draws three layouts taken from those songs, writes a melody to one of them as a MIDI file, has a script check the file, and answers with audio you can play.

A layout says where the lines of a sung section start and stop, which bars come back, where the highest note falls and how it is reached. For the whole section it also says how many moves from note to note in ten are part of a run of three or more the same way, and how many changes of pitch in ten turn back. It has no pitches and names no song.

```text
rs200-n144
  verse, 8 bars of 4. Rolling Stone's 500 greatest songs, 2004.
  line 1: starts at beat 4 of the bar before bar 1, last note at bar 2 beat 1
  line 2: starts at bar 2 beat 4, last note at bar 4 beat 1
  line 3: starts at bar 4 beat 4, last note at bar 6 beat 1
  line 4: starts at bar 6 beat 3, last note at bar 6 beat 4
  bar 4 brings back bar 2: places and pitches
  bar 5 brings back bar 3: places and pitches
  highest note: first at bar 2 beat 1, reached by a smaller move up, sung 4 times
  last bar: no note
  at most 1 in 20 moves from note to note are part of a run of three or more moves the same way, all up or all down; a repeated pitch or a turn ends a run
  about 4 in 10 changes of pitch turn back, up after down or down after up, repeated pitches skipped
```

## Who judges what

| Step | Done by |
|---|---|
| Choosing a kind of song and one of three layouts, writing the notes | the agent |
| Drawing the layouts | `take.py draw` picks a seed by chance; a kind and a seed always draw the same three. Two of the 627 layouts leave bars 1 to 4 or bars 5 to 8 empty; a draw passes over them and takes the next |
| Saying whether the file has the lines, returns and highest note of its layout | `book.py check`, which reads the MIDI file. No model is asked |
| Instruments, level and mix | `render.py`, fixed |
| The last lines of the reply: kind, seed, layout and what is missing; the copy check; the MIDI file and the audio | `take.py finish` writes them from the files; the agent sends them |
| Which of your earlier remarks the melody follows, and how | the agent says so in the reply. Nothing checks it |
| Whether the melody comes too near the song its layout was taken from | the copy check in `take.py finish`, once you have fetched the songs (below) |
| Whether the melody is any good | you |

The agent is given six versions. After the sixth, the audio is made even if items are missing, and the reply names them. In the comparison below, one of the 30 runs with this version ended that way: a returning bar was missing, and the reply said so. All 30 replies came with the MIDI file, the MP3 and the four closing lines. Over all the versions tried there, 317 of 320 runs that named the skill sent audio, one of them a WAV file it had made itself. The other three had stopped while the command said `NOT FINISHED`, before the sixth check of their last layout. One of those, with `book-d`, had used up six checks on a first layout, each time over the copy limit. `checks.jsonl` beside each melody keeps one line per version with the hash of the file. The agent is told not to grade its own melody.

## What it keeps between sessions

What you say about a melody goes into `melody-book/verdicts.jsonl` in the agent's workspace: the date, the take, the kind, seed and layout, and your words as you wrote them. When you ask for a change, `take.py finish` refuses the new version until it is given your words, and writes them down itself. `take.py draw` prints your words below the next three layouts and tells the agent to choose by them, and `take.py finish` refuses the next melody until the agent has said which of them it followed and how. That line goes into the reply, so you can hold it against what you hear; no script checks that it is true. OpenClaw starts each session with what is saved on disk, and a reinstall overwrites the skill's own folder, so the file sits beside `skills/`. You can read it, edit it or delete it.

If your agent runs in an OpenClaw sandbox with `workspaceAccess` at `none`, the default there, the file is in the sandbox's workspace and not in the one on your machine. OpenClaw's sandbox settings also list pruning after 24 idle hours or 7 days. What happens to the file then is untested.

## Install

You need [OpenClaw](https://docs.openclaw.ai) with a model set up, `python3`, and [uv](https://docs.astral.sh/uv/). Clone first, then install the folder that holds `SKILL.md`:

```bash
git clone https://github.com/SihyeonJeon/melody-book
cd melody-book
openclaw skills install ./skills/melody-book
openclaw skills info melody-book
```

The last command should say `✓ Ready` with `✓ python3, ✓ uv`. If it says `✗ uv` although uv is installed, uv is in a folder the OpenClaw Gateway has no PATH entry for. This happens on Linux with uv's own installer, which uses `~/.local/bin`; a link in `/usr/local/bin` solves it. The first run downloads mido, numpy and soundfile from PyPI.

Then ask, in any chat with your agent:

> Write a melody over Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C in F major at 101 BPM, 8 bars, and send me the audio.

The book covers 8-bar sections in 4/4.

### If the agent answers without the skill

OpenClaw gives the model a list of installed skills. For an agent that has the tool `skills_read`, that list holds names only; the model reaches descriptions and instructions through `skills_search` (OpenClaw's documentation: `concepts/system-prompt.md`, "Skills", and `tools/skills.md`). The name therefore decides a lot. We installed this folder under three names in OpenClaw 2026.12.18 with `openai/gpt-5.6-terra` and sent a fresh agent one plain request for a melody each time:

| Name | Agents | Opened the skill |
|---|---|---|
| `topliner` | 2 | 0 |
| `melody-writer` | 4 | 3 |
| `melody-book` | 1 | 1 |
| `topliner`, with `$topliner` at the start of the message | 2 | 2 |

Two of the four `melody-writer` requests did not ask for a file; the agent that passed the skill by was one of those two. None of these agents called `skills_search`. A small test skill named `melody-book`, with other contents, was opened by four of four.

To choose the skill yourself, start the message with `$melody-book` or with `/skill melody-book` and write the request after it. OpenClaw documents the second form as always working (`tools/slash-commands.md`, "Skill commands").

## The copy check

A layout comes from one song, so a melody written to it can end up near that song. The check measures how near. A note of the song counts as met when the melody has a note at the same half beat and on the same scale step, after the best single shift of all steps up or down; the match is the share of the song's notes that are met.

This repository holds no notes, so the check needs the three public corpora. This command fetches them (17 MB) from their owners, at fixed versions with fixed hashes, and keeps them in `~/.local/share/melody-book`, outside the agent's workspace. In the cloned folder:

```bash
uv run --no-project --script skills/melody-book/songs.py get
```

From then on `take.py finish` runs the check. Over the limit it makes no audio, names the bars that hold the shared notes, and the agent writes them anew. The limit for a layout is 30%, or the match that 99 in 100 random melodies written to that layout stayed at, whichever is higher, and never more than 50%. `limits.json` has the figure for each layout, from 1,000 random melodies each. For 8 of the 627 layouts it is above 50%, because the song's section has few notes; there a melody written by chance is refused more often than one time in 100.

Each of the 627 layouts refuses its own song: `rebuild/rebuild.py` gives the check the song's own notes and prints `layouts that refuse their own song: 627 of 627`, and a test in `tests/test_songs.py` asks for the same. Both need the fetched songs.

Without the songs, the reply says that the check was not run. With them, a pass is no proof that nothing was borrowed: the check knows one song per layout, and looks at places and scale steps only. An agent in an OpenClaw sandbox cannot reach the folder unless you mount it; `MELODY_BOOK_SONGS` names another place.

## Try the parts without an agent

```bash
B=skills/melody-book
cp comparison/finals/takes/final-w-P05.mid melody.mid        # one of the melodies of the comparison
python3 $B/book/book.py kinds
python3 $B/book/book.py cards --kind rs200/verse
python3 $B/book/book.py plan --kind rs200 --n 3 --seed 5
python3 $B/book/book.py check melody.mid --plan rs200-n144 --key F --chords "Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C" --bar1 4
uv run --no-project --script $B/take.py draw --kind rs200
uv run --no-project --script $B/render.py melody.mid melody.mp3 --chords "Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C" --bar1 4
python3 rebuild/rebuild.py        # measures the book again from the fetched songs and compares it with the shipped files
./check.sh        # every test
```

One test is skipped: it looks for song titles in the files and needs a private list of them, `SONG_NAMES`. Without the fetched songs, or in a copy without the git tags, the tests that need those are skipped too.

## The gap the book is built on

Without the skill, `openai/gpt-5.6-terra` in OpenClaw 2026.12.18 (thinking medium) wrote 36 melodies from chords, tempo and key alone, twelve over each of three chord sequences. One file could not be read. The table sets the other 35 beside one sung section per song from three corpora. The agent's column is from runs on private chord progressions; not reproducible from this repository.

| Share that shows it | Rolling Stone corpus, 99 songs | POP909, 403 songs | Cantopop corpus, 59 songs | Agent, 35 melodies |
|---|---|---|---|---|
| A line stops and a new one starts at the middle | 66% | 83% | 76% | 14% |
| The last bar is left open | 51% | 73% | 59% | 0% |
| The melody starts before bar 1 | 35% | 35% | 49% | 0% |
| Most lines start inside the bar | 53% | 30% | 34% | 3% |
| Most lines open with the same pitch twice | 39% | 34% | 31% | 0% |
| Bars 5 to 8 copy the rhythm of bars 1 to 4 with other pitches | 8% | 24% | 25% | 83% |
| Bar 4 ends away from the keynote, bar 8 on it | 20% | 35% | 22% | 83% |

The book has twelve such cards; these are seven. `book.py cards` prints all of them with their definitions, the rate in each kind of song, and the rate after the same bars are shuffled. Two cards show no gap to the agent in any corpus, and one shows it in the Rolling Stone corpus only.

The plain side of the comparison below is the public counterpart of that column: its files are in the repository.

`rebuild/rebuild.py` measures the songs' side again from the fetched corpora. Here it gave all 627 layouts, the number of songs in all 17 kinds and all 192 card rates as they are in the shipped files. A [clean install](comparison/clean-install.md) in a fresh container gave the same numbers. The script leaves out the agent's column and the sentences about shuffled bars and differences between kinds.

## With the skill and without it

30 chord sequences were drawn by seed from the chord annotations of the Rolling Stone corpus and POP909, before any melody over them was written. `openai/gpt-5.6-terra` in OpenClaw 2026.12.18 (thinking medium) wrote one melody over each without the skill, and one over each with every version of it that was tried. The version in this repository ran from the tag `final-w`; its skill folder is unchanged since.

Every request gave the chords, the key and the tempo and asked for one line of melody, saved as `melody.mid`; none asked for audio. That was the whole request without the skill. With the skill named, it began with `$melody-book` and also said "Use the kind KIND of the book with seed N". So the agent chose neither kind nor seed there: they were fixed with the chords, and the draw gave it three layouts to choose from.

Each cell has the mean of the melodies and, in brackets, the distance from the songs. For that distance a melody gets its percentile among the songs of its kind; the number says how many points the mean percentile lies from 50. Thirty songs drawn at random stay within about 10 points.

| Share | Songs | Without the skill | With it (`final-w`) | Not shipped: `final-n` |
|---|---|---|---|---|
| Moves in runs of three or more the same way | 19% | 62% (46) | 22% (4) | 16% (5) |
| Moves that stay on the same pitch | 25% | 2% (43) | 9% (30) | 26% (1) |
| Notes that start on a beat | 45% | 90% (49) | 56% (25) | 45% (0) |
| Notes on the most used pitch | 32% | 23% (32) | 27% (15) | 33% (4) |
| Notes in runs of three or more neighbouring scale steps | 24% | 24% (0) | 21% (6) | 26% (6) |
| Notes outside the chord | 36% | 20% (36) | 36% (2) | 42% (14) |
| Lines whose last note is outside the chord | 23% | 27% (6) | 32% (10) | 37% (13) |
| Changes of pitch of a fourth or more | 14% | 13% (2) | 17% (9) | 13% (1) |
| Changes of pitch of one scale step | 60% | 39% (34) | 46% (20) | 64% (5) |
| Notes outside the chord that go on by one scale step | 72% | 63% (10) | 58% (17) | 73% (2) |

One file of the 30 without the skill could not be read. In the songs' column every chord sequence counts once, with the mean of its own kind of song. The book's own README counts every song once and so has 20% in the first row.

**What this version does.** It turns more often. The first row went from 62% to 22%, and the songs have 19%. The layouts print that share for each song, so the gain shows that the agent follows a figure it is given. Against `final-a`, the same skill without the two figures on runs and turns, the mean fell from 37% to 22%, or 20 points of distance in place over the 30 sequences. That test sits at its limit of .0056: p is .0055 when every combination of signs is counted, and .0050 in the program that was fixed before the runs and draws 20,000 of them. The choice between the versions did not depend on it.

**Where it stays far from the songs.** It repeats a pitch too rarely (30 points), starts too many notes on a beat (25), moves by one scale step too rarely (20), leaves notes outside the chord by a step too rarely (17), and spreads its notes over too many pitches (15). On none of the nine rows below the first is it nearer to the songs than `final-a` by 10 points.

**What was nearer, and why it stayed out.** `final-n` prints six figures for a layout where this version prints two. Over the ten rows its mean distance is 5 points, against 14 for this version and 26 without the skill. It did not finish 6 of its 30 runs, and the rule, written before these runs, allowed 3. `final-m`, which stops counting one of the six, came to 8 points and did not finish 4. `final-b` came to 12 and did not finish 4. This version left 1 unfinished, and so did `final-a`, at 16 points. A run counts as finished when its last check found every item of the layout and its file can be read.

**One more version, and why it stayed out.** `final-x` is this version with two more figures for each layout: how many moves stay on the same pitch, and how many notes start on a beat. It did not finish 4 of its 30 runs, and the rule, written before these runs, allowed 3. The two rows came to 27% and 43%, where this version has 9% and 56% and the songs 25% and 45%. Two of the nine rows below the first came nearer to the songs by 10 points or more (moves that stay on the same pitch and notes that start on a beat), none went further. Over the ten rows its mean distance is 7.9 points, against 13.9 for this version. Its layouts had 19.5 items at the median, against 18, and a run took 3.5 checks and 218 seconds, against 3 and 168.

**When nobody names the skill.** Ten more runs had `final-w` installed and the request of the runs without the skill: no name, no kind, no seed. The agent used it in all ten, and nine ended with every item found. All ten sent the MIDI file, the MP3 and the four closing lines. The first row came to 29%, against 22% for `final-w` named in the request, on the same ten sequences. Ten runs with `final-a`, also not named, came before: the agent used it in all ten, nine ended with every item found, and nine sent audio. In the first round `book-c`, not named either, sent audio in 9 of 10 runs, one of them a WAV file of its own; the first version of the steps, `book-first`, in 1 of 10.

**The run in the video** ([https://youtu.be/-LyJYEqsaVk](https://youtu.be/-LyJYEqsaVk))**.** Seven runs of this version were recorded with the example request above, and the video shows the last, `w7`. Two rules decided that, each written after a run had been seen: the first passed over `w1`, the second `w2`, and `w3` to `w6` missed the second. `w7` has 11 of 39 moves in runs of three or more the same way; the melody without the skill over the same chords has 27 of 34. All seven are in [comparison/film](comparison/film/README.md) with a table of counts, next to both melodies as audio. The rules and their limits are in [AMENDMENTS.md](comparison/AMENDMENTS.md), "Which run the video shows". The comparison leaves all seven out of its counts.

The first round compared the versions `book-a`, `book-b` and `book-c` by a [plan](comparison/thirty/PLAN.md) written before any run. The first row, the last three, the final round, one more version after it and the rules for both were added later, most of them after results had been seen: [what was added, and when](comparison/AMENDMENTS.md). The folders list 370 runs with their files; the 20 runs with `book-c` and `book-first` not named are left out.

```bash
python3 comparison/rule.py comparison/finals      # the rule, its result and the tests
python3 comparison/rule.py comparison/last        # the rule for one more version, and its result
python3 comparison/places.py comparison/finals    # every row for every version, and the match with the song of the layout
python3 comparison/table.py comparison/finals     # cards, items of the layout, versions checked, seconds
python3 comparison/film.py                        # the seven runs recorded for the video, and the two rules that chose one; needs no songs
```

The first three need the fetched songs. `comparison/thirty` and `comparison/book-d` hold the earlier runs.

## What did not work, or did not separate

- **A layout that named its song.** An early version printed each layout's title and artist. One melody written to such a layout met 54% of that song's notes in place and scale step. Melodies written at random to the same layout met 15% at the median and 38% at most, in 1,000 tries. The titles were taken out for that reason. Taking them out did not lower the match in general: over eight pairs of takes with the same layout, the match was lower without the title in four and higher in four. The 54%, the 1,000 tries and the eight pairs are from runs on private chord progressions; not reproducible from this repository.
- **An instruction with the audio as a step of its own.** In the first version the agent had to check the file, then render it, then list what was missing. Four of the six fresh agents that opened it stopped after the check, with 3 to 5 items of the layout missing, no audio, and no word about either. The two whose message began with `$topliner` did every step. Three of the six picked the day's date as the seed and wrote to the same layout. Now one command checks and renders, and another picks the seed.
- **A reply written for the agent.** That command then printed a whole reply for the agent to send. Five fresh agents ran it to its end, and none sent the reply: each wrote its own note table, as the request asked, without the layout or what was missing. Three attached the MIDI file they had been asked to save and left out the MP3, one attached both, one neither. Two of the five got to the end by checking an unchanged file again until the count ran out. Now a version counts once, and the command prints four closing lines to put under whatever reply the user asked for. Six new sessions asked for a melody from that version. Five ran the command to its end, and all five sent the lines as printed with the MIDI file and the MP3. The sixth stopped at its third version while the command said `NOT FINISHED`: it sent the MIDI file alone, and its reply left out that 5 items were missing.
- **A separate step for remembering.** A user told the agent "the second half just repeats the first, change it". The agent changed bars 5 to 8 and sent the new version, and the file for remarks stayed empty: keeping the words was a command of its own. It is now part of the command the agent runs anyway. In a run after that, with the same remark, the agent gave the words to the command at its first check, rewrote bars 5 to 8 and sent the new version. The words were in the file word for word, and the next session was shown them.
- **Remarks that were printed and passed over.** With that remark in the file, two fresh agents drew their layouts. The words were printed above the layouts in both runs, and neither agent mentioned them. One chose the layout that brings back the fewest bars. The other had a layout on its list that brings back none and took one that brings back three. In the later run, a new session was shown the words too, and its reply left them out. The words now stand below the layouts, and the agent has to say what it did about them. Three new sessions ran that version with the same remark. All three said in the reply how they had followed it. Two chose the layout that brings back the fewest bars of the first half, one after a second draw. The third had two layouts with 2 such bars, drew again, got three with 4 each and took one of those. All three wrote other pitches in the second half, with at most 2 notes at the same place and pitch as in the first, and all three kept much of the rhythm: 10 of 20, 11 of 19 and 8 of 9 note starts are shared by the two halves. What the agent says it did is its own account: `take.py` does not measure whether the melody bears it out.
- **A layout with an empty half.** One finished run of the comparison (sequence P07, tag `book-a`) came out silent from bar 5 on. Its layout has no line there, and the check had asked the agent to end the line in bar 4. A draw now passes over the two layouts with an empty half. The comparison of the versions `book-a` to `book-d` ran without this rule; it changes one of the 30 draws, P07.
- **A check that did not say how near.** Of the 90 comparison runs with the versions `book-a`, `book-b` and `book-c`, 9 ended with items missing, and in 8 of them a returning bar was among those. The check printed `bar 3 brings back bar 1, places only` and stopped there. It left out that three in four notes must be shared, and that notes before bar 1 count as part of bar 1. It now gives the share and the beats that differ. In the runs of the same three books with the old message (`book-a`, `book-b`, `book-d`), a check missed a return in 50 of 90, and 42 of the 50 ended with every return in place. With the new message (`final-a`, `final-b`, `final-n`) it was 49 of 55. That is too close to tell the two messages apart.
- **A kind picked by its name.** The example request says 101 BPM, and `book.py kinds` gives `pop909/fast` as 90 beats a minute or faster. In all seven runs recorded for the video the agent picked `pop909/middle` (`comparison/film/`, the `draw --kind` call of each transcript). `SKILL.md` lists the kinds by name, without their tempos. The skill is left as it was measured.
- **A second melody in the same folder.** The same request was sent twice in one workspace, in two sessions. The agent gave its folder the same name both times, and the second `melody.mid` and `melody.mp3` replaced the first. That is one pair, the only one made. `checks.jsonl` holds the versions of both. The count of six is kept for each seed and layout, so the second melody started at `Check 1 of 6`. To keep a melody, move or copy its folder before you ask again; the skill keeps no copy.
- **A count of six that can start again.** After the sixth check the command prints `NO CHECKS LEFT`, makes the audio and marks that version as sent. It takes a later file with the same layout and seed for a change the user asked for: it asks for `--words`, and with `--words none` it answers `Check 1 of 6`. One of the 360 runs with the skill went on that way unasked (`final-x`, sequence P19). It had 18 of 20 items at its sixth check and all 20 at its ninth. Its reply gave the 20 and left out the first six checks. The tables count it as finished.
- **Straight runs up and down the scale.** Share of notes in runs of three or more neighbouring steps: 24%, 25% and 31% in the three corpora. For gpt-5.6-terra it was 28% without the book (35 melodies) and 29% with it (6). For Claude Fable 5.2 it was 33% without the book (6) and 43% with it (6). The book did not lower it. The agents' figures are from runs on private chord progressions; not reproducible from this repository. `comparison/table.py` prints the same measure for any round.
- **A card without a gap.** "Same start, new ending" is as common in the agent's melodies (17%, from runs on private chord progressions; not reproducible from this repository) as in the songs (15% to 19%). It stays in the book so that the agent can see it needs no fixing.

## What it costs

- The book, the check and the renderer run on your machine. They need no key, account or paid service.
- The model is the one your OpenClaw uses, at its price. In the 30 comparison runs one melody took 168 seconds at the median (74 to 322), against 72 without the skill (42 to 111). The median run read 14,245 new and 246,264 cached tokens and wrote 5,145; without the skill it was 4,373, 75,737 and 2,176. OpenClaw reported a price for 24 of the 30, with a median of $0.15 (0.07 to 0.34), and none for the other six. The 30 runs without the skill had a median of $0.06.
- The skill folder is 2.2 MB. The renderer made 19 seconds of audio in 9 seconds on a busy 8-core server.

## What the numbers say, and what they leave open

- They describe how sung sections of 561 songs differ from the melodies this agent writes by default. They say nothing about what makes a song succeed.
- A layout found in a file means the file has those places. No card and no layout has been judged by ear.
- The songs are in English, Mandarin and Cantonese, from the 1940s to 2020. The book has no Japanese, Korean or recent chart songs.
- A melody that passes both checks can still resemble a song. The copy check knows the song behind the layout and no other.

## Sound

Flute for the melody, electric piano for the chords, fingered bass: three instruments cut from FluidR3, played by `render.py`. The target is -16 LUFS with the melody 6 LU above the backing. Four test files, measured with ffmpeg's `ebur128`, came to -16.0 (WAV) and -16.2 to -16.3 LUFS (MP3). From the MIDI file it takes pitches, starts, lengths and tempo, and leaves instruments and velocities.

## Files

| | |
|---|---|
| `skills/melody-book/SKILL.md` | what the agent is told |
| `skills/melody-book/book/` | the book: `book.py`, 12 cards, 627 layouts, 17 kinds, how they were measured, and how much of its song a layout gives away |
| `skills/melody-book/render.py`, `sounds/` | MIDI to audio |
| `skills/melody-book/take.py` | the draw; and check, audio and the reply's closing lines in one command |
| `skills/melody-book/verdicts.py` | keeps and shows what you said about earlier melodies |
| `skills/melody-book/songs.py`, `limits.json` | fetches the songs, and the copy check with its limits |
| `rebuild/` | measures the book again from the corpora |
| `comparison/` | the plan and what was added to it, the melodies, the scripts that measure them, and the rule that chose the version |
| `tests/`, `check.sh` | tests |

## Credits and licences

Code: MIT. Cards and layouts: CC BY 4.0. They were measured from the Rolling Stone corpus (Trevor de Clercq and David Temperley, CC BY 4.0), A Corpus of Cantonese Popular Music (Jason Yin Hei Lee, CC BY 4.0) and POP909 with its section labels and POP909-CL chords (MIT). Sounds: FluidR3 by Frank Wen (MIT). Full credits, changes and licence texts: [NOTICE.md](NOTICE.md).
