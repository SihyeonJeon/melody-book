"""The renderer: every pitch, the length, the loudness, the chord names. Needs mido, numpy and soundfile (the `check` script brings them)."""
import os, sys, tempfile, unittest, subprocess
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE) + '/skills/melody-book'; sys.path[:0] = [HERE, SKILL]
import midi, numpy as np, soundfile as sf, render
from test_book import CHORDS, FOLLOWS
class Sounds(unittest.TestCase):
    def test_every_note_sounds_at_its_pitch(self):
        for name, lo, hi in (('flute', 55, 96), ('electric-piano', 48, 70), ('bass', 33, 45)):
            i = render.Instrument(name)
            for p in range(lo, hi + 1):
                x = np.zeros((44000, 2)); i.play(x, 0, 1.0, p); y = x[3040:].sum(1) * np.hanning(40960); s = np.abs(np.fft.rfft(y, 1 << 17)); at = lambda hz: int(hz * (1 << 17) / render.SR)
                def strength(q): return sum(s[at(h * 440 * 2 ** ((q - 69 - .3) / 12)):at(h * 440 * 2 ** ((q - 69 + .3) / 12)) + 2].max() for h in (1, 2, 3))
                self.assertEqual(max(range(p - 6, p + 7), key=strength), p, f'{name} {p}')
class File(unittest.TestCase):
    def render(self, *extra, ext='wav'):
        with tempfile.TemporaryDirectory() as d:
            midi.write(d + '/m.mid', [(s + 4, l, p) for s, l, p in FOLLOWS]); r = subprocess.run([sys.executable, '-B', SKILL + '/render.py', d + '/m.mid', f'{d}/m.{ext}', *extra], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr); return sf.read(f'{d}/m.{ext}', always_2d=True), r.stdout, d
    def test_length_loudness_and_the_line_that_attaches_it(self):
        for ext, near in (('wav', .1), ('mp3', .5)):
            (x, sr), out, d = self.render('--chords', CHORDS, '--bar1', '4', ext=ext); self.assertEqual(sr, 44100)
            self.assertAlmostEqual(len(x) / sr, .1 + 33 * .6 + 1.5, delta=.1)      # a beat before bar 1, 8 bars at 100 BPM, the tail
            self.assertAlmostEqual(render.lufs(x), -16, delta=near); self.assertLess(np.abs(x).max(), .95); self.assertIn(f'\nMEDIA:{os.path.realpath(d)}/m.{ext}', out.replace(d, os.path.realpath(d)))
    def test_without_chords_the_melody_is_alone(self): self.assertIn('melody alone', self.render()[1])
class Chords(unittest.TestCase):
    def test_names(self):
        for name, bass, notes in (('Gm', 7, {7, 10, 2}), ('Bb', 10, {10, 2, 5}), ('D#sus4', 3, {3, 8, 10}), ('Cmaj9', 0, {2, 4, 7, 11}), ('F#m7b5', 6, {6, 9, 0, 4}), ('D/F#', 6, {2, 6, 9}), ('Cadd9', 0, {0, 2, 4, 7}), ('C5', 0, {0, 7}), ('A♭maj7', 8, {8, 0, 3, 7})):
            b, p = render.chord(name); self.assertEqual((b, set(p)), (bass, notes), name)
        with self.assertRaises(SystemExit): render.chord('H7')
    def test_two_chords_share_a_bar(self): self.assertEqual([(a, b) for a, b, *_ in render.backing('Bb Am | Gm C')[0]], [(0, 2), (2, 2), (4, 2), (6, 2)])
if __name__ == '__main__': unittest.main()
