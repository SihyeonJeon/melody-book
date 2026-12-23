#!/usr/bin/env python3
"""The rule that chose among the final versions, computed from the files of a round. Python 3 standard library only. It needs the songs, as places.py does, and the tags.

  python3 comparison/rule.py comparison/finals

The round holds one run of each final version on each of the 30 chord sequences, and the runs without the skill. comparison/AMENDMENTS.md has the rule in words and says when each part was written.
Floor      at most 3 runs of 30 that ended with items missing or left no melody that can be read, and no melody over the copy limit.
Nearer, further   a shift smaller or larger than that of final-a by 10 points or more; a tie when both are within 10.
A final version replaces final-a when it meets the floor, is nearer on the first row of rows.MOVES with a shift of at most 15 there, is further on at most 5 of nine rows (the six
of the plan and rows.FIGURES), and is further on at most 4 of the 19 rows of rows.SILENT. Among several, the one further on the fewest of the nine; then the smaller mean shift over the
first row and the nine; then final-m, then final-n. A person's choice by ear went before this rule; the script knows nothing of it.

  python3 comparison/rule.py comparison/last

reads the second rule, for one more version, final-x, made after the first had chosen final-w. It replaces final-w when all five hold: the same floor; a shift of at most 15 on the first row; nearer than final-w on two or more of the nine rows and further on at most one; further on at most 4 of the 19;
and ten new runs of final-w, made beside those of final-x, lie 18 points or more from its first runs on the same chord sequences on fewer than three of the first ten rows. The rule also had an hour by which the reading had to exist; the script does not check it."""
import argparse, os, sys
import places, rows, table
from places import mean

FINALS = ('final-a', 'final-b', 'final-n', 'final-w', 'final-m'); AGAIN = 'final-w-again'; MARGIN = 10; GATE = rows.MOVES[0]; NINE = places.MAIN + places.CHORD + rows.FIGURES

def verdict(a, b):
    """is shift a nearer or further than shift b?"""
    if a is None or b is None: return 'none'
    if a <= MARGIN and b <= MARGIN: return 'tie'
    return 'nearer' if a <= b - MARGIN + 1e-9 else 'further' if a >= b + MARGIN - 1e-9 else 'tie'

def read(T, side, cells=None):
    """what the rule reads of the takes of one side, on all chord sequences or on those given"""
    mine = [t for t in T if t['side'] == side and (cells is None or t['cell'] in cells)]; good = [t for t in mine if 'broken' not in t]
    r = {'cells': {t['cell'] for t in mine}, 'failed': sum('broken' in t or t['finished'] == 'no' for t in mine), 'over': sum(t.get('match', 0) > t.get('limit', 1) for t in good)}
    r['shift'] = {x: abs(mean(v) - .5) * 100 if (v := [t['place'][x] for t in good if x in t['place']]) else None for x in (GATE,) + NINE + rows.SILENT}
    r['floor'] = r['failed'] <= 3 and r['over'] == 0; r['mean shift'] = mean(v for x in (GATE,) + NINE if (v := r['shift'][x]) is not None); return r

def decide(T):
    """({side: what the rule reads}, the side it chooses or None) for the takes places.measure returns"""
    R = {side: read(T, side) for side in FINALS if any(t['side'] == side for t in T)}
    first = R['final-a']; fit = []
    for side, r in R.items():
        r['verdict'] = {x: verdict(v, first['shift'][x]) for x, v in r['shift'].items()}; r['further'], r['further, silent'] = ([x for x in g if r['verdict'][x] == 'further'] for g in (NINE, rows.SILENT))
        r['replaces final-a'] = side != 'final-a' and r['floor'] and r['verdict'][GATE] == 'nearer' and r['shift'][GATE] <= 15 and len(r['further']) <= 5 and len(r['further, silent']) <= 4
        if r['replaces final-a']: fit.append((len(r['further']), round(r['mean shift'], 6), ('final-m', 'final-n').index(side) if side in ('final-m', 'final-n') else 2, side))
    return R, min(fit)[-1] if fit else 'final-a' if first['floor'] else None

def one_more(T):
    """the rule for final-x: (what it reads of both, its five points as (words, met), the version that ships or None when runs are missing)"""
    old, new = (read(T, s) for s in ('final-w', 'final-x')); new['verdict'] = {x: verdict(v, old['shift'][x]) for x, v in new['shift'].items()}; which = lambda word, group: [x for x in group if new['verdict'][x] == word]
    again = {t['cell'] for t in T if t['side'] == AGAIN}; one, two = read(T, 'final-w', again), read(T, AGAIN); new['apart'] = {x: abs(one['shift'][x] - two['shift'][x]) for x in (GATE,) + NINE if None not in (one['shift'][x], two['shift'][x])}; moved = [x for x, v in new['apart'].items() if v >= 18 - 1e-9]
    near, far, silent = which('nearer', NINE), which('further', NINE), which('further', rows.SILENT); told = lambda v: f'{len(v)}: {"; ".join(v)}' if v else '0'
    P = [(f'at most 3 runs with items missing or without a melody that can be read ({new["failed"]}), no melody over the copy limit ({new["over"]})', new['floor']), (f'shift on the first row, at most 15 ({new["shift"][GATE]:.1f})', new['shift'][GATE] <= 15), (f'nearer than final-w on two or more of the nine rows ({told(near)}), further on at most one ({told(far)})', len(near) >= 2 and len(far) <= 1),
         (f'further than final-w on at most 4 of the last 19 rows ({told(silent)})', len(silent) <= 4), (f'the ten new runs of final-w are 18 points or more from its first runs on the same sequences on fewer than three of the first ten rows ({told(moved)})', len(moved) < 3)]
    return {'final-w': old, 'final-x': new}, P, None if len(again) != 10 or len(old['cells']) != 30 or len(new['cells']) != 30 else 'final-x' if all(met for _, met in P) else 'final-w'

