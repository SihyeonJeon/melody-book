"""The book: draws, the check, and what the files may hold. Standard library only."""
import hashlib, json, os, re, subprocess, sys, tempfile, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SKILL = ROOT + '/skills/melody-book'; BOOK = SKILL + '/book'
sys.path.insert(0, HERE); import midi
CHORDS, KEY, PLAN = 'Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C', 'F', 'rs200-n144'
# written to layout rs200-n144: (start beat from bar 1, length, pitch)
FOLLOWS = [(-1, 1, 67), (0, 1, 67), (1, .5, 67), (1.5, .5, 67), (2, 1, 69), (3, 1, 69), (4, .5, 72), (4.5, .5, 69), (5, 1, 67), (7, 1, 67), (8, .5, 67), (8.5, 1, 67), (9.5, 1, 67), (10.5, .5, 69), (11, 1, 69),
           (12, .5, 72), (12.5, .5, 69), (13, 1, 69), (15, 1, 67), (16, .5, 67), (16.5, 1, 67), (17.5, 1, 67), (18.5, .5, 69), (19, 1, 69), (20, 1.5, 70), (22, .5, 67), (22.5, .5, 67), (23, 4, 70)]
SCALE = [(b, 1, 60 + [0, 2, 4, 5, 7, 9, 11, 12, 11, 9, 7, 5, 4, 2][b % 14]) for b in range(32)]
def run(*a):
    p = subprocess.run([sys.executable, '-B', BOOK + '/book.py', *a], capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def check(notes, bar1=4, **k):
    with tempfile.TemporaryDirectory() as d:
        midi.write(d + '/m.mid', [(s + bar1, l, p) for s, l, p in notes]); return run('check', d + '/m.mid', '--plan', PLAN, '--key', KEY, '--chords', CHORDS, '--bar1', str(bar1))[1]
class Draws(unittest.TestCase):
    def test_a_kind_and_a_seed_always_draw_the_same_three(self):
        want = {('rs200/verse', '1'): ['rs200-n037', 'rs200-n094', 'rs200-n074'], ('rs200', '5'): ['rs200-n069', 'rs200-n057', 'rs200-n144']}
        for (k, s), ids in want.items():
            self.assertEqual(re.findall(r'^\w+-n\d+$', run('plan', '--kind', k, '--n', '3', '--seed', s)[1], re.M), ids)
    def test_every_kind_has_cards_and_layouts(self):
        for k in json.load(open(BOOK + '/kinds.json'))['kinds']:
            self.assertEqual(run('cards', '--kind', k['kind'])[0], 0, k['kind'])
            self.assertEqual(len(re.findall(r'^\w+-n\d+$', run('plan', '--kind', k['kind'])[1], re.M)), 3, k['kind'])
    def test_an_unknown_kind_is_an_error(self): self.assertNotEqual(run('cards', '--kind', 'polka')[0], 0)
class Check(unittest.TestCase):
    def test_a_file_written_to_the_layout_has_every_item(self):
        t = check(FOLLOWS).split('\nPlan ')[1]
        self.assertNotIn('not found', t, t); self.assertNotIn('does not have', t); self.assertIn('4 in the plan, 4 in the melody', t); self.assertEqual(len(re.findall(r': found', t)), 17)
    def test_a_scale_in_quarter_notes_does_not(self):
        t = check(SCALE); self.assertIn('1 line\n', t)
        for item in ('a repeated pitch or a turn ends a run (within 1 in 10 or one note, the melody has 31 of 31): not found', 'line 2 starts at bar 2 beat 4: not found', 'last bar, no note: not found', 'Stop at the middle: not found', 'Last bar left open: not found'): self.assertIn(item, t)
    def test_one_moved_line_is_named(self):
        t = check([(s + (1 if 7 <= s <= 12 else 0), l, p) for s, l, p in FOLLOWS]); self.assertIn('line 2 starts at bar 2 beat 4: not found', t); self.assertIn('line 4 starts at bar 6 beat 3: found', t)
    def test_a_file_that_is_not_midi_is_an_error(self):
        with tempfile.NamedTemporaryFile(suffix='.mid') as f:
            f.write(b'no midi here'); f.flush(); self.assertNotEqual(run('check', f.name)[0], 0)
class Files(unittest.TestCase):
    def test_the_book_is_the_one_that_was_measured(self):
        for l in open(BOOK + '/SHA256SUMS'): h, n = l.split(); self.assertEqual(hashlib.sha256(open(f'{BOOK}/{n}', 'rb').read()).hexdigest(), h, n)
    def test_a_layout_has_places_and_four_figures(self):
        for p in json.load(open(BOOK + '/plans.json'))['plans']:
            self.assertEqual(set(p), {'id', 'kinds', 'section', 'list', 'lines', 'returns', 'top', 'last_bar', 'notes', 'credit'}); self.assertEqual(set(p['notes']), {'run', 'turn', 'stay', 'beat'}); self.assertRegex(p['id'], r'^(rs200|pop909|cantopop)-n\d{3}$'); self.assertEqual(set(p['top']), {'at', 'reached', 'times'})
    @unittest.skipUnless(os.environ.get('SONG_NAMES'), 'needs SONG_NAMES, a private list of the songs kept outside this repository')
    def test_no_file_names_a_song(self):
        """SONG_NAMES: JSON files with title and artist, separated by colons. One-word names count when a data value is exactly that word."""
        names = set()
        for f in os.environ['SONG_NAMES'].split(':'):
            for n in json.load(open(f)):
                names.add(n['title']); names.update(re.split(r'[/,&]| and | feat', n['artist'] or ''))
        names = {n.strip() for n in names if n and len(n.strip()) >= (2 if re.search(r'[^\x00-\x7f]', n) else 3)}; self.assertGreater(len(names), 100)
        files = subprocess.run(['git', '-C', ROOT, 'ls-files', '-co', '--exclude-standard'], capture_output=True, text=True).stdout.split('\n'); bad = []; seen = 0
        for f in filter(None, files):
            try: t = open(f'{ROOT}/{f}', encoding='utf8').read()
            except UnicodeDecodeError: t = open(f'{ROOT}/{f}', 'rb').read().decode('latin1')
            data = f.endswith('.json') or f.endswith('.csv'); seen += 1; low = t.lower()
            for n in names:
                if ' ' not in n and n.isascii():                   # a one-word title is an English word too: only a whole data value counts
                    if data and f'"{n.lower()}"' in low: bad.append((f, n))
                    continue
                if n.lower() in low and re.search(r'(?<![A-Za-z])' + re.escape(n) + r'(?![A-Za-z])', t, re.I if data else 0): bad.append((f, n))
        self.assertGreater(seen, 10); self.assertEqual(bad, [])
if __name__ == '__main__': unittest.main()
