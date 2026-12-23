#!/usr/bin/env python3
"""Prints the comparison table of a round from the MIDI files in it. Python 3 standard library only.

  python3 comparison/table.py comparison/ROUND [--takes]

A round is a folder with
  cells.json   {"cells": [{"id", "key", "chords", "tempo", "kind"}...]}; optional "books": {side: tag}, for a side whose layouts
               came from the book at another tag of this repository; optional "shown": {side: words}, for a figure of the layout
               that side prints and leaves out of its items; optional "tests" for places.py: [side, side, rows]
               for each comparison, rows 0 for the four main ones, 1 for the two chord rows as well, or a list of names
  takes.csv    writer,cell,side,run,bar1,plan,file     side is "plain" or a name for a version of the skill; plan is empty for
               the plain side; bar1 = beats of the file before bar 1; file is empty when the run left none. More columns may
               follow: finished (yes when the last check found every item, no when it did not), checks, seconds, and the tokens and
               dollars OpenClaw reported
--takes adds one line per take. Every number is a count over the files listed, with the number of files it was counted on.
The cards are tested with the skill's book.py, the layout items with the book.py of the side; no model is asked."""
import argparse, collections, contextlib, csv, importlib.util, io, json, os, re, statistics, subprocess, sys, tarfile, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
NONE = 'does not arise'    # book.py's words for a card whose question has no answer in this take
SKILL_BOOK = os.path.join(os.path.dirname(HERE), 'skills', 'melody-book', 'book')

def load_book(folder):
    spec = importlib.util.spec_from_file_location('book', os.path.join(folder, 'book.py'))
    m = importlib.util.module_from_spec(spec); sys.dont_write_bytecode = True; spec.loader.exec_module(m); return m

def book_at(tag, folder):
    """the book of another tag, taken out of the repository's history into folder"""
    p = subprocess.run(['git', '-C', os.path.dirname(HERE), 'archive', tag, 'skills/melody-book/book'], capture_output=True)
    if p.returncode: sys.exit(f'the book at tag {tag} is needed; run this inside a git clone that has the tags')
    with tarfile.open(fileobj=io.BytesIO(p.stdout)) as t: t.extractall(folder, **({'filter': 'data'} if hasattr(tarfile, 'data_filter') else {}))
    return load_book(os.path.join(folder, 'skills', 'melody-book', 'book'))

def limits_at(tag):
    """{layout: the match that 99 in 100 random melodies stayed at} of another tag, or of the files as they are now"""
    path = 'skills/melody-book/limits.json'
    if tag is None:
        with open(os.path.join(os.path.dirname(HERE), path), encoding='utf8') as f: return json.load(f)['p99']
    p = subprocess.run(['git', '-C', os.path.dirname(HERE), 'show', f'{tag}:{path}'], capture_output=True)
    if p.returncode: sys.exit(f'the limits at tag {tag} are needed; run this inside a git clone that has the tags')
    return json.loads(p.stdout)['p99']

def read(folder):
    """(cells.json, its cells by id, the sides in the order of takes.csv, the takes)"""
    with open(os.path.join(folder, 'cells.json'), encoding='utf8') as f: J = json.load(f)
    with open(os.path.join(folder, 'takes.csv'), encoding='utf8') as f: T = list(csv.DictReader(f))
    return J, {c['id']: c for c in J['cells']}, sorted(dict.fromkeys((t['writer'], t['side']) for t in T), key=lambda k: (k[1] != 'plain', k[1], k[0])), T

def starts(path):
    """every note start of a file as (beat, pitch), notes that start together included"""
    with open(path, 'rb') as f: d = f.read()
    if d[:8] != b'MThd\0\0\0\6': raise ValueError
    beat = int.from_bytes(d[12:14], 'big'); i = 8 + int.from_bytes(d[4:8], 'big'); out = []
    def number(i):
        v = 0
        while True:
            v = v << 7 | d[i] & 127; i += 1
            if d[i - 1] < 128: return v, i
    while i + 8 <= len(d):
        end = i + 8 + int.from_bytes(d[i + 4:i + 8], 'big'); track = d[i:i + 4] == b'MTrk'; i += 8; now = 0; status = None
        while track and i < end:
            v, i = number(i); now += v
            if d[i] in (255, 240, 247): v, i = number(i + 1 + (d[i] == 255)); i += v; continue
            if d[i] >= 128: status = d[i]; i += 1
            if status is None: raise ValueError
            if max(d[i:i + (1 if status >> 4 in (12, 13) else 2)]) > 127: raise ValueError
            if status >> 4 == 9 and status & 15 != 9 and d[i + 1]: out.append((now / beat, d[i]))
            i += 1 if status >> 4 in (12, 13) else 2
        i = end
    return sorted(out)

