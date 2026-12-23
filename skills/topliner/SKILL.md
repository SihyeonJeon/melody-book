---
name: topliner
description: Write a sung-style melody over chords and send it back as audio. Use when the user asks for a melody, topline, tune or vocal line over a chord progression, wants a melody rewritten, or asks for another take. Gives the agent counts and layouts taken from 8-bar sung sections of 561 known songs, a checker for its own MIDI file, and a renderer.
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

# Topliner

This skill holds a book: counts from 8-bar sung sections of 561 known songs, the layout of each of those sections, and the same counts for 35 melodies an agent wrote from chords, tempo and key alone. `python3 {baseDir}/book/book.py kinds` lists what is in it. The book covers sections of 8 bars of 4/4; write a longer melody one such section at a time.

You need chords, a key and a tempo. Take them from the user's message. Where one is missing, choose it and say in your reply what you chose.

Work in this order, in a new folder of the workspace.

1. Choose the kind in the book that is nearest to the request and read its cards: `python3 {baseDir}/book/book.py cards --kind KIND`. They say what the songs of that kind do and where, and what the agent's own melodies do instead. They are counts, not rules: no song shows every card.
2. Draw three layouts: `python3 {baseDir}/book/book.py plan --kind KIND --n 3 --seed N`. N is any whole number; the same number draws the same three, so take a new one for each request and each new take. Choose one of the three layouts and write your melody to its layout: lines start and stop where its plan says, bars come back where the plan says and nowhere else, the highest note falls where the plan says and is reached the way it says. The plan gives no pitches and no rhythm inside a line; those are yours to write over the chords.
3. Write the melody to `melody.mid` with a small script that uses the mido library: `uv run --no-project --with mido==1.3.3 make_melody.py`. One line of melody only, with the tempo in the file. Leave one free bar at the start, so that bar 1 begins on beat 5 of the file. Notes the plan puts before bar 1 go in that bar; otherwise it stays empty.
4. Check your file: `python3 {baseDir}/book/book.py check melody.mid --plan ID --key KEY --chords "CHORDS" --bar1 4`. KEY is written `C`, `Eb` or `Am`. CHORDS has one entry per bar between `|` signs, two chords in a bar with a space between them: `"Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C"`. Revise until the items of the plan are found. Stop after at most five revisions and keep the last version as `melody.mid`.
5. Render it with the chords and a bass under it: `uv run --no-project --script {baseDir}/render.py melody.mid melody.mp3 --chords "CHORDS" --bar1 4`. The instruments and the loudness are set in the script.
6. Answer with the audio attached. In your final reply, name the kind, the seed and the plan you used, say which items of the plan the last check did not find, if any, and list the notes (bar, beat, pitch, length in beats), counting bar 1 as the first full bar. End the reply with the `MEDIA:` line the renderer printed, on a line by itself; that line attaches the file, and no message tool is needed.

For scale, two published measurements of recent chart songs: the top ten of Japan's yearly charts, 2009 to 2022, average 5.6 notes a bar (Mori 2025, Cognitive Studies 32(3)); the top five of the US year-end chart from 2000 on, 6.3 notes a bar (Hamilton and Pearce 2024, Scientific Reports 14:14749).

When the user asks for a change to a melody you wrote, keep its plan, change what they asked for, and go on from step 4. When they ask for another take, go back to step 2 with a new seed.
