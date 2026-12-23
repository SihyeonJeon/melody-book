"""The rule for the final versions, on made-up places; and README.md and AMENDMENTS.md against what the scripts compute from the files, which needs the songs (MELODY_BOOK_SONGS) and the tags. Standard library only."""
import csv, os, re, statistics, subprocess, sys, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE) + '/comparison']
import places, rows, rule
ROOT = os.path.dirname(HERE); SHIPS = 'final-w'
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
class Written(unittest.TestCase):
    """the numbers of the comparison in the two texts"""
    def read(self, name):
        with open(f'{ROOT}/{name}', encoding='utf8') as f: return f.read()
    def test_cost_of_a_melody(self):
        with open(ROOT + '/comparison/finals/takes.csv', encoding='utf8') as f: T = list(csv.DictReader(f))
        t = self.read('README.md'); mine, plain = ([x for x in T if x['side'] == s] for s in (SHIPS, 'plain')); m = lambda v, k: statistics.median(float(x[k]) for x in v if x[k]); half = lambda x: f'{int(x + .5):,}'; ends = lambda v, k: (min(float(x[k]) for x in v if x[k]), max(float(x[k]) for x in v if x[k]))
        a, b = ends(mine, 'seconds'), ends(plain, 'seconds'); self.assertIn(f'one melody took {half(m(mine, "seconds"))} seconds at the median ({a[0]:g} to {a[1]:g}), against {half(m(plain, "seconds"))} without the skill ({b[0]:g} to {b[1]:g})', t)
        self.assertIn(f'read {half(m(mine, "tokens_in"))} new and {half(m(mine, "tokens_cached"))} cached tokens and wrote {half(m(mine, "tokens_out"))}; without the skill it was {half(m(plain, "tokens_in"))}, {half(m(plain, "tokens_cached"))} and {half(m(plain, "tokens_out"))}.', t)
        c = ends(mine, 'dollars'); self.assertIn(f'a price for {sum(bool(x["dollars"]) for x in mine)} of the 30, with a median of ${m(mine, "dollars"):.2f} ({c[0]:.2f} to {c[1]:.2f})', t); self.assertIn(f'without the skill had a median of ${m(plain, "dollars"):.2f}', t)
    @unittest.skipUnless(os.path.exists(places.songs.FOLDER + '/songs.json.gz') and subprocess.run(['git', '-C', HERE, 'rev-parse', '-q', '--verify', SHIPS], capture_output=True).returncode == 0, 'needs the songs and the tags')
    def test_the_tables_and_the_choice(self):
        J, cells, _, T, ref = places.measure(ROOT + '/comparison/finals'); R, chosen = rule.decide(T); self.assertEqual(chosen, SHIPS); t = self.read('README.md'); X = (rule.GATE,) + rule.NINE
        def cell(side, x): v = [(q['value'][x], q['place'][x]) for q in T if q['side'] == side and x in q.get('place', {})]; return f'{places.mean(a for a, _ in v):.0%} ({abs(places.mean(b for _, b in v) - .5) * 100:.0f})'
        lines = re.findall(r'^\| [^|]+ \| (\d+%) \| (\d+% \(\d+\)) \| (\d+% \(\d+\)) \| (\d+% \(\d+\)) \|$', t, re.M); self.assertEqual(lines, [(f'{places.pooled(x, cells, ref):.0%}', *(cell(s, x) for s in ('plain', SHIPS, 'final-n'))) for x in X])
        far = re.search(r'\*\*Where it stays far from the songs\.\*\*[^\n]*', t)[0]; self.assertEqual([int(x) for x in re.findall(r'\((\d+)(?: points)?\)', far)], sorted((round(v) for x, v in R[SHIPS]['shift'].items() if x in rule.NINE and v > 10.5), reverse=True)); self.assertNotIn('nearer', [R[SHIPS]['verdict'][x] for x in rule.NINE])
        g = {(q['side'], q['cell']): q['place'][rule.GATE] for q in T if 'place' in q}; p = places.flip([g[SHIPS, c] - g['final-a', c] for c in cells]); self.assertIn(f'p is {p:.4f}'.replace('0.', '.') + ' when every combination of signs is counted', t)
        a = self.read('comparison/AMENDMENTS.md').split('## Result')[1]; sides = ('final-a', 'final-b', 'final-n', 'final-w', 'final-m'); told = {k: v.split(' | ') for k, v in re.findall(r'^\| ([^|]+) \| (.+) \|$', a, re.M)}
        for name, want in (('unfinished runs, at most 3', 'failed'), ('melodies over the copy limit, none', 'over')): self.assertEqual(told[name], [str(R[s][want]) for s in sides])
        self.assertEqual(told['shift on the one-way row, at most 15'], [f'{R[s]["shift"][rule.GATE]:.1f}' for s in sides]); self.assertEqual(told['mean shift over the one-way row and the nine'], [f'{R[s]["mean shift"]:.1f}' for s in sides])
        for name, want in (('further than `final-a` on the nine, at most 5', 'further'), ('further than `final-a` on the 19, at most 4', 'further, silent')): self.assertEqual(told[name][1:], [str(len(R[s][want])) for s in sides[1:]])
        self.assertEqual(told['replaces `final-a`'][1:], ['yes' if R[s]['replaces final-a'] else 'no' for s in sides[1:]])
if __name__ == '__main__': unittest.main()
