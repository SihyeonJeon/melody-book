---
name: melody-book
description: Write a melody, topline or vocal tune over chords and answer with the audio, or do another take, using layouts of 561 known songs and a file checker.
version: 0.1.0
metadata:
  {
    "openclaw":
      {
        "emoji": "🎼",
        "requires": { "bins": ["python3", "uv"] },
        "install":
          [
            {
              "id": "uv-brew",
              "kind": "brew",
              "formula": "uv",
              "bins": ["uv"],
              "label": "Install uv (brew)",
            },
          ],
      },
  }
---

# Melody book

This skill holds a book: counts from 8-bar sung sections of 561 known songs, the layout of each of those sections, and the same counts for 35 melodies an agent wrote from chords, tempo and key alone. The book covers sections of 8 bars of 4/4; write a longer melody one such section at a time.

You need chords, a key and a tempo. Take them from the user's message. Where one is missing, choose it and say in your reply what you chose.

Work in a new folder of the workspace, in this order. The user gets audio with every melody. `take.py finish` makes it and prints four closing lines when it is done, five when the user has spoken about earlier melodies; every reply ends with those lines, also when the user asked only for a MIDI file or a list of notes.

1. Choose the kind in the book that is nearest to the request and read its cards: `python3 {baseDir}/book/book.py cards --kind KIND`. They say what the songs of that kind do and where, and what the agent's own melodies do instead. They are counts, not rules: no song shows every card. KIND is one of `cantopop`, `cantopop/2000s`, `cantopop/2010-2020`, `cantopop/chorus`, `cantopop/pre-chorus`, `cantopop/verse`, `pop909`, `pop909/fast`, `pop909/middle`, `pop909/slow`, `rs200`, `rs200/1960s`, `rs200/1970s`, `rs200/1980-on`, `rs200/bridge`, `rs200/chorus`, `rs200/verse`. `python3 {baseDir}/book/book.py kinds` says what each one holds.
2. Draw three layouts: `uv run --no-project --script {baseDir}/take.py draw --kind KIND`. It prints the seed it picked and the layouts, and below them what the user said about earlier melodies. When there are such words, choose the layout and write the notes by them. When the request names a kind or a seed, use them: `--seed N` draws with that one. Choose one of the three and write your melody to it: lines start and stop where the layout says, bars come back where it says and nowhere else, the highest note falls where it says and is reached the way it says. It also says how often each line stays on a pitch, how many notes in ten fall between two beats, and how many belong to the most used pitch. Of the moves inside a line that change pitch, it says how many in ten go one scale step and how many go a fourth or more; where the song has chords, it also says how many in ten of the notes outside the chord that move to another pitch go one scale step. `take.py finish` prints this last figure beside your melody's own for comparison and never counts it as missing. A figure is left out where the song has too few such moves. Which pitches, and where inside a line they fall, is yours to write over the chords.
3. Write the melody to `melody.mid` with a small script: `uv run --no-project --with mido==1.3.3 make_melody.py`. One line of melody only. Leave one free bar at the start, so that bar 1 begins on beat 5 of the file. Notes the layout puts before bar 1 go in that bar; otherwise it stays empty. This much of the script is the same every time:

   ```python
   import mido
   notes = []  # yours: (start, length, MIDI number), in beats from the start of the file; bar 1 starts at 4
   bpm = 100
   f = mido.MidiFile(ticks_per_beat=480); t = mido.MidiTrack(); f.tracks.append(t)
   t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
   now = 0
   for tick, kind, pitch in sorted(e for s, l, p in notes for e in ((round(s * 480), 'note_on', p), (round((s + l) * 480), 'note_off', p))):
       t.append(mido.Message(kind, note=pitch, velocity=90 if kind == 'note_on' else 0, time=tick - now)); now = tick
   f.save('melody.mid')
   ```

4. Check, render and get the closing lines, all with one command: `uv run --no-project --script {baseDir}/take.py finish melody.mid --kind KIND --seed N --plan ID --key KEY --chords "CHORDS"`. N is the seed `draw` printed, ID the layout you chose. KEY is written `C`, `Eb` or `Am`. CHORDS has one entry per bar between `|` signs, two chords in a bar with a space between them: `"Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C"`. When `draw` printed words of the user, add `--heard "…"`: which of them you followed, and what you chose or wrote because of them. While it prints `NOT FINISHED`, do what that line says and run it again. It counts versions of the melody, up to six, and the same file twice counts once. A new line starts where a note comes 1.5 beats or more after the start of the note before it, and at least twice as long after it as is usual around there. A line ends where its last note starts.
   The check judges the file, and you do not grade your own melody. The user decides whether it is good.
5. Reply in the form the user asked for, then end the reply with the closing lines, copied as they are: the kind, seed and layout with what was found and what is missing; which earlier words of the user you followed, when there are any; the copy check; and two `MEDIA:` lines, each on a line by itself. The `MEDIA:` lines send the MIDI file and the audio. A link to a file in your workspace does not open for the user, and no message tool is needed. Never tell the user that a melody is free of borrowing.

For scale, two published measurements of recent chart songs: the top ten of Japan's yearly charts, 2009 to 2022, average 5.6 notes a bar (Mori 2025, Cognitive Studies 32(3)); the top five of the US year-end chart from 2000 on, 6.3 notes a bar (Hamilton and Pearce 2024, Scientific Reports 14:14749).

When the user says anything about a melody you sent, keep it, also when it is a wish for a change. `take.py draw` prints their words under the next three layouts, and you choose and write by them.

- They want it changed: keep its layout and seed, change what they asked for, and run step 4 with `--words "THEIR WORDS"` added, as they wrote them. That keeps the words too.
- They want another take: `python3 {baseDir}/verdicts.py add --take FOLDER --kind KIND --seed N --plan ID --words "THEIR WORDS"`, then go back to step 2.
- They only say what they think: the same `verdicts.py` command, then answer them.
