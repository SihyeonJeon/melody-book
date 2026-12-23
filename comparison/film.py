#!/usr/bin/env python3
"""The two runs recorded for the video, beside the 30 melodies of final-w, and the rule that says which of them is shown. Python 3 standard library only; it needs no songs.

  python3 comparison/film.py

comparison/film/ has the runs w1 and w2: for every check the MIDI file and the program that wrote it, the command's log checks.jsonl, the audio and the transcript.
The band of a row runs from the 10th to the 90th percentile of the 30 melodies in comparison/finals, both included, with values between two melodies interpolated.
The rule (comparison/AMENDMENTS.md, "Which run the video shows") was written after w1 had been measured: 1. a check left something missing, the last one found every item, and the reply carried the
audio; 2. the melody lies inside the band on the three rows of THREE. rows.py and places.py define the rows; lengths and waits are taken to the nearest eighth of a beat."""
import collections, json, os
import rows, table
from places import MAIN, CHORD, relations, book
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = ('w1', 'w2')
THREE = (rows.MOVES[2], rows.FIGURES[1], rows.FIGURES[0]); LENGTH, WAIT, NOTES = 'notes of the most common length', 'waits of the most common length', 'number of notes'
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

def rule(run, t, takes):
    """the two points of the rule"""
    L = log(run); return any(x['missing'] for x in L[:-1]) and L[-1]['finished'] and not L[-1]['missing'] and 'melody.mp3' in sent(run), all(inside(t, x, takes) for x in THREE)

def show():
    thirty, cells = side('finals', 'final-w'); cell = cells['P05']; versions = {w: [measure(f'{HERE}/film/{w}/check-{x["run"]}.mid', cell) for x in log(w)] for w in RUNS}; last = {w: v[-1] for w, v in versions.items()}
    plain = measure(HERE + '/thirty/takes/plain-P05.mid', cell); P = ['|  | 30 melodies: 10th percentile | middle one | 90th percentile | without the skill, same chords | w1 | w2 |', '|' + '---|' * 7]; f = lambda x, v: f'{v:.0f}' if x == NOTES else f'{v:.2f}'
    for x in ROWS:
        lo, hi = band(thirty, x); mark = lambda t: f(x, t[x]) + ('' if inside(t, x, thirty) else ' (above)' if t[x] > hi else ' (below)')
        P.append(f'| {x} | {f(x, lo)} | {f(x, percentile([t[x] for t in thirty.values() if x in t], .5))} | {f(x, hi)} | {f(x, plain[x])} | {mark(last["w1"])} | {mark(last["w2"])} |')
    P += ['', 'The versions of each run, by check:', '', '| run, check | items found | ' + ' | '.join((rows.MOVES[0],) + THREE + (LENGTH,)) + ' |', '|' + '---|' * 7]
    for w in RUNS:
        for x, t in zip(log(w), versions[w]): P.append(f'| {w}, {x["run"]} | {x["items"] - len(x["missing"])} of {x["items"]} | ' + ' | '.join(f'{t[k]:.2f}' for k in (rows.MOVES[0],) + THREE + (LENGTH,)) + ' |')
    P += ['', '| the rule | ' + ' | '.join(RUNS) + ' |', '|---|---|---|']; R = {w: rule(w, last[w], thirty) for w in RUNS}
    for i, words in enumerate(('1. something missing at a check, every item at the last, audio in the reply', '2. inside the band on the waits, the one-step changes and the changes of a fourth or more')): P.append(f'| {words} | ' + ' | '.join('yes' if R[w][i] else 'no' for w in RUNS) + ' |')
    unnamed = side('last', 'final-w-unnamed')[0].values(); P += ['', f'Of the {len(unnamed)} runs of final-w whose request named no kind and no seed, {sum(all(inside(t, x, thirty) for x in THREE) for t in unnamed)} lie inside the band on all three.']
    return '\n'.join(P), thirty, last, versions, plain

if __name__ == '__main__': print(show()[0])
