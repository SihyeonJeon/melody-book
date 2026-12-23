"""The listener's words: kept as written, read back by a later run. Standard library only."""
import os, shutil, subprocess, sys, tempfile, unittest
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/skills/melody-book'
class Verdicts(unittest.TestCase):
    def test_words_come_back_as_written_and_survive_a_reinstall(self):
        words = 'la 2e ligne est trop "sage"\n끝은 좋아요'
        with tempfile.TemporaryDirectory() as w:
            s = w + '/skills/melody-book'; put = lambda: (os.makedirs(s), shutil.copy(SKILL + '/verdicts.py', s)); put()
            run = lambda *a: subprocess.run([sys.executable, '-B', s + '/verdicts.py', *a], capture_output=True, text=True, encoding='utf8')
            self.assertEqual(run('show').stdout, 'no verdicts yet\n')
            self.assertEqual(run('add', '--take', 'song-1', '--kind', 'rs200', '--seed', '5', '--plan', 'rs200-n144', '--words', words).returncode, 0)
            shutil.rmtree(s); put(); t = run('show').stdout; self.assertIn('the listener said: ' + words, t); self.assertIn('song-1  kind rs200, seed 5, plan rs200-n144', t)
    def test_nothing_is_kept_without_words(self):
        with tempfile.TemporaryDirectory() as w: self.assertNotEqual(subprocess.run([sys.executable, '-B', SKILL + '/verdicts.py', 'add', '--take', 'x', '--workspace', w], capture_output=True).returncode, 0); self.assertEqual(os.listdir(w), [])
if __name__ == '__main__': unittest.main()
