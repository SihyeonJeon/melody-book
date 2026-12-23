"""The comparison table: a round of made-up takes with known counts. Standard library only."""
import json, os, subprocess, sys, tempfile, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE) + '/comparison']
import midi, table
from test_book import CHORDS, FOLLOWS, KEY, PLAN, SCALE
class Table(unittest.TestCase):
    def test_counts_and_denominators(self):
        with tempfile.TemporaryDirectory() as d:
            json.dump({'cells': [{'id': c, 'key': KEY, 'chords': CHORDS} for c in ('A', 'B')]}, open(d + '/cells.json', 'w')); rows = ['writer,cell,side,run,bar1,plan,file']
            for c in 'AB':
                midi.write(f'{d}/{c}p.mid', SCALE); midi.write(f'{d}/{c}s.mid', [(s + 4, l, p) for s, l, p in FOLLOWS]); rows += [f'm,{c},plain,1,0,,{c}p.mid', f'm,{c},skill,1,4,{PLAN},{c}s.mid']
            open(d + '/bad.mid', 'wb').write(b'MThd broken'); rows.append('m,B,plain,2,0,,bad.mid'); open(d + '/takes.csv', 'w').write('\n'.join(rows) + '\n'); t = table.table(d, True)
        for line in ('2 chord sequences, 5 takes.', '| takes read | 2 of 3 | 2 of 2 |', '| Stop at the middle | 0 of 2 | 2 of 2 |', '| takes with every item found | 2 of 2 |', '| items found | 30 of 30 |', '| Stop at the middle | 2 of 2 | 0 of 2 | 0 of 2 | 0 of 2 |', '- bad.mid: cannot be read'): self.assertIn(line, t)
    @unittest.skipUnless(subprocess.run(['git', '-C', HERE, 'rev-parse', '-q', '--verify', 'book-c'], capture_output=True).returncode == 0, 'needs a git clone with the tags')
    def test_each_side_is_checked_with_the_book_it_wrote_from(self):
        with tempfile.TemporaryDirectory() as d:
            midi.write(d + '/s.mid', [(s + 4, l, p) for s, l, p in FOLLOWS]); json.dump({'cells': [{'id': 'A', 'key': KEY, 'chords': CHORDS}], 'books': {'old': 'book-a', 'new': 'book-c'}}, open(d + '/cells.json', 'w'))
            open(d + '/takes.csv', 'w').write(f'writer,cell,side,run,bar1,plan,file,finished\nm,A,old,1,4,{PLAN},s.mid,yes\nm,A,new,1,4,{PLAN},s.mid,no\n'); t = table.table(d)
        self.assertRegex(t, r'\| items found \| \d+ of 23 \| 13 of 13 \|'); self.assertIn('| runs whose last check found every item | 0 of 1 | 1 of 1 |', t)
        with tempfile.TemporaryDirectory() as d:
            midi.write(d + '/s.mid', [(s + 4, l, p) for s, l, p in FOLLOWS]); book = table.load_book(table.SKILL_BOOK); go = lambda shown: table.measure(book, d + '/s.mid', {'key': KEY, 'chords': CHORDS}, 4, PLAN, None, shown); self.assertEqual(len(go(None)['items']) - len(go('last bar, no note')['items']), 1)
        self.assertEqual((len(table.limits_at('book-a')), table.limits_at('book-a') == table.limits_at('book-b')), (627, True))
    def test_straight_runs(self):
        book = table.load_book(table.SKILL_BOOK); cell = {'key': 'C'}
        # c d e | e | g f: up three (3 notes in a run), a repeat, a third up, one step down (a run of two): 3 of 6
        for pitches, want in (((60, 62, 64, 64, 67, 65), 3 / 6), ((60, 62, 64, 62, 60, 60), 5 / 6), ((60, 64, 67, 64, 60, 64), 0)):
            with tempfile.TemporaryDirectory() as d:
                midi.write(d + '/m.mid', [(4 + i, 1, p) for i, p in enumerate(pitches)]); self.assertAlmostEqual(table.runs(book.Section(table.broken(book, d + '/m.mid', 4)[1], 8, (), book.key(cell['key']))), want)
if __name__ == '__main__': unittest.main()
