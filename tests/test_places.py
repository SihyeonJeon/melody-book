"""Places among the songs and the tests on them. The last test needs the songs (MELODY_BOOK_SONGS). Standard library only."""
import json, os, sys, tempfile, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE) + '/comparison']
import midi, places, table
from places import book, songs
from test_book import CHORDS, FOLLOWS, KEY, PLAN, SCALE
class Places(unittest.TestCase):
    def test_relations_counted_by_hand(self):
        # one line over C, beats 1 to 6: c d e e | g, and an f half a beat later: one of five moves stays, 5 of 6 notes on a beat, e twice, c d e is a run, d and f outside C
        s = book.Section([(0, 60), (1, 62), (2, 64), (3, 64), (4, 67), (5.5, 65)], 8, book.chords('C | C | C | C | C | C | C | C'), book.key('C')); r, share = places.relations(s)
        for got, want in zip(r.values(), (1 / 5, 5 / 6, 2 / 6, 3 / 6, 2 / 6, 1)): self.assertAlmostEqual(got, want)
        # the later rows of the same line: moves +1 +1 0 +2 -1; d goes one step on; rows without anything to count are left out
        later = (0, 1 / 3, 3 / 4, 0, 3 / 4, 1, 0, 1 / 2, 1 / 3, None, 1 / 6, 1 / 6, 2 / 6, 1 / 6, 1 / 6, 0, 0, 5, 1 / 5, 1, 1 / 4, 0, 0, 2 / 6, 1); names = places.rows.MOVES + places.rows.FIGURES + places.rows.SILENT; self.assertEqual((len(names), len(later)), (25, 25))
        for name, want in zip(names, later): self.assertEqual(name in r, want is not None, name); self.assertAlmostEqual(r.get(name, 0), want or 0, msg=name)
        self.assertEqual((len(s.lines), share), (1, 1)); r, share = places.relations(book.Section([(i, 60) for i in range(6)], 8, (), book.key('C'))); self.assertEqual(share, 0); self.assertTrue({*places.MAIN, places.LINES} <= set(r)); self.assertFalse({*places.CHORD, places.rows.FIGURES[2], *places.rows.SILENT[12:17]} & set(r))
    def test_runs_and_turns_counted_by_hand(self):
        # up up up, stay, up up, down down down down: 3 + 4 of 10 moves in runs, 1 of 8 changes turns back; waits 1 1 1 1 2 1 1 1 1 1: 7 of 9 equal
        got = [x for x in places.rows.moves(list(zip((0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11), (60, 62, 67, 69, 69, 71, 72, 71, 64, 62, 60))))]
        for a, b in zip(got, (7 / 10, 1 / 8, 7 / 9)): self.assertAlmostEqual(a, b)
    def test_place_and_flip(self):
        self.assertEqual([places.place(v, [1, 2, 2, 3]) for v in (0, 1, 2, 3, 4)], [0, .125, .5, .875, 1])
        self.assertEqual(places.flip([1] * 10), 2 / 1024); self.assertEqual(places.flip([1, -1]), 1); self.assertLess(places.flip([.2] * 20), .0023); self.assertGreater(places.flip([.2, -.2] * 10), .9)
    def test_files_that_do_not_count(self):
        with tempfile.TemporaryDirectory() as d:
            good = [(4 + i, 1, 60 + i) for i in range(8)]; why = lambda n: (midi.write(d + '/m.mid', n), table.broken(book, d + '/m.mid', 4)[0])[1]
            self.assertEqual([why(n) for n in (good, good[:5], good + [(36, 1, 60)], [(1, 1, 60)] + good, [(2, 1, 60)] + good, good + [(4, 1, 72)])], [None, 'fewer than 6 notes', 'a note starts after bar 8', 'a note more than two beats before bar 1', None, 'two notes with the same start']); self.assertEqual(table.broken(book, d + '/none.mid', 4)[0], 'no file')
            midi.write(d + '/m.mid', good); x = open(d + '/m.mid', 'rb').read(); i = x.index(bytes([0x90, 60])); open(d + '/m.mid', 'wb').write(x[:i + 2] + b'\xc8' + x[i + 3:]); self.assertEqual(table.broken(book, d + '/m.mid', 4)[0], 'cannot be read')
    @unittest.skipUnless(os.path.exists(songs.FOLDER + '/songs.json.gz'), 'needs the songs')
    def test_the_songs_lie_at_50_percent_among_themselves(self):
        every = songs.load(songs.FOLDER); M = songs.measured(every); ref = places.songs_of(M, places.rebuild.tags({'all': every, 'sections': M}))
        for kind, rows in ref.items():
            for v in rows.values(): self.assertAlmostEqual(places.mean(places.place(x, v) for x in v), .5)
        cells = {i: {'kind': k} for i, k in enumerate(['rs200', 'rs200', 'pop909/slow'])}; x = places.MAIN[1]; self.assertAlmostEqual(places.pooled(x, cells, ref), (2 * places.mean(ref['rs200'][x]) + places.mean(ref['pop909/slow'][x])) / 3); self.assertEqual(places.pooled(places.LINES, cells, ref), 5)
        self.assertEqual({k: len(ref[k][places.MAIN[1]]) for k in ('rs200', 'pop909', 'cantopop')}, {'rs200': 99, 'pop909': 403, 'cantopop': 59})
        with tempfile.TemporaryDirectory() as d:
            midi.write(d + '/p.mid', [(s + 4, l, p) for s, l, p in SCALE]); midi.write(d + '/s.mid', [(s + 4, l, p) for s, l, p in FOLLOWS]); json.dump({'cells': [{'id': 'X', 'key': KEY, 'chords': CHORDS, 'kind': 'rs200'}], 'tests': [['skill', 'plain', 1]]}, open(d + '/cells.json', 'w'))
            open(d + '/takes.csv', 'w').write(f'writer,cell,side,run,bar1,plan,file\nm,X,plain,1,4,,p.mid\nm,X,skill,1,4,{PLAN},s.mid\nm,X,skill,2,4,{PLAN},\nm,X,skill,3,4,rs200-n050,s.mid\n'); t, T = places.show(d)
            self.assertIn('| skill | plain | lines whose last note is outside the chord | 1 | not tested | - | - |', t); self.assertIn('| takes over the limit | 0 of 2 |', t); self.assertEqual([x['match'] for x in T if 'match' in x], [round(songs.own(songs.FOLDER, d + '/s.mid', KEY, i, 4)['match'], 3) for i in (PLAN, 'rs200-n050')]); self.assertEqual(T[2]['broken'], 'no file'); self.assertIn('6 tests, limit .05 / 6', t)
if __name__ == '__main__': unittest.main()
