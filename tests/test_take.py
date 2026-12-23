"""take.py: the draw, the reply for a finished file, and what it says about one that misses its layout. Needs mido, numpy, soundfile."""
import json, os, re, subprocess, sys, tempfile, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE) + '/skills/melody-book'; sys.path[:0] = [HERE, SKILL, SKILL + '/book']
import midi
from test_book import CHORDS, FOLLOWS, KEY, PLAN, SCALE
def run(*a): p = subprocess.run([sys.executable, '-B', SKILL + '/take.py', *a], capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
class Take(unittest.TestCase):
    def test_draw(self):
        with tempfile.TemporaryDirectory() as w:
            a, b = (run('draw', '--kind', 'rs200', '--workspace', w)[1] for _ in range(2)); s = re.search(r'seed (\d+)', a)[1]; self.assertNotEqual(s, re.search(r'seed (\d+)', b)[1])
            self.assertEqual(run('draw', '--kind', 'rs200', '--seed', s, '--workspace', w)[1], a); self.assertEqual(len(re.findall(r'^rs200-n\d+$', a, re.M)), 3); self.assertIn('no verdicts yet', a)
            subprocess.run([sys.executable, '-B', SKILL + '/verdicts.py', 'add', '--take', 't', '--words', 'less busy', '--workspace', w], check=True, capture_output=True); self.assertIn('the listener said: less busy', run('draw', '--kind', 'rs200', '--workspace', w)[1])
        self.assertIn('The kinds: cantopop,', run('draw', '--kind', 'pop')[1])
    def test_a_given_seed_draws_what_the_book_draws(self):
        want = {('rs200', 1): ['rs200-n130', 'rs200-n010', 'rs200-n127'],
                ('rs200', 5): ['rs200-n069', 'rs200-n057', 'rs200-n144'],
                ('pop909/middle', 120): ['pop909-n074', 'pop909-n226', 'pop909-n150'],
                ('pop909/slow', 18): ['pop909-n202', 'pop909-n013', 'pop909-n235'],
                ('pop909/middle', 3): ['pop909-n192', 'pop909-n322', 'pop909-n059'],
                ('pop909/fast', 11): ['pop909-n284', 'pop909-n043', 'pop909-n092']}
        for (kind, seed), ids in want.items():
            with tempfile.TemporaryDirectory() as w: t = run('draw', '--kind', kind, '--seed', str(seed), '--workspace', w)[1]
            self.assertIn(f'seed {seed}.', t); self.assertEqual(re.findall(r'^\w+-n\d+$', t, re.M), ids)
    def test_an_item_of_a_kind_it_has_not_met_passes_through(self):
        import book, take
        old = book.check; book.check = lambda *a: print('5 notes\n\nPlan x (rules)\n  lines: 1 in the plan, 1 in the melody\n  line 1 starts at bar 1 beat 1: found; ends at bar 2 beat 1: not found\n    something new about it: not found\n  a whole new thing (within 1): found\n    not checked, give --chords')
        try: good, extra = take.items('f', 'x', 'C', 'C', 4)
        finally: book.check = old
        self.assertEqual(good, [('line 1 starts at bar 1 beat 1', True), ('line 1 ends at bar 2 beat 1', False), ('line 1 something new about it', False), ('a whole new thing (within 1)', True)]); self.assertEqual(extra, '')
    def test_finish(self):
        with tempfile.TemporaryDirectory() as d:
            f = d + '/melody.mid'; go = lambda: run('finish', f, '--kind', 'rs200', '--seed', '5', '--plan', PLAN, '--key', KEY, '--chords', CHORDS)[1]
            midi.write(f, [(s + 4, l, p) for s, l, p in SCALE]); t = go(); self.assertIn('NOT FINISHED. Check 1 of 6', t); self.assertIn('Not found: line 1 starts at beat 4 of the bar before bar 1', t)
            midi.write(f, [(s + 4, l, p) for s, l, p in FOLLOWS]); t = go(); self.assertIn('\nFINISHED.', t); self.assertNotIn('Not found', t); self.assertIn(f'\nMEDIA:{os.path.realpath(d)}/melody.mp3\n', t.replace(d, os.path.realpath(d)))
            self.assertEqual(len(re.findall(r'^\| \d', t, re.M)), len(FOLLOWS)); self.assertIn('| 0 | 4 | G4 | 1 |', t); self.assertGreater(os.path.getsize(d + '/melody.mp3'), 100000)
            self.assertEqual([len(json.loads(l)['missing']) > 0 for l in open(d + '/checks.jsonl')], [True, False])
if __name__ == '__main__': unittest.main()
