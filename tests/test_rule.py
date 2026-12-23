"""The rule for the final versions, on made-up places. Standard library only."""
import os, sys, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE) + '/comparison']
import rows, rule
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
if __name__ == '__main__': unittest.main()
