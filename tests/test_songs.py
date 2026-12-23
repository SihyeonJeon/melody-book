"""The copy check on made-up songs: a take that is its layout's own song is refused, another one passes, and without the songs the reply says so.

MELODY_BOOK_SONGS=FOLDER, a folder in which `songs.py get` has run, adds the test that the public corpora give the shipped book. Needs mido, numpy, soundfile."""
import gzip, json, os, random, subprocess, sys, tempfile, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SKILL = ROOT + '/skills/melody-book'; sys.path[:0] = [HERE, SKILL, ROOT + '/rebuild']
import midi, songs
def made_up(seed):
    """32 notes in C major, one a beat, by chance"""
    R = random.Random(seed); return [[b + R.choice((0, .5)), .5, R.choice((60, 62, 64, 65, 67, 69, 71, 72))] for b in range(32)]
class Match(unittest.TestCase):
    def test_the_share_of_the_songs_notes_under_the_best_shift(self):
        tune = [(0, 0), (1, 1), (2, 2), (4, 0)]
        self.assertEqual(songs.met(tune, tune), (1, [0, 1, 2, 4])); self.assertEqual(songs.met([(t, y + 3) for t, y in tune], tune)[0], 1)
        self.assertEqual(songs.met(tune[:2] + [(9, 9)], tune), (.5, [0, 1])); self.assertEqual(songs.met([(t + 1, 7) for t, _ in tune[2:]], tune)[0], 0)
    def test_the_limit(self):
        with open(SKILL + '/limits.json') as f: P = json.load(f)['p99']
        with open(SKILL + '/book/plans.json') as f: self.assertEqual(set(P), {p['id'] for p in json.load(f)['plans']})
        for plan, p in P.items(): self.assertEqual(songs.limit(plan), .3 if p < .3 else .5 if p > .5 else p)
class Refused(unittest.TestCase):
    """one made-up song in place of a corpus: it gets the id pop909-n001"""
    def finish(self, notes, corpus=True):
        with tempfile.TemporaryDirectory() as d:
            if corpus:
                with gzip.open(d + '/songs.json.gz', 'wt') as f: json.dump([dict(id='x', body='pop909', notes=made_up(1), chords=[], key=[0, 'maj'], L=4, sections=[[0, 32, 'A8', None]], tempo=100)], f)
            midi.write(d + '/melody.mid', [(s + 4, l, p) for s, l, p in notes])
            t = subprocess.run([sys.executable, '-B', SKILL + '/take.py', 'finish', d + '/melody.mid', '--kind', 'pop909', '--seed', '1', '--plan', 'pop909-n001', '--key', 'C', '--chords', 'C | F | G | C | C | F | G | C'], capture_output=True, text=True, env={**os.environ, 'MELODY_BOOK_SONGS': d}); return t.stdout + t.stderr, os.path.exists(d + '/melody.mp3')
    def test_the_layouts_own_song(self):
        for up in (0, 12):                                  # as it is, and an octave higher
            t, audio = self.finish([(s, l, p + up) for s, l, p in made_up(1)]); self.assertIn('meets 100% of the notes', t); self.assertIn('bars 1, 2, 3, 4, 5, 6, 7, 8.', t); self.assertIn('NOT FINISHED. Check 1 of 6. Write those bars anew', t); self.assertNotIn('MEDIA:', t); self.assertFalse(audio)
    def test_another_melody(self):
        t, audio = self.finish(made_up(2)); self.assertRegex(t, r'Copy check: the melody meets \d+% of the notes .* the limit for this layout is \d+%\. That is no proof'); self.assertIn('MEDIA:', t); self.assertTrue(audio)
    def test_without_the_songs(self): t, audio = self.finish(made_up(1), False); self.assertIn('Copy check: not run, because the songs are missing on this machine.', t); self.assertTrue(audio)
    @unittest.skipUnless(os.environ.get('MELODY_BOOK_SONGS'), 'needs MELODY_BOOK_SONGS, a folder in which `songs.py get` has run')
    def test_the_corpora_give_the_shipped_book(self):
        import rebuild; r = rebuild.compare(os.environ['MELODY_BOOK_SONGS']); self.assertEqual(r['differs'], [])
        for k in ('layouts', 'kinds', 'rates'): self.assertEqual(*r[k])
if __name__ == '__main__': unittest.main()
