"""The seven runs recorded for the video: comparison/film/README.md and AMENDMENTS.md against what comparison/film.py computes, and the files against the log. The test of the refusal needs the songs and mido, numpy, soundfile; the others the standard library only."""
import hashlib, json, os, re, shlex, subprocess, sys, tempfile, unittest
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/comparison'); sys.path.append(ROOT + '/skills/melody-book')
import film, songs, table
def text(path):
    with open(f'{ROOT}/comparison/{path}', encoding='utf8') as f: return f.read()
def melody(path): return table.broken(film.book, f'{ROOT}/comparison/{path}', 4)[1]
def one_way(notes):
    """(moves inside a run of three or more the same way, all moves), counted here anew"""
    way = ''.join('u' if b[1] > a[1] else 'd' if b[1] < a[1] else '.' for a, b in zip(notes, notes[1:])); return sum(len(x[0]) for x in re.finditer('u{3,}|d{3,}', way)), len(way)
TWO = lambda v: f'{v:.2f}'.lstrip('0')
class Film(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.shown, cls.thirty, cls.last, cls.versions, cls.plain, cls.points = film.show(); cls.first, cls.second = text('AMENDMENTS.md').split('## Which run the video shows')[1:]
    def test_the_page_has_what_the_program_prints(self): self.assertIn(self.shown, text('film/README.md'))
    def test_every_version_is_the_file_in_the_log(self):
        page = text('film/README.md')
        for w, n in zip(film.RUNS, (3, 2, 4, 3, 2, 1, 4)):
            L = film.log(w); self.assertEqual([x['run'] for x in L], list(range(1, n + 1))); self.assertEqual(sorted(x for x in os.listdir(f'{ROOT}/comparison/film/{w}') if x.startswith('check-')), sorted(f'check-{i}.{e}' for i in range(1, n + 1) for e in ('mid', 'py')))
            for x in L:
                with open(f'{ROOT}/comparison/film/{w}/check-{x["run"]}.mid', 'rb') as f: self.assertEqual(hashlib.sha256(f.read()).hexdigest(), x['sha256'])
            self.assertRegex(page, rf"\| `{w}` \| [^|]* \| `{L[0]['plan']}`, seed {L[0]['seed']} \| {', '.join(str(x['items'] - len(x['missing'])) for x in L)} of {L[0]['items']} \|")
    def test_the_request_is_the_same_in_all(self):
        said = {next(m['content'] for l in text(f'film/{w}/transcript.jsonl').splitlines() if (m := json.loads(l).get('message', {})).get('role') == 'user') for w in film.RUNS}; self.assertEqual(len(said), 1); self.assertIn(f'`{said.pop()}`', text('film/README.md'))
    def test_the_rules(self):
        y, n = True, False; self.assertEqual([self.points[w] for w in film.RUNS], [(y, n, y, y), (y, y, n, n), (y, n, y, n), (y, y, y, n), (y, y, y, n), (n, y, y, n), (y, y, y, y)]); self.assertEqual(film.shown(self.points), ('w2', 'w7'))
        for figure, count, want in (('about 2 in 10', '21 of 43', y), ('about 2 in 10', '4 of 20', n), ('about 3 in 10', '0 of 27', n), ('at most 1 in 20', '2 of 20', y), ('at most 1 in 20', '1 of 20', n)):
            a, b, c, d = film.one_way_item({'missing': ['last bar, no note', f'{figure} moves from note to note are {film.ITEM}, all up or all down (within 1 in 10 or one note, the melody has {count})']}); self.assertEqual(a * d > c * b, want)
        self.assertIsNone(film.one_way_item({'missing': ['last bar, no note']}))
    def test_the_counts_in_the_first_section(self):
        s = self.first
        for name, path in (('w2', 'film/w2/check-2.mid'), ('plain', 'thirty/takes/plain-P05.mid')): self.assertIn('%s (%d of %d' % (TWO((self.last.get(name) or self.plain)[film.rows.MOVES[0]]), *one_way(melody(path))), s)
        for x, words in zip(film.THREE, ('waits equal to the wait before', 'changes of pitch of one scale step', 'changes of pitch of a fourth or more')): self.assertIn('%s (%s to %s)' % (words, *map(TWO, film.band(self.thirty, x))), s)
        self.assertIn('Equal waits %s, one-step moves %s, leaps of a fourth or more %s' % tuple(TWO(self.last['w2'][x]) for x in film.THREE), s)
        for x, words in ((film.rows.MOVES[0], 'moves inside a run of three or more one way'), (film.THREE[0], 'waits equal to the wait before')): self.assertIn(f'| {words} | ' + ' | '.join(TWO(t[x]) for t in (self.plain, self.last['w1'], self.last['w2'])) + ' |', s)
        for v in (1, 3): self.assertEqual(sum(x == .5 for x in film.lengths(f'{ROOT}/comparison/film/w1/check-{v}.mid')), 47)
    def test_the_counts_in_the_second_section(self):
        s = self.second; self.assertIn('%s to %s, ends included' % tuple(map(TWO, film.band(self.thirty, film.rows.MOVES[0]))), s)
        for w in film.RUNS: self.assertIn(f'| `{w}` | ' + ' | '.join([TWO(self.last[w][x]) for x in film.THREE + (film.rows.MOVES[0],)] + ['yes' if p else 'no' for p in self.points[w]]) + ' |', s)
        for w in film.RUNS[2:]:
            L = film.log(w); row = re.search(rf'\| `{w}` \| ([^|]* of \d+) \| (yes|no)[^|]* \| (yes|no)[^|]* \| (yes|no)[^|]* \| (yes|no)([^|]*) \|', s); self.assertEqual(row[1], ', '.join(str(x['items'] - len(x['missing'])) for x in L) + f' of {L[0]["items"]}'); self.assertEqual(tuple(v == 'yes' for v in row.groups()[1:5]), self.points[w])
            if (x := film.one_way_item(L[0])): self.assertIn("%d of %d, %s the layout's %d in %d" % (*x[:2], 'over' if self.points[w][3] else 'under', *x[2:]), row[6])
        n = [one_way(melody(f'film/w7/check-{i}.mid')) for i in (1, 2, 3, 4)]; self.assertIn('had %d of %d, %d of %d, %d of %d and %d of %d such moves' % sum(n, ()), s); self.assertIn('has %d of %d.' % one_way(melody('film/plain/melody.mid')), s); self.assertEqual(sum(not film.inside(self.last['w7'], x, self.thirty) for x in film.ROWS), 0)
        self.assertIn('| points 2 and 3 | ' + ' | '.join(re.findall(r'(\d+) meet points 2 and 3', self.shown)) + ' |', s); page = text('film/README.md')
        for i, (a, b) in enumerate(n): self.assertRegex(page, rf'\| {i + 1} \| \d+ of 19 \| {b + 1} \| {a} of {b} \|')
        with open(ROOT + '/README.md', encoding='utf8') as f: self.assertIn('`w7` has %d of %d moves in runs of three or more the same way; the melody without the skill over the same chords has %d of %d.' % (*n[-1], *one_way(melody('film/plain/melody.mid'))), f.read())
    def test_the_plain_melody_is_the_one_of_the_comparison(self):
        with open(ROOT + '/comparison/film/plain/melody.mid', 'rb') as a, open(ROOT + '/comparison/thirty/takes/plain-P05.mid', 'rb') as b: self.assertEqual(a.read(), b.read())
    def test_what_changed_in_w2(self):
        a, b = (list(zip(melody(f'film/w2/check-{i}.mid'), film.lengths(f'{ROOT}/comparison/film/w2/check-{i}.mid'))) for i in (1, 2)); self.assertEqual(len(a), len(b)); d = [(x, y) for x, y in zip(a, b) if x != y]
        self.assertEqual([(x[0][0], x[1], y[0][0], y[1]) for x, y in d], [(4 * bar + s, 1, 4 * bar + t, .5) for bar in (1, 3, 5, 7) for s, t in ((0, .5), (1, 1.25))]); self.assertEqual([(x[0][1], y[0][1]) for x, y in d if x[0][1] != y[0][1]], [(70, 67)])
    def test_the_second_messages(self):
        page = text('film/README.md')
        for w in ('w2', 'w7'):
            L = [json.loads(l) for l in text(f'film/{w}/second-message.jsonl').splitlines()]; before = json.loads(text(f'film/{w}/transcript.jsonl').splitlines()[-1]); self.assertEqual(L[0]['parentId'], before['id']); self.assertIn(film.log(w)[0]['plan'], L[0]['message']['content'])
            ran = [x['message']['content'][0]['text'] for x in L if x['message'].get('toolName') == 'exec']; self.assertEqual(len(ran), 1); self.assertIn('```text\n' + ran[0] + '\n```', page); self.assertIn(ran[0], L[-1]['message']['content'][0]['text']); self.assertEqual(len(L[-1]['message']['content']), 1)
        self.assertIn('> ' + L[0]['message']['content'] + '\n', page)
    @unittest.skipUnless(os.path.exists(songs.FOLDER + '/songs.json.gz'), 'needs the songs, from `songs.py get`')
    def test_the_refusals(self):
        page = text('film/README.md').split('## The refusal near the end of the video')[1]; blocks = re.findall(r'(?s)```text\n(Check 1 of 6.*?)```', page); lines = [shlex.split(l) for l in re.findall(r'(?m)^uv run --no-project --script (comparison/film/make_copy.py .*|skills/melody-book/take.py .*)$', page)]; self.assertEqual((len(blocks), len(lines)), (2, 4))
        for i, notes in enumerate(('39', '59')):
            self.assertIn(notes, page)
            with tempfile.TemporaryDirectory() as d:
                made, said = (subprocess.run([sys.executable, '-B', f'{ROOT}/{l[0]}', *[x.replace('copy-test', d) for x in l[1:]]], capture_output=True, text=True, cwd=d).stdout for l in lines[2 * i:2 * i + 2])
                self.assertTrue(made.startswith(notes + ' notes written')); self.assertEqual(said, blocks[i]); self.assertEqual(sorted(os.listdir(d)), ['checks.jsonl', 'copy.mid'])
if __name__ == '__main__': unittest.main()
