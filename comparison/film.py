#!/usr/bin/env python3
"""The seven runs recorded for the video, beside the 30 melodies of final-w, and the two rules that say which of them is shown. Python 3 standard library only; it needs no songs.

  python3 comparison/film.py

comparison/film/ has the runs w1 to w7, in the order they were recorded: for every check the MIDI file and the program that wrote it, the command's log checks.jsonl, the audio and the transcript.
The band of a row runs from the 10th to the 90th percentile of the 30 melodies in comparison/finals, both included, with values between two melodies interpolated.
The rules (comparison/AMENDMENTS.md, "Which run the video shows"). The first, points 1 and 2, was written after w1 and picks from the runs after it; the second, points 1 to 4, was written after w2 and picks from the runs after that.
Each takes the first run that meets all its points. rows.py and places.py define the rows; lengths and waits are taken to the nearest eighth of a beat."""
import collections, json, os, re
import rows, table
from places import MAIN, CHORD, relations, book
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = tuple(f'w{i}' for i in range(1, 8))
ITEM = 'part of a run of three or more moves the same way'; THREE = (rows.MOVES[2], rows.FIGURES[1], rows.FIGURES[0]); LENGTH, WAIT, NOTES = 'notes of the most common length', 'waits of the most common length', 'number of notes'
ROWS = rows.MOVES + MAIN + CHORD + rows.FIGURES + (LENGTH, WAIT, NOTES)

def lengths(path):
    """the length of every note of a file in beats, by start"""
    with open(path, 'rb') as f: d = f.read()
    beat = int.from_bytes(d[12:14], 'big'); i = 14; out = []
    def number(i):
        v = 0
        while True:
            v = v << 7 | d[i] & 127; i += 1
            if d[i - 1] < 128: return v, i
    while i + 8 <= len(d):
        end = i + 8 + int.from_bytes(d[i + 4:i + 8], 'big'); i += 8; now = 0; status = 0; on = collections.defaultdict(list)
        while i < end:
            v, i = number(i); now += v
            if d[i] in (255, 240, 247): v, i = number(i + 1 + (d[i] == 255)); i += v; continue
            if d[i] >= 128: status = d[i]; i += 1
            kind = status >> 4
            if kind == 9 and d[i + 1]: on[d[i]].append(now)
            elif kind in (8, 9) and on[d[i]]: a = on[d[i]].pop(0); out.append((a / beat, (now - a) / beat))
            i += 1 if kind in (12, 13) else 2
        i = end
    return [v for _, v in sorted(out)]

def common(v): v = [round(x * 8) for x in v]; return max(collections.Counter(v).values()) / len(v)

def measure(path, cell, bar1=4):
    """{row: value} of a melody file"""
    why, n = table.broken(book, path, bar1)
    if why: raise SystemExit(f'{path}: {why}')
    r = relations(book.Section(n, 8, book.chords(cell['chords']), book.key(cell['key'])))[0]
    return {**{x: r[x] for x in ROWS if x in r}, LENGTH: common(lengths(path)), WAIT: common([b[0] - a[0] for a, b in zip(n, n[1:])]), NOTES: len(n)}

def side(folder, name):
    J, cells, _, T = table.read(f'{HERE}/{folder}'); return {t['cell']: measure(f'{HERE}/{folder}/{t["file"]}', cells[t['cell']], float(t['bar1'])) for t in T if t['side'] == name}, cells

def percentile(v, p): v = sorted(v); k = (len(v) - 1) * p; i = int(k); return v[i] + (k - i) * (v[min(i + 1, len(v) - 1)] - v[i])

def band(takes, x): v = [t[x] for t in takes.values() if x in t]; return percentile(v, .1), percentile(v, .9)

def inside(t, x, takes): lo, hi = band(takes, x); return x in t and lo - 1e-9 <= t[x] <= hi + 1e-9

def log(run):
    with open(f'{HERE}/film/{run}/checks.jsonl', encoding='utf8') as f: return [json.loads(l) for l in f]

def sent(run):
    """the names of the files the last message of the transcript carried"""
    with open(f'{HERE}/film/{run}/transcript.jsonl', encoding='utf8') as f: last = json.loads(f.readlines()[-1])['message']
    return [x['fileName'] for x in last['openclawDisplayContent'] if x['type'] == 'audio']

def one_way_item(check):
    """what a check printed when the layout's item on moves one way was missing: (the melody's moves, of all, the layout's figure, in how many), else None"""
    x = [t for t in check['missing'] if ITEM in t]; return tuple(int(v) for v in re.search(r'the melody has (\d+) of (\d+)\)', x[0]).groups() + re.match(r'(?:about|at most) (\d+) in (\d+) ', x[0]).groups()) if x else None

