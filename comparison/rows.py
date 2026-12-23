"""The rows of the comparison that came after comparison/PLAN.md, as values of one 8-bar section. comparison/places.py sets them among the songs. Python 3 standard library only.

A move goes from a note to the next one. Inside a line means that both notes stand in the same line of book.py. A step, a third and a fourth are 1, 2 and 3 or more steps of the
major scale of the key signature; a note between two scale steps counts as the lower one. A note is outside the chord when it is none of the notes of the triad at its start.
MOVES    moves over the whole section, after a remark on one melody; the first of them is the row that decides between the final versions
FIGURES  three relations that no version of the book printed when they were added, after the first 10 chord sequences; later versions print them
SILENT   19 rows that no version prints as a figure, for what else changes; one of them, the turns inside lines, is close to a figure of the version book-e
A row is missing from the result when a melody has nothing to count for it. The rows with the chord need a chord under 80% of the notes."""
import collections, itertools

MOVES = ('moves in runs of 3 or more moves the same way, steps or jumps', 'changes of pitch that turn back', 'waits from note to note as long as the wait before')
FIGURES = ('changes of pitch of a fourth or more, inside lines', 'changes of pitch of one scale step, inside lines', 'notes outside the chord that go one scale step on, among those that change the step')
SILENT = ('moves back to the pitch before last', 'turns, among pairs of changes of pitch inside lines', 'one-step moves that go down', 'moves of a fourth or more from line to line',
          *(f'notes on scale step {k}' for k in range(1, 8)), 'number of different pitches', 'notes outside the chord, among those on a beat', 'notes outside the chord, among those between beats',
          'root of the chord, among notes of the chord', 'three notes of one chord in a row, all different', 'first notes of lines outside the chord', 'notes on beat 1', 'different pairs of moves, for each pair')

def share(v):
    v = list(v); return sum(map(bool, v)) / len(v) if v else None

def moves(n):
    """MOVES. A repeated pitch is a move and ends a run; a run goes on over a line break; among changes of pitch, repeats are skipped; two waits are equal within .02 beat"""
    d = [(b[1] > a[1]) - (b[1] < a[1]) for a, b in zip(n, n[1:])]; c = [x for x in d if x]; w = [b[0] - a[0] for a, b in zip(n, n[1:])]; run = []
    for way, group in itertools.groupby(d): size = len(list(group)); run += [way != 0 and size >= 3] * size
    return share(run), share(a != b for a, b in zip(c, c[1:])), share(abs(a - b) < .02 for a, b in zip(w, w[1:]))

def later(s):
    """{row: value} of a Section of book.py"""
    n = s.n; N = len(n); starts = [a for a, _ in s.lines]; inside = [i for a, b in s.lines for i in range(a + 1, b)]; within = set(inside)
    step = {i: n[i][2] - n[i - 1][2] for i in inside}; half = {i: n[i][1] - n[i - 1][1] for i in inside}      # by scale steps, by semitones
    changed = [i for i in inside if half[i]]; pairs = [i for i in inside if i - 1 in within]; one = [i for i in changed if abs(step[i]) == 1]; beat = lambda i: abs(n[i][0] - round(n[i][0])) < .1
    v = dict(zip(MOVES, moves(n))); v[FIGURES[0]] = share(abs(step[i]) >= 3 for i in changed); v[FIGURES[1]] = share(abs(step[i]) == 1 for i in changed)
    r = [share(half[i] and n[i][1] == n[i - 2][1] for i in pairs), share((half[i] > 0) != (half[i - 1] > 0) for i in pairs if half[i] and half[i - 1]), share(step[i] < 0 for i in one), share(abs(n[a][2] - n[a - 1][2]) >= 3 for a in starts if a)]
    r += [share(x[2] % 7 == k for x in n) for k in range(7)] + [len({x[1] for x in n})]
    chord = [next((k for k, c in enumerate(s.ch) if c[0] <= x[0] + 1e-6 < c[1]), None) for x in n]; known = [i for i in range(N) if chord[i] is not None]; on = [s.on(i) for i in range(N)]
    if len(known) >= .8 * N:
        go = [step[i + 1] for i in known if not on[i] and i + 1 in within]; v[FIGURES[2]] = share(abs(d) == 1 for d in go if d)
        three = [i for i in pairs if None not in (on[i], on[i - 1], on[i - 2])]; tone = lambda i: n[i][1] % 12
        r += [share(not on[i] for i in known if beat(i)), share(not on[i] for i in known if not beat(i)), share(tone(i) == s.ch[chord[i]][2] % 12 for i in known if on[i]),
              share(on[i] and on[i - 1] and on[i - 2] and len({tone(i), tone(i - 1), tone(i - 2)}) == 3 and chord[i] == chord[i - 2] for i in three), share(not on[a] for a in starts if a in known)]
    else: r += [None] * 5
    clip = lambda i: max(-3, min(3, step[i])); r += [share(x[0] % 4 < .1 or x[0] % 4 > 3.9 for x in n), len({(clip(i - 1), clip(i)) for i in pairs}) / len(pairs) if pairs else None]
    v.update(zip(SILENT, r)); return {k: x for k, x in v.items() if x is not None}