def broken(book, path, bar1):
    """(why a take is left out, None) or (None, its notes in beats from bar 1)"""
    if not path or not os.path.exists(path): return 'no file', None
    try: n = [(t - bar1, p) for t, p in starts(path)]
    except (IndexError, ValueError, ZeroDivisionError): return 'cannot be read', None
    if len(n) < 6: return 'fewer than 6 notes', None
    if len({t for t, _ in n}) < len(n): return 'two notes with the same start', None
    if n[-1][0] >= 32 - 1e-6: return 'a note starts after bar 8', None
    if n[0][0] < -2 - 1e-6: return 'a note more than two beats before bar 1', None
    return None, n

def checked(book, *a):
    """what book.py check prints"""
    out = io.StringIO()
    with contextlib.redirect_stdout(out): book.check(*a)
    return out.getvalue()

def measure(book, path, cell, bar1, plan, mine=None, shown=None):
    """what book.py check says about one file, as data; {'error': text} when it is left out. mine: the book its layout came from; shown: the words of a figure that side prints without counting it"""
    why, n = broken(book, path, bar1)
    if why: return {'error': why}
    text = checked(book, path, None, cell['key'], cell['chords'], bar1)
    r = {'straight': runs(book.Section(n, 8, (), book.key(cell['key']))), 'notes': int(re.match(r'(\d+) notes', text)[1]), 'lines': int(re.search(r'notes, (\d+) line', text)[1])}
    r['cards'] = {n: v for n, v in re.findall(rf'^  (.+): (found|not found|{NONE})$', text, re.M)}
    if plan:
        tail = checked(mine or book, path, plan, cell['key'], cell['chords'], bar1).partition('\nPlan ')[2]; rows = [x for x in tail.split('\n')[1:] if not (shown and shown in x)]
        r['plan_lines'] = int(re.search(r'lines: (\d+) in the plan', tail)[1])
        r['items'] = [v for row in rows for v in re.findall(r': (found|not found)(?=;|$)', row)]
        r['missing'] = [row.strip() for row in rows if 'not found' in row]
        r['extra'] = [row.strip() for row in rows if row.startswith('  returns the plan does not have')]
    return r