def points(run, t, takes):
    """the four points for a run whose last melody measures t"""
    L = log(run); x = one_way_item(L[0])
    return (any(not c['finished'] for c in L[:-1]) and L[-1]['finished'] and not L[-1]['missing'] and 'melody.mp3' in sent(run), all(inside(t, k, takes) for k in THREE), inside(t, rows.MOVES[0], takes), not L[0]['finished'] and x is not None and x[0] * x[3] > x[2] * x[1])

def shown(P):
    """what each rule gives: the first run after w1 that meets points 1 and 2, the first after w2 that meets all four"""
    return next((w for w in RUNS[1:] if all(P[w][:2])), None), next((w for w in RUNS[2:] if all(P[w])), None)

def show():
    thirty, cells = side('finals', 'final-w'); cell = cells['P05']; versions = {w: [measure(f'{HERE}/film/{w}/check-{x["run"]}.mid', cell) for x in log(w)] for w in RUNS}; last = {w: v[-1] for w, v in versions.items()}
    plain = measure(HERE + '/film/plain/melody.mid', cell); f = lambda x, v: f'{v:.0f}' if x == NOTES else f'{v:.2f}'; P = ['|  | 30 melodies: 10th percentile | middle one | 90th percentile | without the skill, same chords | ' + ' | '.join(RUNS) + ' |', '|' + '---|' * (5 + len(RUNS))]
    for x in ROWS:
        lo, hi = band(thirty, x); mark = lambda t: f(x, t[x]) + ('' if inside(t, x, thirty) else ' (above)' if t[x] > hi else ' (below)')
        P.append(f'| {x} | {f(x, lo)} | {f(x, percentile([t[x] for t in thirty.values() if x in t], .5))} | {f(x, hi)} | {f(x, plain[x])} | ' + ' | '.join(mark(last[w]) for w in RUNS) + ' |')
    P.append('| rows outside the 10th to 90th percentile, of 15 | | | | | ' + ' | '.join(str(sum(not inside(last[w], x, thirty) for x in ROWS)) for w in RUNS) + ' |')
    P += ['', 'The versions of each run, by check:', '', '| run, check | items found | ' + ' | '.join((rows.MOVES[0],) + THREE + (LENGTH,)) + ' |', '|' + '---|' * 7]
    for w in RUNS:
        for x, t in zip(log(w), versions[w]): P.append(f'| {w}, {x["run"]} | {x["items"] - len(x["missing"])} of {x["items"]} | ' + ' | '.join(f'{t[k]:.2f}' for k in (rows.MOVES[0],) + THREE + (LENGTH,)) + ' |')
    R = {w: points(w, last[w], thirty) for w in RUNS}; P += ['', '| point | ' + ' | '.join(RUNS) + ' |', '|' + '---|' * (1 + len(RUNS))]
    for i, words in enumerate(('1. an unfinished check, every item at the last one, audio in the reply', '2. inside the band on the waits, the one-step changes and the changes of a fourth or more', '3. inside the band on moves in runs of 3 or more the same way', "4. the first check misses the item on such moves, with a count above the layout's figure")): P.append(f'| {words} | ' + ' | '.join('yes' if R[w][i] else 'no' for w in RUNS) + ' |')
    said = {w: one_way_item(log(w)[0]) for w in RUNS}; P.append('| what the first check printed there | ' + ' | '.join('{} of {}, layout {} in {}'.format(*said[w]) if said[w] else '-' for w in RUNS) + ' |'); first, second = shown(R)
    P += ['', f'The first rule, points 1 and 2 on the runs after w1, gives {first}. The second, points 1 to 4 on the runs after w2, gives {second}. The video shows {second}.', '']
    for words, takes in ('the 30 melodies of final-w', thirty.values()), ('its ten repeats', side('last', 'final-w-again')[0].values()), ('its ten runs whose request named no kind and no seed', side('last', 'final-w-unnamed')[0].values()): t = [all(inside(t, x, thirty) for x in THREE) for t in takes]; u = [a and inside(t, rows.MOVES[0], thirty) for a, t in zip(t, takes)]; P.append(f'- Of {words}, {sum(t)} meet point 2 and {sum(u)} meet points 2 and 3.')
    return '\n'.join(P), thirty, last, versions, plain, R

if __name__ == '__main__': print(show()[0])
