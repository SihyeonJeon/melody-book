#!/usr/bin/env python3
"""Where the melodies of a round lie among the songs, as comparison/PLAN.md says. Python 3 standard library only. It needs the songs:

  uv run --no-project --script skills/melody-book/songs.py get
  python3 comparison/places.py comparison/ROUND [--json FILE]

The round is the folder table.py reads; "kind" in cells.json names the songs a melody is set beside: one 8-bar sung section for each song of that kind.
A place is the share of those songs with a lower value, equal values counting half. The shift of a side is the distance of its mean place from 50%, in points.
The rows on runs, turns and waits came after the plan, once the 120 runs of comparison/thirty had been measured.
The songs' column gives every chord sequence the mean of its own kind of song, and averages the sequences; for sung lines it is the middle song under the same weights.
The tests flip the sign of the difference inside each chord sequence, two-sided, and count every combination of signs.
--json writes one row for each take."""
import argparse, bisect, collections, itertools, json, os, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [HERE, os.path.dirname(HERE) + '/rebuild']
import table, rebuild
from rebuild import book, songs
mean = statistics.fmean
MAIN = ('moves that stay on the same pitch', 'notes that start on a beat', 'notes on the most used pitch', 'notes in straight runs of 3 or more scale steps')
MOVES = ('moves in runs of 3 or more moves the same way, steps or jumps', 'changes of pitch that turn back', 'waits from note to note as long as the wait before'); CHORD = ('notes outside the chord', 'lines whose last note is outside the chord'); LINES = 'sung lines in 8 bars, middle value'

def moves(n):
    """the three values of MOVES, over the whole section. A repeated pitch is a move and ends a run; a run goes on over a line break; among changes of pitch, repeats are skipped; two waits are equal within .02 beat"""
    d = [(b[1] > a[1]) - (b[1] < a[1]) for a, b in zip(n, n[1:])]; c = [x for x in d if x]; w = [b[0] - a[0] for a, b in zip(n, n[1:])]
    return [k and k >= 3 for x, g in itertools.groupby(d) for m in [len(list(g))] for k in [m * bool(x)] * m], [a != b for a, b in zip(c, c[1:])], [abs(a - b) < .02 for a, b in zip(w, w[1:])]
def relations(s):
    """the values of one section, without those that have nothing to count, as the chord rows without chords; and the share of its notes that have a chord"""
    inside = [i for a, b in s.lines for i in range(a + 1, b)]; n = s.n; on = [s.on(i) for i in range(len(n))] if s.ch else []
    known = [x for x in on if x in (True, False)]; last = [on[b - 1] for a, b in s.lines if on and on[b - 1] in (True, False)]; v = lambda t: mean(map(bool, t)) if t else None
    r = zip(MAIN + CHORD + MOVES, (v([n[i][1] == n[i - 1][1] for i in inside]), v([abs(x[0] - round(x[0])) < .1 for x in n]), max(collections.Counter(x[1] for x in n).values()) / len(n), table.runs(s), v([not x for x in known]), v([not x for x in last]), *map(v, moves(n)))); return {**{k: x for k, x in r if x is not None}, LINES: len(s.lines)}, len(known) / len(n)