def runs(s):
    """share of the notes that stand in a run of three or more neighbouring scale steps in one direction, inside a line"""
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
    J, cells, cols, T = read(folder); book = load_book(SKILL_BOOK); books = {}
    with open(os.path.join(SKILL_BOOK, 'cards.json'), encoding='utf8') as f: rates = {c['name']: c['rates'] for G in json.load(f)['findings'] for c in G['cards']}; names = list(rates)
    with tempfile.TemporaryDirectory() as d:
        for side, tag in J.get('books', {}).items(): books[side] = book_at(tag, os.path.join(d, tag))
        for t in T: t.update(measure(book, t['file'] and os.path.join(folder, t['file']), cells[t['cell']], float(t['bar1'] or 0), t['plan'], books.get(t['side']), J.get('shown', {}).get(t['side'])))
    G = collections.defaultdict(list)
    for t in T: G[t['writer'], t['side']].append(t)
    good = {k: [t for t in v if 'error' not in t] for k, v in G.items()}
    P = []; row = lambda *v: P.append('| ' + ' | '.join(map(str, v)) + ' |')
    head = lambda *v: (row(*v), P.append('|' + '---|' * len(v)))
    P.append(f'{len(cells)} chord sequences, {len(T)} takes.\n')
    head('', *[f'{w}, {s}' for w, s in cols])
    row('takes read', *[f'{len(good[k])} of {len(G[k])}' for k in cols])
    told = lambda k, name: [t[name] for t in G[k] if t.get(name)]
    if any(told(k, 'finished') for k in cols): row('runs whose last check found every item', *[f'{told(k, "finished").count("yes")} of {len(told(k, "finished"))}' if told(k, 'finished') else '-' for k in cols])
    for name, words in (('checks', 'versions checked, all layouts of a run together, middle value (lowest to highest)'), ('seconds', 'seconds a run, middle value (lowest to highest)')):
        if any(told(k, name) for k in cols): row(words, *[(lambda v: f'{statistics.median(v):g} ({min(v):g} to {max(v):g})' if v else '-')([float(x) for x in told(k, name)]) for k in cols])
    med = lambda v: f'{statistics.median(v):.1f}' if v else '-'
    span = lambda v: f'{med(v)} ({min(v):.1f} to {max(v):.1f})' if v else '-'
    row('notes a bar, middle value (lowest to highest)', *[span([t['notes'] / 8 for t in good[k]]) for k in cols])
    row('lines in 8 bars, middle value (lowest to highest)', *[span([float(t['lines']) for t in good[k]]) for k in cols])
    row('notes in straight runs of 3 or more scale steps, mean of the takes', *[f'{statistics.mean(t["straight"] for t in good[k]):.0%}' if good[k] else '-' for k in cols])
    kinds = [c.get('kind') for c in cells.values()]; songs = all(kinds)
    P.append('\nTakes that show each card' + '; for the songs, every sequence brings the rate of its own kind' * songs + ':\n')
    head('card', *['songs'] * songs, *[f'{w}, {s}' for w, s in cols])
    for n in names: row(n, *([f'{statistics.mean(v):.0%}' if (v := [rates[n][k][0] for k in kinds if k in rates[n]]) else '-'] if songs else []), *[of([t for t in good[k] if t['cards'].get(n, NONE) != NONE], lambda t: t['cards'][n] == 'found') for k in cols])
    skill = [k for k in cols if any(t['plan'] for t in G[k])]
    if skill:
        P.append('\nDoes the take follow the layout it named?\n')
        head('', *[f'{w}, {s}' for w, s in skill]); S = {k: [t for t in good[k] if t['plan']] for k in skill}
        row('takes with every item found', *[of(S[k], lambda t: not t['missing']) for k in skill])
        row('items found', *[(lambda v: f'{v.count("found")} of {len(v)}')([x for t in S[k] for x in t['items']]) for k in skill])
        row('takes with as many lines as the layout', *[of(S[k], lambda t: t['lines'] == t['plan_lines']) for k in skill])
        row('takes with a returning bar the layout lacks', *[of(S[k], lambda t: bool(t['extra'])) for k in skill])
    for w, side in [k for k in cols if k[1] != 'plain']:
        first = lambda s: {t['cell']: t for t in reversed(good.get((w, s), []))}
        a, b = first('plain'), first(side); pairs = [(a[c], b[c]) for c in cells if c in a and c in b]
        if not pairs: continue
        P.append(f'\n{w}, same chords, first plain take against first {side} take, {len(pairs)} pairs:\n')
        head('card', f'{side} only', 'plain only', 'both', 'neither')
        for n in names:
            v = collections.Counter((x['cards'].get(n) == 'found', y['cards'].get(n) == 'found') for x, y in pairs)
            row(n, *[f'{v[k]} of {len(pairs)}' for k in ((False, True), (True, False), (True, True), (False, False))])
    bad = [t for t in T if 'error' in t]
    if bad:
        P.append('\nNot counted:\n'); P += [f'- {t["file"] or t["side"] + " " + t["cell"]}: {t["error"]}' for t in bad]
    if each:
        P.append('\nEach take:\n'); head('writer', 'chords', 'side', 'run', 'notes a bar', 'lines', 'layout', 'items found', 'cards')
        for t in T:
            if 'error' not in t: row(t['writer'], t['cell'], t['side'], t['run'], f'{t["notes"] / 8:.2f}', t['lines'], t['plan'] or '-', f'{t["items"].count("found")} of {len(t["items"])}' if t['plan'] else '-', ', '.join(n for n in names if t['cards'].get(n) == 'found') or 'none')
    return '\n'.join(P)

if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('round'); A.add_argument('--takes', action='store_true'); a = A.parse_args()
    print(table(a.round, a.takes))
