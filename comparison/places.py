#!/usr/bin/env python3
"""Where the melodies of a round lie among the songs, as comparison/PLAN.md says. Python 3 standard library only. It needs the songs:

  uv run --no-project --script skills/melody-book/songs.py get
  python3 comparison/places.py comparison/ROUND [--json FILE]

The round is the folder table.py reads; "kind" in cells.json names the songs a melody is set beside: one 8-bar sung section for each song of that kind.
A place is the share of those songs with a lower value, equal values counting half. The shift of a side is the distance of its mean place from 50%, in points.
The tests flip the sign of the difference inside each chord sequence, two-sided: every combination for 14 sequences or fewer, 20,000 random ones for more.
--json writes one row for each take."""
import argparse, collections, itertools, json, os, random, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [HERE, os.path.dirname(HERE) + '/rebuild']
import table, rebuild
from rebuild import book, songs
mean = statistics.fmean
MAIN = ('moves that stay on the same pitch', 'notes that start on a beat', 'notes on the most used pitch', 'notes in straight runs of 3 or more scale steps')
CHORD = ('notes outside the chord', 'lines whose last note is outside the chord')

def relations(s):
    """the values of one section, without those that have nothing to count, as the chord rows without chords; and the share of its notes that have a chord"""
    inside = [i for a, b in s.lines for i in range(a + 1, b)]; n = s.n; on = [s.on(i) for i in range(len(n))] if s.ch else []
    known = [x for x in on if x in (True, False)]; last = [on[b - 1] for a, b in s.lines if on and on[b - 1] in (True, False)]; v = lambda t: mean(map(bool, t)) if t else None
    r = zip(MAIN + CHORD, (v([n[i][1] == n[i - 1][1] for i in inside]), v([abs(x[0] - round(x[0])) < .1 for x in n]), max(collections.Counter(x[1] for x in n).values()) / len(n), table.runs(s), v([not x for x in known]), v([not x for x in last]))); return {k: x for k, x in r if x is not None}, len(known) / len(n)
def songs_of(M, K):
    """the values of the first section of every song, by kind. A chord row counts a song only when 80% of its notes have a chord"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for (_, x, _, first), kinds in zip(M, K):
        if not first: continue
        r, share = relations(x)
        for k in kinds:
            for name, v in r.items():
                if name in MAIN or share >= .8: out[k][name].append(v)
    return out
def place(v, among): return (sum(x < v - 1e-9 for x in among) + .5 * sum(abs(x - v) <= 1e-9 for x in among)) / len(among)
def flip(d, tries=20000):
    m = abs(sum(d)) - 1e-9
    if len(d) <= 14: return mean(abs(sum(x * s for x, s in zip(d, signs))) >= m for signs in itertools.product((1, -1), repeat=len(d)))
    R = random.Random(20261224); return (1 + sum(abs(sum(x if (bits >> i) & 1 else -x for i, x in enumerate(d))) >= m for bits in (R.getrandbits(len(d)) for _ in range(tries)))) / (tries + 1)

def measure(folder, where=None):
    J, cells, sides, takes = table.read(folder); every = songs.load(where or songs.FOLDER); M = songs.measured(every); K = rebuild.tags({'all': every, 'sections': M}); ref = songs_of(M, K); at = {i: x for i, (_, x, *_) in zip(songs.ids(M), M)}; T = []
    for t in takes:
        cell = cells[t['cell']]; row = {k: t[k] for k in ('writer', 'cell', 'side', 'run', 'plan', 'file')}; T.append(row); why, n = table.broken(book, os.path.join(folder, t['file']) if t['file'] else None, float(t['bar1'] or 0))
        if why: row['broken'] = why; continue
        s = book.Section(n, 8, book.chords(cell['chords']), book.key(cell['key'])); row['value'], row['notes_with_a_chord'] = relations(s); row['place'] = {k: place(v, ref[cell['kind']][k]) for k, v in row['value'].items()}
        if t['plan']: row['match'] = round(songs.met(songs.places(s), [(book.g(x[0]), x[2]) for x in at[t['plan']].n])[0], 3); row['limit'] = songs.limit(t['plan'])
    return J, cells, sides, T
def show(folder, where=None):
    J, cells, sides, T = measure(folder, where); P = []; row = lambda *v: P.append('| ' + ' | '.join(map(str, v)) + ' |'); head = lambda *v: (row(*v), P.append('|' + '---|' * len(v))); good = {k: [t for t in T if (t['writer'], t['side']) == k and 'broken' not in t] for k in sides}; name = lambda k: k[1] if len({w for w, _ in sides}) == 1 else f'{k[0]}, {k[1]}'
    P.append('Mean value; mean place among the songs; shift in points; takes.\n'); head('', *map(name, sides))
    for x in MAIN + CHORD: row(x, *[f'{mean(t["value"][x] for t in v):.2f}; {mean(t["place"][x] for t in v):.0%}; {abs(mean(t["place"][x] for t in v) - .5) * 100:.0f}; {len(v)}' if (v := [t for t in good[k] if x in t['place']]) else 'none' for k in sides])
    tests = [(a, b, x) for a, b, chord in J.get('tests', []) for x in (MAIN + CHORD if chord else MAIN)]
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
