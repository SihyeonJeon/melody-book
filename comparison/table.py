#!/usr/bin/env python3
"""Prints the comparison table of a round from the MIDI files in it. Python 3 standard library only.

  python3 comparison/table.py comparison/ROUND [--takes]

A round is a folder with
  cells.json   {"cells": [{"id", "key", "chords", "tempo", "kind"}...]}; optional "book": a folder with the book the round used
  takes.csv    writer,cell,side,run,bar1,plan,file     side is "plain" or "skill"; plan is empty for the plain side;
                                                        bar1 = beats of the file before bar 1
--takes adds one line per take. Every number is a count over the files listed, with the number of files it was counted on.
The tests behind the cards and the layout items are the ones in the skill's book.py; no model is asked."""
import argparse, collections, contextlib, csv, importlib.util, io, json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NONE = 'does not arise'    # book.py's words for a card whose question has no answer in this take
SKILL_BOOK = os.path.join(os.path.dirname(HERE), 'skills', 'melody-book', 'book')

def load_book(folder):
    spec = importlib.util.spec_from_file_location('book', os.path.join(folder, 'book.py'))
    m = importlib.util.module_from_spec(spec); sys.dont_write_bytecode = True; spec.loader.exec_module(m); return m

def measure(book, path, cell, bar1, plan):
    """what book.py check says about one file, as data; {'error': text} when it cannot be read"""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out): book.check(path, plan or None, cell['key'], cell['chords'], bar1)
    except SystemExit as e: return {'error': str(e).replace(path, '').strip(' :')}
    except (OSError, IndexError, ZeroDivisionError) as e: return {'error': f'not readable as MIDI ({type(e).__name__})'}
    text = out.getvalue(); r = {'straight': straight(book, path, cell, bar1)}; head, _, tail = text.partition('\nPlan ')
    r.update(notes=int(re.match(r'(\d+) notes', text)[1]), lines=int(re.search(r'notes, (\d+) line', text)[1]))
    r['cards'] = {n: v for n, v in re.findall(rf'^  (.+): (found|not found|{NONE})$', head, re.M)}
    if plan:
        rows = tail.split('\n')[1:]
        r['plan_lines'] = int(re.search(r'lines: (\d+) in the plan', tail)[1])
        r['items'] = [v for row in rows for v in re.findall(r': (found|not found)(?=;|$)', row)]
        r['missing'] = [row.strip() for row in rows if 'not found' in row]
        r['extra'] = [row.strip() for row in rows if row.startswith('  returns the plan does not have')]
    return r

def straight(book, path, cell, bar1):
    """share of the notes that stand in a run of three or more neighbouring scale steps in one direction, inside a line"""
    n = [(t - bar1, p) for t, p in book.midi(path)]; s = book.Section([x for x in n if -4 <= x[0] < 32], 8, (), book.key(cell['key']))
    long = 0
    for a, b in s.lines:
        d = [y[2] - x[2] for x, y in zip(s.n[a:b], s.n[a + 1:b])]; size = [1] * (b - a); i = 0
        while i < len(d):
            j = i + 1
            if abs(d[i]) == 1:
                while j < len(d) and d[j] == d[i]: j += 1
                for k in range(i, j + 1): size[k] = max(size[k], j - i + 1)
            i = j
        long += sum(x >= 3 for x in size)
    return long / len(s.n)

def of(rows, test):
    return f'{sum(map(test, rows))} of {len(rows)}'

