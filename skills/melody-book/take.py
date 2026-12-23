# /// script
# requires-python = ">=3.10"
# dependencies = ["mido==1.3.3", "numpy>=1.26", "soundfile==0.14.0"]
# ///
"""One melody from layout to reply.

  uv run --no-project --script take.py draw --kind KIND [--seed N]
        a seed picked by chance unless one is given, three layouts drawn with it, and what the user said about earlier melodies
  uv run --no-project --script take.py finish melody.mid --kind KIND --seed N --plan ID --key KEY --chords "Gm | Bb Am | ..." [--bar1 4] [--words "…"] [--heard "…"]
        checks the file against the layout, compares it with the song the layout came from when
        `songs.py get` has fetched the songs, and says what to change. When nothing is missing, or after
        six versions, it renders melody.mp3 beside the file and prints the lines that end the reply.
        --words keeps what the user said about a version they were sent. --heard says which of the user's earlier
        words the melody follows and how; it is asked for when such words are on file, and goes into the reply

Each version of the file adds a line to checks.jsonl beside it: what was found, what was missing, and the file's hash."""
import argparse, contextlib, hashlib, io, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [HERE, HERE + '/book']
import book, songs, verdicts
LINES = ' A new line starts where a note comes 1.5 beats or more after the start of the note before it, and at least twice as long after it as is usual around there; a line ends where its last note starts.'
CHOOSE = '''Choose by these words. Hold each of the three layouts against them before you write a note. `take.py finish` demands every line, return and highest note of the layout you choose, so a layout that asks for what the user did not want is the wrong one. When all three ask for it, draw again without --seed. Then write the notes by these words too, and give `take.py finish` --heard "…": which of the words you followed, and what you chose or wrote because of them. The user reads that line in your reply.'''
SHOWN = 'notes outside the chord that move to another pitch go one scale step'     # this figure of a layout is compared and printed, and never counts as an item
CHECKS = 6            # versions of one melody: the first and five revisions

def draw(kind, seed, workspace):
    path = verdicts.place(workspace)
    said = verdicts.read(path); print('What the user said about earlier melodies:' + (f' {len(said)} remark' + 's' * (len(said) > 1) + ', printed below the layouts' if said else '\nno verdicts yet'))
    seed = random.SystemRandom().randrange(1, 10 ** 6) if seed is None else seed; print(f'\nKind {kind}, seed {seed}. Choose one of these three layouts.'); out = io.StringIO()
    with contextlib.redirect_stdout(out): book.plan(kind, 3, seed, None)
    print(out.getvalue().replace(SHOWN, SHOWN + '; for comparison, never counted as missing'), end='')
    if said: print('\nWhat the user said about earlier melodies, oldest first:'); verdicts.show(path); print(CHOOSE)

def items(path, plan, key, chords, bar1):
    """the items of the plan as (text, found or not), and what the melody has more or less of: lines, bars that come back"""
    out = io.StringIO()
    with contextlib.redirect_stdout(out): book.check(path, plan, key, chords, bar1)
    rows = out.getvalue().split('\nPlan ')[1].split('\n')[1:]; good, extra, line = [], '', ''
    for r in rows:
        m = re.match(r'  (line \d+) (starts at .*): (found|not found); (ends at .*): (found|not found)$', r)
        if m: line = m[1]; good += [(f'{line} {m[2]}', m[3] == 'found'), (f'{line} {m[4]}'.replace('ends at', 'has its last note start at'), m[5] == 'found')]
        elif m := re.match(r'  lines: (\d+) in the plan, (\d+) in the melody', r): extra += f' The layout has {m[1]} line' + 's' * (m[1] != '1') + f', the melody {m[2]}.' if m[1] != m[2] else ''
        elif r.startswith('  returns the plan does not have: '): extra += f" Bars that come back although the layout has none there: {r.split(': ', 1)[1]}."
        elif m := re.match(rf'  (.* {SHOWN}) \(.*the melody has (\d+ of \d+)\): (found|not found)$', r): extra += f' For comparison, not counted: in the layout {m[1]}; in the melody {m[2]}.'
        elif m := re.match(r'(\s+)(.*): (found|not found)$', r): good.append(((line + ' ' if len(m[1]) > 2 else '') + m[2], m[3] == 'found'))
    return good, extra

