# A clean install, line by line from the README

2026-12-24, 04:29 to 04:39 KST. OpenClaw 2026.12.18, model `openai/gpt-5.6-terra`. Three fresh containers from one image that has OpenClaw, `python3` and uv 0.14.0; none had held the skill or the songs. Installed: commit `9c4f352`, whose `skills/` is that of `final-w` and of this version.

`git clone`, `openclaw skills install ./skills/melody-book` and `openclaw skills info melody-book` ran in each of the three, and the last one printed `✓ Ready` with `✓ python3, ✓ uv`. The clone was made from a bundle file of the repository and not from its address.

## Four requests

All four used the README's words: "Write a melody over Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C in F major at 101 BPM, 8 bars, and send me the audio." They named no kind and no seed. The fourth was sent in the second container, in a new session, after the songs had been fetched there.

| Asked with | Kind, seed, layout chosen | Items found | Versions checked | MIDI, MP3 and the four closing lines | Copy check | Seconds |
|---|---|---|---|---|---|---|
| the words alone | `pop909/middle`, 587381, `pop909-n300` | 20 of 20 | 4 | yes | not run, no songs | 197 |
| `$melody-book` in front | `pop909/middle`, 545184, `pop909-n102` | 16 of 16 | 4 | yes | not run, no songs | 182 |
| `/skill melody-book` in front | `pop909/middle`, 848834, `pop909-n226` | 20 of 20 | 4 | yes | not run, no songs | 124 |
| `$melody-book`, songs fetched | `pop909/middle`, 868376, `pop909-n222` | 18 of 18 | 5 | yes | 12%, limit 31% | 226 |

Seconds are OpenClaw's own figure for the turn. The fourth run used the folder name of the second, and its MIDI and MP3 replaced the first ones. It had every item at its fourth version, then changed the file once more and had it checked again.

## The other commands

They ran in the second container. Each ended with exit code 0.

| Command | Result | Seconds |
|---|---|---|
| `songs.py get` | 194 songs kept from the Rolling Stone corpus, 529 from POP909, 105 from the Cantonese corpus; 17 MB fetched | 36 |
| `book.py kinds`, `cards`, `plan`, `check` | the kinds; the cards of `rs200/verse`; three layouts; a melody held against a layout it was not written to, with what it lacks | under 1 each |
| `take.py draw --kind rs200` | a seed and three layouts | 1 |
| `render.py melody.mid melody.mp3` | an MP3 of 20.6 seconds | 8 |
| `rebuild/rebuild.py` | 627 of 627 layouts, 17 of 17 kinds, 192 of 192 card rates the same; 627 of 627 layouts refuse their own song | 8 |
| `./check.sh` | 53 tests, none failed, 2 skipped | 84 |
| `comparison/rule.py comparison/finals` | `The rule chooses: final-w.` | 10 |
| `comparison/places.py comparison/finals` | the table of every row | 11 |
| `comparison/table.py comparison/finals` | the cards and counts | 15 |

## From the public address

2026-12-24, 09:56 to 10:04 KST, after the repository had been made public. One fresh container with OpenClaw 2026.12.18, `python3` and uv 0.14.0, and with no git credentials, no skill and no songs. Commit `9e4733a`, whose `skills/` is that of `final-w`.

`git clone https://github.com/SihyeonJeon/melody-book`, `openclaw skills install ./skills/melody-book` and `openclaw skills info melody-book` each ended with exit code 0, and the last printed `✓ Ready` with `✓ python3, ✓ uv`.

| Asked with | Kind, seed, layout chosen | Items found | Versions checked | MIDI, MP3 and the four closing lines | Copy check | Seconds |
|---|---|---|---|---|---|---|
| "Write a melody over C \| G \| Am \| F \| C \| G \| F G \| C in C major at 96 BPM, 8 bars, and send me the audio." | `pop909/middle`, 402999, `pop909-n394` | 17 of 17 | 2 | yes | not run, no songs | 115 |
| the README's request with `$melody-book` in front, songs fetched | `pop909/middle`, 660461, `pop909-n326` | 16 of 16 | 2 | yes | 19%, limit 34% | 130 |

The first request has other chords, another key and another tempo than the README's, and it does not name the skill. Seconds here run from sending the request to the end of the turn, measured outside OpenClaw.

Between the two requests the commands of "The other commands" ran again in this container, with `python3 comparison/film.py` added. Each ended with exit code 0. `songs.py get` left 18 MB on disk. `rebuild/rebuild.py` gave 627 of 627 layouts, 17 of 17 kinds and 192 of 192 card rates the same, and 627 of 627 layouts that refuse their own song. `./check.sh` ran 65 tests; none failed and 1 was skipped.

## README lines corrected since

- The address in `git clone` was a placeholder.
- `book.py check melody.mid` and `render.py melody.mid` had no file to work on. Here they ran on a melody the agent had just written; now the README copies one from `comparison/`.
- `./check.sh` skipped the test on the public corpora although the songs lay in their usual folder. It now finds them there. The other skipped test needs a private list of song titles.

## Not tested

- The advice for a machine where the Gateway cannot find `uv`.
- OpenClaw's own sandbox.
- Remarks kept from one session to the next, in this install.