def show_one_more(T, cells):
    R, points, chosen = one_more(T); new = R['final-x']; P = ['Shift in points; in brackets nearer or further than final-w.\n', '|  | final-w | final-x |', '|---|---|---|']; v = lambda x: 'none' if x is None else f'{x:.0f}'
    for x in (GATE,) + NINE + rows.SILENT: P.append(f'| {x} | {v(R["final-w"]["shift"][x])} | {v(new["shift"][x])}' + (f' ({new["verdict"][x]})' if new['verdict'][x] in ('nearer', 'further') else '') + ' |')
    P += [f'| mean shift over the first ten rows | {R["final-w"]["mean shift"]:.1f} | {new["mean shift"]:.1f} |', ''] + [f'{i}. {words}: {"yes" if met else "no"}' for i, (words, met) in enumerate(points, 1)] + ['', f'The rule chooses: {chosen}.' if chosen else 'The rule is for 30 runs of each and ten more of final-w; this round has fewer.', '']
    at = {(t['side'], t['cell']): t['place'] for t in T if 'broken' not in t}; P += ['Difference in place inside a chord sequence, final-x minus final-w, in points, with the share of all sign combinations that lie as far from 0. No test was fixed for this round.\n', '|  | sequences | difference | p |', '|---|---|---|---|']
    for x in (GATE,) + NINE:
        d = [at['final-x', c][x] - at['final-w', c][x] for c in cells if x in at.get(('final-x', c), ()) and x in at.get(('final-w', c), ())]; P.append(f'| {x} | {len(d)} | {round(mean(d) * 100) + 0:+d} | {places.flip(d):.4f} |')
    return '\n'.join(P), R, chosen

def show(folder, where=None):
    J, cells, sides, T, ref = places.measure(folder, where); P = []; row = lambda *v: P.append('| ' + ' | '.join(map(str, v)) + ' |'); head = lambda *v: (row(*v), P.append('|' + '---|' * len(v))); yes = lambda x: 'yes' if x else 'no'
    if any(t['side'] == 'final-x' for t in T): return show_one_more(T, cells)
    R, chosen = decide(T)
    if len(cells) != 30 or any(len(r['cells']) != 30 for r in R.values()): return 'The rule is for 30 chord sequences with one run of each final version on every one; this round has fewer: ' + ', '.join(f'{s} {len(r["cells"])}' for s, r in R.items()) + '.', R, None
    P.append('Shift in points; in brackets nearer or further than final-a.\n'); head('', *R)
    for x in (GATE,) + NINE + rows.SILENT: row(x, *[('none' if r['shift'][x] is None else f'{r["shift"][x]:.0f}') + (f' ({r["verdict"][x]})' if r['verdict'][x] in ('nearer', 'further') else '') for r in R.values()])
    P.append(''); head('the rule', *R); row('runs with items missing or without a melody that can be read, at most 3', *[r['failed'] for r in R.values()]); row('melodies over the copy limit, none', *[r['over'] for r in R.values()])
    but = lambda f: ['-' if s == 'final-a' else f(r) for s, r in R.items()]
    row('nearer than final-a on the first row', *but(lambda r: yes(r['verdict'][GATE] == 'nearer'))); row('shift on the first row, at most 15', *[f'{r["shift"][GATE]:.1f}' for r in R.values()])
    row('further than final-a on the nine rows after it, at most 5', *but(lambda r: len(r['further']))); row('further than final-a on the last 19 rows, at most 4', *but(lambda r: len(r['further, silent']))); row('mean shift over the first ten rows', *[f'{r["mean shift"]:.1f}' for r in R.values()]); row('replaces final-a', *but(lambda r: yes(r['replaces final-a'])))
    P.append(f'\nThe rule chooses: {chosen or "none of them"}.')
    if chosen:
        plain = [t for t in T if t['side'] == 'plain' and 'broken' not in t]; base = {x: abs(mean(t['place'][x] for t in plain if x in t['place']) - .5) * 100 for x in R[chosen]['shift']}; worse = [x for x, v in R[chosen]['shift'].items() if verdict(v, base[x]) == 'further']
        P.append(f'Rows on which {chosen} is further than final-a: {"; ".join(R[chosen]["further"] + R[chosen]["further, silent"]) or "none"}.\nRows on which {chosen} is further from the songs than the melodies without the skill: {"; ".join(worse) or "none"}.')
    others = [s for s in R if s != 'final-a']; P.append(''); P.extend(places.tests([(s, 'plain', GATE) for s in R] + [(s, 'final-a', GATE) for s in others], T, cells)); P.append(''); P.extend(places.tests([('final-a', 'plain', x) for x in NINE[:5]], T, cells))
    return '\n'.join(P), R, chosen

if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('round'); a = A.parse_args()
    if not os.path.exists(places.songs.FOLDER + '/songs.json.gz'): sys.exit(f'no songs in {places.songs.FOLDER}; run songs.py get first')
    print(show(a.round)[0])