def table(folder, each=False):
    J = json.load(open(os.path.join(folder, 'cells.json'), encoding='utf8')); cells = {c['id']: c for c in J['cells']}
    where = os.path.join(folder, J['book']) if J.get('book') else SKILL_BOOK
    book = load_book(where); C = json.load(open(os.path.join(where, 'cards.json'), encoding='utf8'))
    names = [c['name'] for G in C['findings'] for c in G['cards']]; T = []
    for t in csv.DictReader(open(os.path.join(folder, 'takes.csv'), encoding='utf8')):
        t.update(measure(book, os.path.join(folder, t['file']), cells[t['cell']], float(t['bar1'] or 0), t['plan'])); T.append(t)
    G = collections.defaultdict(list)
    for t in T: G[t['writer'], t['side']].append(t)
    good = {k: [t for t in v if 'error' not in t] for k, v in G.items()}; cols = sorted(G)
    P = []; row = lambda *v: P.append('| ' + ' | '.join(map(str, v)) + ' |')
    head = lambda *v: (row(*v), P.append('|' + '---|' * len(v)))
    P.append(f'{len(cells)} chord sequences, {len(T)} takes.\n')
    head('', *[f'{w}, {s}' for w, s in cols])
    row('takes read', *[f'{len(good[k])} of {len(G[k])}' for k in cols])
    med = lambda v: f'{statistics.median(v):.1f}' if v else '-'
    span = lambda v: f'{med(v)} ({min(v):.1f} to {max(v):.1f})' if v else '-'
    row('notes a bar, middle value (lowest to highest)', *[span([t['notes'] / 8 for t in good[k]]) for k in cols])
    row('lines in 8 bars, middle value (lowest to highest)', *[span([float(t['lines']) for t in good[k]]) for k in cols])
    row('notes in straight runs of 3 or more scale steps, mean of the takes', *[f'{statistics.mean(t["straight"] for t in good[k]):.0%}' if good[k] else '-' for k in cols])
    P.append('\nTakes that show each card:\n')
    head('card', *[f'{w}, {s}' for w, s in cols])
    for n in names: row(n, *[of([t for t in good[k] if t['cards'].get(n, NONE) != NONE], lambda t: t['cards'][n] == 'found') for k in cols])
    skill = [k for k in cols if any(t['plan'] for t in G[k])]
    if skill:
        P.append('\nDoes the take follow the layout it named?\n')
        head('', *[f'{w}, {s}' for w, s in skill]); S = {k: [t for t in good[k] if t['plan']] for k in skill}
        row('takes with every item found', *[of(S[k], lambda t: not t['missing']) for k in skill])
        row('items found', *[(lambda v: f'{v.count("found")} of {len(v)}')([x for t in S[k] for x in t['items']]) for k in skill])
        row('takes with as many lines as the layout', *[of(S[k], lambda t: t['lines'] == t['plan_lines']) for k in skill])
        row('takes with a returning bar the layout lacks', *[of(S[k], lambda t: bool(t['extra'])) for k in skill])
    for w in sorted({w for w, _ in cols}):
        a, b = ({c: [t for t in good.get((w, s), []) if t['cell'] == c] for c in cells} for s in ('plain', 'skill'))
        pairs = [(a[c][0], b[c][0]) for c in cells if a[c] and b[c]]
        if not pairs: continue
        P.append(f'\n{w}, same chords, first plain take against first skill take, {len(pairs)} pairs:\n')
        head('card', 'skill only', 'plain only', 'both', 'neither')
        for n in names:
            v = collections.Counter((x['cards'].get(n) == 'found', y['cards'].get(n) == 'found') for x, y in pairs)
            row(n, *[f'{v[k]} of {len(pairs)}' for k in ((False, True), (True, False), (True, True), (False, False))])
    bad = [t for t in T if 'error' in t]
    if bad:
        P.append('\nNot counted:\n'); P += [f'- {t["file"]}: {t["error"]}' for t in bad]
    if each:
        P.append('\nEach take:\n'); head('writer', 'chords', 'side', 'run', 'notes a bar', 'lines', 'layout', 'items found', 'cards')
        for t in T:
            if 'error' not in t: row(t['writer'], t['cell'], t['side'], t['run'], f'{t["notes"] / 8:.2f}', t['lines'], t['plan'] or '-', f'{t["items"].count("found")} of {len(t["items"])}' if t['plan'] else '-', ', '.join(n for n in names if t['cards'].get(n) == 'found') or 'none')
    return '\n'.join(P)

if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('round'); A.add_argument('--takes', action='store_true'); a = A.parse_args()
    print(table(a.round, a.takes))
