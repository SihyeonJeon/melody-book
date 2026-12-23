"""take.py: the draw, the reply for a finished file, and what it says about one that misses its layout. Needs mido, numpy, soundfile."""
import json, os, re, subprocess, sys, tempfile, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE) + '/skills/melody-book'; sys.path.insert(0, HERE)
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
    def test_finish(self):
        with tempfile.TemporaryDirectory() as d:
            f = d + '/melody.mid'; go = lambda: run('finish', f, '--kind', 'rs200', '--seed', '5', '--plan', PLAN, '--key', KEY, '--chords', CHORDS)[1]
            midi.write(f, [(s + 4, l, p) for s, l, p in SCALE]); t = go(); self.assertIn('NOT FINISHED. Check 1 of 6', t); self.assertIn('Not found: line 1 starts at beat 4 of the bar before bar 1', t)
            midi.write(f, [(s + 4, l, p) for s, l, p in FOLLOWS]); t = go(); self.assertIn('\nFINISHED.', t); self.assertNotIn('Not found', t); self.assertIn(f'\nMEDIA:{os.path.realpath(d)}/melody.mp3\n', t.replace(d, os.path.realpath(d)))
            self.assertEqual(len(re.findall(r'^\| \d', t, re.M)), len(FOLLOWS)); self.assertIn('| 0 | 4 | G4 | 1 |', t); self.assertGreater(os.path.getsize(d + '/melody.mp3'), 100000)
            self.assertEqual([len(json.loads(l)['missing']) > 0 for l in open(d + '/checks.jsonl')], [True, False])
if __name__ == '__main__': unittest.main()