def shared(a, missing):
    """for each missing return, how much the two bars share and the note places that only one of them has"""
    s = book.Section([(t - a.bar1, p) for t, p in book.midi(a.file) if -4 <= t - a.bar1 < 32], 8, (), book.key(a.key)); out = ''
    beats = lambda q: ', '.join(f'{x % 8 / 2 + 1:g}' + ' of the bar before' * (x < 0) for x in sorted(q)) or 'none'
    for x, y, pitch in re.findall(r'bar (\d) brings back bar (\d), places (and pitches|only)', '; '.join(missing)):
        at = lambda c: {(book.g(n[0] - 4 * c), n[2] if pitch != 'only' else 0) for n in s.B[c]}
        p, q = at(int(x) - 1), at(int(y) - 1); one, two = {t for t, _ in p - q}, {t for t, _ in q - p}; other = one & two
        out += f' Bar {x} shares {len(p & q)} of {max(len(p), len(q))} notes with bar {y}, and three in four are needed. Beats in bar {y} alone: {beats(two - other)}; in bar {x} alone: {beats(one - other)}' + f'; on the same beat with another pitch: {beats(other)}' * bool(other) + '.'
        if y == '1' and s.n[0][0] < -1e-6 and 'count as' not in out: out += ' Notes before bar 1 count as part of bar 1.'
    return out

