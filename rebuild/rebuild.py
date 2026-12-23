#!/usr/bin/env python3
"""Measures the book again from the three corpora and compares it with the files in the skill.

  uv run --no-project --script skills/melody-book/songs.py get      downloads the corpora
  python3 rebuild/rebuild.py                                        prints what is the same and what differs

Rebuilt: every layout with its id, kinds and section name; the number of songs in every kind; the rate of every card in every kind.
Left out: the agent's column, whose files are private, and the sentences on shuffled bars and on differences between kinds, which come from random draws."""
import collections, json, os, sys
SKILL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'skills', 'melody-book'); sys.dont_write_bytecode = True; sys.path[:0] = [SKILL, SKILL + '/book']
import book, songs

def tags(M):
    """the kinds of each section: its corpus, decade or tempo for the song's first section, and its role"""
    tempo = sorted(s['tempo'] for s in M['all'] if s['body'] == 'pop909'); at = lambda q: (lambda x: tempo[int(x)] + (x % 1) * (tempo[min(int(x) + 1, len(tempo) - 1)] - tempo[int(x)]))(q / 100 * (len(tempo) - 1)); low, high = at(33.3), at(66.7); out = []
    for s, x, role, first in M['sections']:
        b, y = s['body'], s.get('year')
        if b == 'rs200': t = 'to-1959' if y < 1960 else '1960s' if y < 1970 else '1970s' if y < 1980 else '1980-on'
        elif b == 'cantopop': t = '2000s' if y < 2010 else '2010-2020'
        else: t = 'slow' if s['tempo'] <= low else 'fast' if s['tempo'] >= high else 'middle'
        out.append(([b, f'{b}/{t}'] if first else []) + ([f'{b}/{role}'] if role != 'section' else []))
    n = collections.Counter(k for v in out for k in v); return [[k for k in v if n[k] >= 10] for v in out]
def compare(folder):
    every = songs.load(folder); S = songs.measured(every); K = tags({'all': every, 'sections': S}); D = json.loads(json.dumps([book.layout(x) for _, x, *_ in S])); load = lambda n: json.load(open(f'{SKILL}/book/{n}', encoding='utf8'))
    plans = {p['id']: p for p in load('plans.json')['plans']}; same = 0; differs = []
    for i, (s, x, role, _), kinds, y in zip(songs.ids(S), S, K, D):
        p = plans.get(i, {}); ok = all(p.get(k) == v for k, v in y.items()) and p.get('section') == role and sorted(p.get('kinds', [])) == sorted(kinds)
        if ok and 'notes' in p: ok = {k: v for k, v in json.loads(json.dumps(book.notes_of(x))).items() if k in p['notes'] and k != 'per_line'} == {k: v for k, v in p['notes'].items() if k != 'per_line'} and [q[0] for q in p['notes'].get('per_line', [])] == [q[0] for q in book.notes_of(x).get('per_line', [])]
        same += ok
        if not ok: differs.append(f'layout {i}')
    r = {'layouts': (same, len(plans))}; n = collections.Counter(k for v in K for k in v); J = {k['kind']: k['songs'] for k in load('kinds.json')['kinds']}; r['kinds'] = (sum(n[k] == v for k, v in J.items()), len(J)); good = total = 0
    for G in load('cards.json')['findings']:
        for c in G['cards']:
            for k, (rate, count) in c['rates'].items():
                v = [bool(t) for (_, x, *_), q in zip(S, K) if k in q and (t := book.TESTS[c['id']](x)) is not None]; ok = len(v) == count and abs(sum(v) / len(v) - rate) < .00051; good += ok; total += 1
                if not ok: differs.append(f'{c["id"]} in {k}: {sum(v)} of {len(v)}, shipped {rate} of {count}')
    refused = sum(songs.met(songs.places(x), [(book.g(z[0]), z[2]) for z in x.n])[0] > songs.limit(i) for i, (_, x, *_) in zip(songs.ids(S), S)); r['refused'] = (refused, len(S))
    r['rates'] = (good, total); r['differs'] = differs; return r
if __name__ == '__main__':
    if len(sys.argv) > 1: sys.exit(__doc__)
    if not os.path.exists(songs.FOLDER + '/songs.json.gz'): sys.exit(f'no songs in {songs.FOLDER}; run songs.py get first')
    r = compare(songs.FOLDER); print(f'layouts: {r["layouts"][0]} of {r["layouts"][1]} the same\nkinds: {r["kinds"][0]} of {r["kinds"][1]} with the same number of songs\ncard rates: {r["rates"][0]} of {r["rates"][1]} the same\nlayouts that refuse their own song: {r["refused"][0]} of {r["refused"][1]}'); print('\n'.join(r['differs'][:20]))
