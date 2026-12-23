"""The rule for the final versions, on made-up places; and README.md and AMENDMENTS.md against what the scripts compute from the files, which needs the songs (MELODY_BOOK_SONGS) and the tags. Standard library only."""
import csv, os, re, statistics, subprocess, sys, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE) + '/comparison']
import places, rows, rule
ROOT = os.path.dirname(HERE); SHIPS = 'final-w'
ROUND = 'comparison/' + ('last' if SHIPS == 'final-x' else 'finals'); OTHER = 'final-w' if SHIPS == 'final-x' else 'final-n'
def takes(side, shift, failed=0, over=0):
    """30 takes whose place is 50% plus the shift of each row; a row that is not given has 30"""
    return [{'side': side, 'cell': i, 'finished': 'no' if i < failed else 'yes', 'match': .4 if i < over else .2, 'limit': .3, 'place': {x: .5 + shift.get(x, 30) / 100 for x in (rule.GATE,) + rule.NINE + rows.SILENT}} for i in range(30)]
A = takes('final-a', {}); GOOD = {rule.GATE: 5}
class Rule(unittest.TestCase):
    def chosen(self, *more): return rule.decide(A + sum(more, []))[1]
    def test_nearer_and_further(self):
        self.assertEqual([rule.verdict(a, b) for a, b in ((0, 10), (10, 0), (5, 15), (15, 5), (14, 5), (30, 21), (None, 3))], ['tie', 'tie', 'nearer', 'further', 'tie', 'tie', 'none'])
    def test_each_condition(self):
        n, s = rule.NINE, rows.SILENT; self.assertEqual((len(n), len(s)), (9, 19)); self.assertEqual(self.chosen(takes('final-b', GOOD)), 'final-b')
        for shift, failed, over, want in ((GOOD, 3, 0, 'b'), (GOOD, 4, 0, 'a'), (GOOD, 0, 1, 'a'), ({rule.GATE: 14.9}, 0, 0, 'b'), ({rule.GATE: 16}, 0, 0, 'a'), ({}, 0, 0, 'a'),
                                          ({**GOOD, **{x: 45 for x in n[:5]}}, 0, 0, 'b'), ({**GOOD, **{x: 45 for x in n[:6]}}, 0, 0, 'a'), ({**GOOD, **{x: 45 for x in s[:4]}}, 0, 0, 'b'), ({**GOOD, **{x: 45 for x in s[:5]}}, 0, 0, 'a')):
            self.assertEqual(self.chosen(takes('final-b', shift, failed, over)), 'final-' + want, (shift, failed, over))
    def test_among_several(self):
        n = rule.NINE; self.assertEqual(self.chosen(takes('final-b', {**GOOD, n[0]: 45}), takes('final-n', {**GOOD, n[0]: 45, n[1]: 45})), 'final-b'); self.assertEqual(self.chosen(takes('final-b', {**GOOD, n[0]: 20}), takes('final-n', GOOD)), 'final-b')
        self.assertEqual(self.chosen(takes('final-w', GOOD), takes('final-n', GOOD), takes('final-m', GOOD)), 'final-m'); self.assertEqual(self.chosen(takes('final-w', GOOD), takes('final-n', GOOD)), 'final-n')
    def test_when_final_a_misses_the_floor(self):
        bad = takes('final-a', {}, 4); self.assertEqual(rule.decide(bad + takes('final-n', GOOD))[1], 'final-n'); self.assertIsNone(rule.decide(bad + takes('final-n', {}))[1])