def finish(a):
    import render
    a.heard = ' '.join((a.heard or '').split()) or None
    notes, tempo, given = render.read(a.file); good, extra = items(a.file, a.plan, a.key, a.chords, a.bar1); missing = [t for t, ok in good if not ok]
    copy = songs.own(songs.FOLDER, a.file, a.key, a.plan, a.bar1); over = bool(copy and copy['over'])
    log = os.path.join(os.path.dirname(os.path.abspath(a.file)), 'checks.jsonl'); before = [json.loads(l) for l in open(log, encoding='utf8')] if os.path.exists(log) else []
    before = [x for x in before if x['plan'] == a.plan and x['seed'] == a.seed]; sent = max((i for i, x in enumerate(before) if x.get('finished')), default=-1); sha = hashlib.sha256(open(a.file, 'rb').read()).hexdigest(); again = sent >= 0 and before[sent]['sha256'] != sha
    if again and not a.words: print('NOT CHECKED. You have sent a version of this melody already. Run this command again with --words "…": what the user said about it, word for word, or --words none when they said nothing.'); return
    if not again and not a.heard and (said := verdicts.read(verdicts.place(a.workspace))):
        print('NOT CHECKED. The user has said this about earlier melodies:'); [print(f'  {v["take"]}, layout {v["plan"]}: {v["words"]}') for v in said]
        print('Hold your layout and your notes against these words, and change them where they go against them. Then run this command again with --heard "…": which of the words you followed, and what you chose or wrote because of them. Write --heard none when none of them bears on this melody.'); return
    if again and a.words.lower() != 'none' and (kept := verdicts.place(a.workspace)): verdicts.add(kept, os.path.basename(os.path.dirname(os.path.abspath(a.file))), a.kind, a.seed, a.plan, a.words)
    if again: before = before[sent + 1:]
    seen = next((x['run'] for x in before if x['sha256'] == sha), None); run = seen or len(before) + 1; done = max(len(before), run)
    if not seen:
        with open(log, 'a', encoding='utf8') as f: f.write(json.dumps(dict(run=run, kind=a.kind, seed=a.seed, plan=a.plan, items=len(good), missing=missing, other=extra.strip(), heard=a.heard, match_with_its_song=copy and round(copy['match'], 3), limit=copy and copy['limit'], sha256=sha, finished=not over and (not missing or done >= CHECKS))) + '\n')
    found = f'{len(good) - len(missing)} of {len(good)} items of the layout found.' + (' Not found: ' + '; '.join(missing) + '.' if missing else '') + extra; print(f'Check {run} of {CHECKS}. {found}')
    if over: print(f"Copy check: the melody meets {copy['match']:.0%} of the notes of the song its layout came from. The limit for this layout is {copy['limit']:.0%}. The shared notes stand in bars {', '.join(map(str, copy['bars']))}.")
    if over and done >= CHECKS: print('NOT FINISHED. Leave this melody: draw again with `take.py draw` and write another one before you reply.'); return
    if (over or missing) and done < CHECKS:
        print('NOT FINISHED. ' + ('This is the file of an earlier check, and a version counts once. ' if seen else '') + ('Write those bars anew, with other pitches or other places inside the line' if over else 'Change the melody so that it has the missing items') + ', and run this command again before you reply.' + shared(a, missing) + (LINES if any(m.startswith('line ') for m in missing) or 'line' in extra else '')); return
    mp3 = os.path.splitext(os.path.abspath(a.file))[0] + '.mp3'; out = io.StringIO()
    with contextlib.redirect_stdout(out): render.main([a.file, mp3, '--chords', a.chords, '--bar1', str(a.bar1)])
    print(out.getvalue().split('\n')[0]); early = sum(y[0] < x[1] - 1e-6 for x, y in zip(notes, notes[1:]))
    if early: print(f'{early} notes start before the one before them has ended; a melody is one line')
    f, mode = book.key(a.key); f = f if mode == 'maj' else (f + 3) % 12; names = 'C Db D Eb E F Gb G Ab A Bb B'.split() if f in (1, 3, 5, 8, 10) else 'C C# D D# E F F# G G# A A# B'.split()
    print('\nThe notes in the file:\n\n| Bar | Beat | Pitch | Length in beats |\n|---|---|---|---|')
    for s, e, p in notes: b = s - a.bar1 + 1e-6; print(f'| {int(b // 4) + 1} | {round(b % 4 + 1, 2):g} | {names[p % 12]}{p // 12 - 1} | {round(e - s, 2):g} |')
    print(f'\n{"NO CHECKS LEFT, " + str(len(missing)) + " OF " + str(len(good)) + " ITEMS STILL MISSING" if missing else "FINISHED"}. Write the reply in the form the user asked for, and end it with the {"five" if a.heard else "four"} lines below, copied as they are. The last two send the MIDI file and the audio to the user; without them they get neither.\n')
    print(f'Kind {a.kind}, seed {a.seed}, layout {a.plan}: {found}')
    if a.heard: print('What you said about earlier melodies: ' + ('nothing that bears on this one.' if a.heard.lower() == 'none' else a.heard))
    print(f"Copy check: {copy['match']:.0%} of the notes of the layout's own song are met, by place and scale step; the limit is {copy['limit']:.0%}. That is no proof that nothing was borrowed." if copy else 'Copy check: not run, because the songs are missing on this machine. The README says how to fetch them.')
    print(f'MEDIA:{os.path.abspath(a.file)}\nMEDIA:{mp3}')

if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('do', choices=['draw', 'finish']); A.add_argument('file', nargs='?')
    for k in ('kind', 'plan', 'key', 'chords', 'words', 'heard', 'workspace'): A.add_argument('--' + k)
    A.add_argument('--seed', type=int); A.add_argument('--bar1', type=float, default=4); a = A.parse_args(); need = ['kind'] if a.do == 'draw' else ['file', 'kind', 'seed', 'plan', 'key', 'chords']
    if lack := [k for k in need if getattr(a, k) is None]: A.error(f'{a.do} needs ' + ', '.join('the MIDI file' if k == 'file' else '--' + k for k in lack))
    if a.kind not in (K := [k['kind'] for k in book.load('kinds.json')['kinds']]): sys.exit(f'{a.kind} is not in the book. The kinds: ' + ', '.join(K))
    draw(a.kind, a.seed, a.workspace) if a.do == 'draw' else finish(a)
