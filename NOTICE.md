# Credits and terms

## Data in `skills/melody-book/book/`

`cards.json`, `plans.json`, `kinds.json` and `../limits.json` hold counts, layouts and match limits measured from the corpora below. They are offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Give the credits below when you pass them on. The songs belong to their owners, and this repository holds no notes, words, titles or recordings of them.

**Rolling Stone corpus v2.1.** Trevor de Clercq and David Temperley, https://rockcorpus.midside.com/ , [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: 8-bar sung sections were cut from the transcriptions and measured; the notes were left out.

**A Corpus of Cantonese Popular Music, 2000-2020.** Jason Yin Hei Lee, https://github.com/jasonleeubc/Cantopop-corpus , [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: as above.

**POP909.** Ziyu Wang and others, 2020, https://github.com/music-x-lab/POP909-Dataset , with the section labels of Shuqi Dai and others, https://github.com/Dsqvival/hierarchical-structure-analysis , and the chords of POP909-CL, https://github.com/AndyWeasley2004/POP909-CL-Dataset . All three under the MIT licence below, with these notices:

- Copyright (c) 2020 Music X Lab
- Copyright (c) 2020 Shuqi Dai
- Copyright (c) 2025 AndyWeasley2004

## Sounds in `skills/melody-book/sounds/`

Three instruments cut from Fluid (R3) General MIDI SoundFont, copyright (c) 2000-2002, 2008 Frank Wen, MIT licence. The full notice with its contributors is in `skills/melody-book/sounds/LICENSE`.

## Packages fetched when the skill runs

They come from PyPI and are not in this repository.

| Package | Used for | Licence |
|---|---|---|
| mido 1.3.3 | reading and writing MIDI | MIT |
| numpy | the renderer's arithmetic | BSD 3-Clause |
| soundfile 0.14.0 | FLAC, WAV and MP3 | BSD 3-Clause; its wheels carry libsndfile, LGPL 2.1 |

[uv](https://github.com/astral-sh/uv) (MIT or Apache 2.0) runs them. [OpenClaw](https://github.com/openclaw/openclaw) (MIT) runs the skill.

## Figures cited in `SKILL.md`

- Mori 2025, *Cognitive Studies* 32(3), 390-396, https://doi.org/10.11225/cs.2025.015
- Hamilton and Pearce 2024, *Scientific Reports* 14:14749, https://doi.org/10.1038/s41598-024-64571-x

## The MIT licence

```text
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