class OneMore(unittest.TestCase):
    """the rule for final-x against final-w"""
    def chosen(self, shift, failed=0, over=0, again=None, first=None, n=10):
        w = {rule.GATE: 5} if first is None else first; return rule.one_more(takes('final-w', w) + takes('final-x', shift, failed, over) + takes(rule.AGAIN, w if again is None else again)[:n])[2]
    def test_each_condition(self):
        n, s = rule.NINE, rows.SILENT; good = {rule.GATE: 5, n[0]: 5, n[1]: 5}
        for shift, failed, over, want in ((good, 3, 0, 'x'), (good, 4, 0, 'w'), (good, 0, 1, 'w'), ({**good, rule.GATE: 14.9}, 0, 0, 'x'), ({**good, rule.GATE: 16}, 0, 0, 'w'), ({rule.GATE: 5, n[0]: 5}, 0, 0, 'w'), ({**good, n[2]: 45}, 0, 0, 'x'), ({**good, n[2]: 45, n[3]: 45}, 0, 0, 'w'),
                                          ({**good, **{x: 45 for x in s[:4]}}, 0, 0, 'x'), ({**good, **{x: 45 for x in s[:5]}}, 0, 0, 'w')): self.assertEqual(self.chosen(shift, failed, over), 'final-' + want, (shift, failed, over))
        far = lambda k, by: {rule.GATE: 5, **{x: 30 + by for x in n[:k]}}
        for again, want in ((far(2, 18.5), 'x'), (far(3, 18.5), 'w'), (far(3, 17.5), 'x')): self.assertEqual(self.chosen(good, again=again), 'final-' + want)
    def test_only_with_all_runs(self): self.assertIsNone(self.chosen({rule.GATE: 5}, n=9))