def songs_of(M, K):
    """the values of the first section of every song, by kind. A chord row counts a song only when 80% of its notes have a chord"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for (_, x, _, first), kinds in zip(M, K):
        if not first: continue
        r, share = relations(x)
        for k in kinds:
            for name, v in r.items():
                if name in MAIN + MOVES + (LINES,) or share >= .8: out[k][name].append(v)
    return out
def pooled(name, cells, ref):
    """what the songs have: every sequence brings its own kind, with the same weight"""
    kinds = collections.Counter(c['kind'] for c in cells.values())
    if name != LINES: return mean(mean(ref[c['kind']][name]) for c in cells.values() if ref[c['kind']][name])
    all_ = sorted((v, n / len(ref[k][name])) for k, n in kinds.items() for v in ref[k][name]); half = sum(w for _, w in all_) / 2
    return next(v for i, (v, _) in enumerate(all_) if sum(w for _, w in all_[:i + 1]) >= half - 1e-9)
def place(v, among): return (sum(x < v - 1e-9 for x in among) + .5 * sum(abs(x - v) <= 1e-9 for x in among)) / len(among)
def flip(d):
    """the share of all sign combinations whose sum lies as far from 0 as that of d. The two halves are listed apart and joined by search, so 30 differences take 2 x 32,768 sums"""
    half = len(d) // 2; m = abs(sum(d)) - 1e-9; one, two = [0.], [0.]
    for x in d[:half]: one = [a + x for a in one] + [a - x for a in one]
    for x in d[half:]: two = [a + x for a in two] + [a - x for a in two]
    two.sort(); return min(1, sum(len(two) - bisect.bisect_left(two, m - a) + bisect.bisect_right(two, -m - a) for a in one) / 2 ** len(d))

def measure(folder, where=None):
    J, cells, sides, takes = table.read(folder); every = songs.load(where or songs.FOLDER); M = songs.measured(every); K = rebuild.tags({'all': every, 'sections': M}); ref = songs_of(M, K); at = {i: x for i, (_, x, *_) in zip(songs.ids(M), M)}; T = []
    for t in takes:
        cell = cells[t['cell']]; row = {k: t[k] for k in ('writer', 'cell', 'side', 'run', 'plan', 'file')}; T.append(row); why, n = table.broken(book, os.path.join(folder, t['file']) if t['file'] else None, float(t['bar1'] or 0))
        if why: row['broken'] = why; continue
        s = book.Section(n, 8, book.chords(cell['chords']), book.key(cell['key'])); row['value'], row['notes_with_a_chord'] = relations(s); row['place'] = {k: place(v, ref[cell['kind']][k]) for k, v in row['value'].items()}
        if t['plan']: row['match'] = round(songs.met(songs.places(s), [(book.g(x[0]), x[2]) for x in at[t['plan']].n])[0], 3); row['limit'] = songs.limit(t['plan'])
    return J, cells, sides, T, ref
def show(folder, where=None):
    J, cells, sides, T, ref = measure(folder, where); P = []; row = lambda *v: P.append('| ' + ' | '.join(map(str, v)) + ' |'); head = lambda *v: (row(*v), P.append('|' + '---|' * len(v))); good = {k: [t for t in T if (t['writer'], t['side']) == k and 'broken' not in t] for k in sides}; name = lambda k: k[1] if len({w for w, _ in sides}) == 1 else f'{k[0]}, {k[1]}'
    P.append('Mean value; mean place among the songs; shift in points; takes.\n'); head('', 'songs', *map(name, sides))
    for x in MAIN + CHORD + MOVES: row(x, f'{pooled(x, cells, ref):.2f}', *[f'{mean(t["value"][x] for t in v):.2f}; {mean(t["place"][x] for t in v):.0%}; {abs(mean(t["place"][x] for t in v) - .5) * 100:.0f}; {len(v)}' if (v := [t for t in good[k] if x in t['place']]) else 'none' for k in sides])
    row(LINES, f'{pooled(LINES, cells, ref):g}', *[f'{statistics.median(t["value"][LINES] for t in good[k]):g}' if good[k] else 'none' for k in sides])
    tests = [(a, b, x) for a, b, rows in J.get('tests', []) for x in (rows if isinstance(rows, list) else MAIN + CHORD if rows else MAIN)]
    if tests:
        P.append(f'\nTests on the difference in place inside a chord sequence, first side minus second, in points. {len(tests)} tests, limit .05 / {len(tests)} = {.05 / len(tests):.4f}.\n'); head('first', 'second', '', 'sequences', 'difference', 'p', 'under the limit'); at = {(t['side'], t['cell']): t['place'] for t in reversed(T) if 'broken' not in t}
        for a, b, x in tests:
            d = [at[a, c][x] - at[b, c][x] for c in cells if x in at.get((a, c), ()) and x in at.get((b, c), ())]
            row(a, b, x, len(d), *((f'{round(mean(d) * 100) + 0:+d}', f'{(p := flip(d)):.4f}', 'yes' if p < .05 / len(tests) else 'no') if len(d) >= 6 else ('not tested', '-', '-')))
    drawn = [k for k in sides if any('match' in t for t in good[k])]
    if drawn:
        P.append('\nMatch with the song of the layout, against the limit in limits.json.\n'); head('', *map(name, drawn)); S = {k: [t for t in good[k] if 'match' in t] for k in drawn}
        row('takes over the limit', *[table.of(S[k], lambda t: t['match'] > t['limit']) for k in drawn]); row('takes whose limit is the highest one, 50%', *[table.of(S[k], lambda t: t['limit'] == .5) for k in drawn]); row('mean match (highest)', *[f'{mean(t["match"] for t in S[k]):.0%} ({max(t["match"] for t in S[k]):.0%})' for k in drawn])
    return '\n'.join(P), T
if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('round'); A.add_argument('--json'); a = A.parse_args()
    if not os.path.exists(songs.FOLDER + '/songs.json.gz'): sys.exit(f'no songs in {songs.FOLDER}; run songs.py get first')
    text, T = show(a.round); print(text)
    if a.json:
        with open(a.json, 'w', encoding='utf8') as f: json.dump(T, f, indent=1)