class Written(unittest.TestCase):
    """the numbers of the comparison in the two texts"""
    def read(self, name):
        with open(f'{ROOT}/{name}', encoding='utf8') as f: return f.read()
    def test_cost_of_a_melody(self):
        with open(f'{ROOT}/{ROUND}/takes.csv', encoding='utf8') as f: T = list(csv.DictReader(f))
        t = self.read('README.md'); mine, plain = ([x for x in T if x['side'] == s] for s in (SHIPS, 'plain')); m = lambda v, k: statistics.median(float(x[k]) for x in v if x[k]); half = lambda x: f'{int(x + .5):,}'; ends = lambda v, k: (min(float(x[k]) for x in v if x[k]), max(float(x[k]) for x in v if x[k]))
        a, b = ends(mine, 'seconds'), ends(plain, 'seconds'); self.assertIn(f'one melody took {half(m(mine, "seconds"))} seconds at the median ({a[0]:g} to {a[1]:g}), against {half(m(plain, "seconds"))} without the skill ({b[0]:g} to {b[1]:g})', t)
        self.assertIn(f'read {half(m(mine, "tokens_in"))} new and {half(m(mine, "tokens_cached"))} cached tokens and wrote {half(m(mine, "tokens_out"))}; without the skill it was {half(m(plain, "tokens_in"))}, {half(m(plain, "tokens_cached"))} and {half(m(plain, "tokens_out"))}.', t)
        c = ends(mine, 'dollars'); self.assertIn(f'a price for {sum(bool(x["dollars"]) for x in mine)} of the 30, with a median of ${m(mine, "dollars"):.2f} ({c[0]:.2f} to {c[1]:.2f})', t); self.assertIn(f'without the skill had a median of ${m(plain, "dollars"):.2f}', t)
    @unittest.skipUnless(os.path.exists(places.songs.FOLDER + '/songs.json.gz') and subprocess.run(['git', '-C', HERE, 'rev-parse', '-q', '--verify', SHIPS], capture_output=True).returncode == 0, 'needs the songs and the tags')
    def test_the_tables_and_the_choice(self):
        J, cells, _, T, ref = places.measure(ROOT + '/comparison/finals'); R, chosen = rule.decide(T); self.assertEqual(chosen, 'final-w'); g = {(q['side'], q['cell']): q['place'][rule.GATE] for q in T if 'place' in q}; more = places.measure(ROOT + '/comparison/last')[3]; one, points, chosen = rule.one_more(more); self.assertEqual(chosen, SHIPS); t = self.read('README.md'); X = (rule.GATE,) + rule.NINE
        def cell(side, x): v = [(q['value'][x], q['place'][x]) for q in (more if SHIPS == 'final-x' else T) if q['side'] == side and x in q.get('place', {})]; return f'{places.mean(a for a, _ in v):.0%} ({abs(places.mean(b for _, b in v) - .5) * 100:.0f})'
        lines = re.findall(r'^\| [^|]+ \| (\d+%) \| (\d+% \(\d+\)) \| (\d+% \(\d+\)) \| (\d+% \(\d+\)) \|$', t, re.M); self.assertEqual(lines, [(f'{places.pooled(x, cells, ref):.0%}', *(cell(s, x) for s in ('plain', SHIPS, OTHER))) for x in X])
        far = re.search(r'\*\*Where it stays far from the songs\.\*\*[^\n]*', t)[0]; self.assertEqual([int(x) for x in re.findall(r'\((\d+)(?: points)?\)', far)], sorted((round(v) for x, v in {**R, **one}[SHIPS]['shift'].items() if x in rule.NINE and v > 10.5), reverse=True)); 
        if SHIPS == 'final-w': self.assertNotIn('nearer', [R[SHIPS]['verdict'][x] for x in rule.NINE]); p = places.flip([g[SHIPS, c] - g['final-a', c] for c in cells]); self.assertIn(f'p is {p:.4f}'.replace('0.', '.') + ' when every combination of signs is counted', t)
        a = self.read('comparison/AMENDMENTS.md').split('\n## Result')[1]; a, b = a.split('\n## One more final'); sides = ('final-a', 'final-b', 'final-n', 'final-w', 'final-m'); told = {k: v.split(' | ') for k, v in re.findall(r'^\| ([^|]+) \| (.+) \|$', a, re.M)}
        for name, want in (('unfinished runs, at most 3', 'failed'), ('melodies over the copy limit, none', 'over')): self.assertEqual(told[name], [str(R[s][want]) for s in sides])
        self.assertEqual(told['shift on the one-way row, at most 15'], [f'{R[s]["shift"][rule.GATE]:.1f}' for s in sides]); self.assertEqual(told['mean shift over the one-way row and the nine'], [f'{R[s]["mean shift"]:.1f}' for s in sides])
        for name, want in (('further than `final-a` on the nine, at most 5', 'further'), ('further than `final-a` on the 19, at most 4', 'further, silent')): self.assertEqual(told[name][1:], [str(len(R[s][want])) for s in sides[1:]])
        self.assertEqual(told['replaces `final-a`'][1:], ['yes' if R[s]['replaces final-a'] else 'no' for s in sides[1:]])
        told = {k: v.split(' | ') for k, v in re.findall(r'^\| ([^|]+) \| (.+) \|$', b, re.M)}; old, new = one['final-w'], one['final-x']; n = lambda word, group: str(sum(new['verdict'][x] == word for x in group))
        for name, want in (('unfinished runs, at most 3', [str(old['failed']), str(new['failed'])]), ('melodies over the copy limit, none', [str(old['over']), str(new['over'])]), ('shift on the one-way row, at most 15', [f'{r["shift"][rule.GATE]:.1f}' for r in (old, new)]), ('nearer than `final-w` on the nine, at least 2', ['-', n('nearer', rule.NINE)]), ('further than `final-w` on the nine, at most 1', ['-', n('further', rule.NINE)]),
                           ('further than `final-w` on the 19, at most 4', ['-', n('further', rows.SILENT)]), ('rows of ten on which the repeats lie 18 points or more away, at most 2', [str(sum(v >= 18 - 1e-9 for v in new['apart'].values())), '-']), ('mean shift over the one-way row and the nine', [f'{r["mean shift"]:.1f}' for r in (old, new)]), ('replaces `final-w`', ['-', 'yes' if chosen == 'final-x' else 'no'])): self.assertEqual(told[name], want, name)
if __name__ == '__main__': unittest.main()
