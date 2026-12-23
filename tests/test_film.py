"""The two runs recorded for the video: comparison/film/README.md and AMENDMENTS.md against what comparison/film.py computes, and the files against the log. The test of the refusal needs the songs and mido, numpy, soundfile; the others the standard library only."""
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
class Film(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.shown, cls.thirty, cls.last, cls.versions, cls.plain = film.show()
    def test_the_page_has_what_the_program_prints(self): self.assertIn(self.shown, text('film/README.md'))
    def test_every_version_is_the_file_in_the_log(self):
        for w, n in (('w1', 3), ('w2', 2)):
            L = film.log(w); self.assertEqual([x['run'] for x in L], list(range(1, n + 1))); self.assertEqual(sorted(x for x in os.listdir(f'{ROOT}/comparison/film/{w}') if x.startswith('check-')), sorted(f'check-{i}.{e}' for i in range(1, n + 1) for e in ('mid', 'py')))
            for x in L:
                with open(f'{ROOT}/comparison/film/{w}/check-{x["run"]}.mid', 'rb') as f: self.assertEqual(hashlib.sha256(f.read()).hexdigest(), x['sha256'])
    def test_the_rule(self): self.assertEqual([film.rule(w, self.last[w], self.thirty) for w in film.RUNS], [(True, False), (True, True)])
    def test_the_counts_in_the_section(self):
        s = text('AMENDMENTS.md').split('## Which run the video shows')[1]; two = lambda v: f'{v:.2f}'.lstrip('0')
        for name, path in (('w2', 'film/w2/check-2.mid'), ('plain', 'thirty/takes/plain-P05.mid')): self.assertIn('%s (%d of %d' % (two((self.last.get(name) or self.plain)[film.rows.MOVES[0]]), *one_way(melody(path))), s)
        for x, words in zip(film.THREE, ('waits equal to the wait before', 'changes of pitch of one scale step', 'changes of pitch of a fourth or more')): self.assertIn('%s (%s to %s)' % (words, *map(two, film.band(self.thirty, x))), s)
        self.assertIn('Equal waits %s, one-step moves %s, leaps of a fourth or more %s' % tuple(two(self.last['w2'][x]) for x in film.THREE), s)
        for x, words in ((film.rows.MOVES[0], 'moves inside a run of three or more one way'), (film.THREE[0], 'waits equal to the wait before')): self.assertIn(f'| {words} | ' + ' | '.join(two(t[x]) for t in (self.plain, self.last['w1'], self.last['w2'])) + ' |', s)
        for v in (1, 3): self.assertEqual(sum(x == .5 for x in film.lengths(f'{ROOT}/comparison/film/w1/check-{v}.mid')), 47)
    def test_what_changed_in_w2(self):
        a, b = (list(zip(melody(f'film/w2/check-{i}.mid'), film.lengths(f'{ROOT}/comparison/film/w2/check-{i}.mid'))) for i in (1, 2)); self.assertEqual(len(a), len(b)); d = [(x, y) for x, y in zip(a, b) if x != y]
        self.assertEqual([(x[0][0], x[1], y[0][0], y[1]) for x, y in d], [(4 * bar + s, 1, 4 * bar + t, .5) for bar in (1, 3, 5, 7) for s, t in ((0, .5), (1, 1.25))]); self.assertEqual([(x[0][1], y[0][1]) for x, y in d if x[0][1] != y[0][1]], [(70, 67)])
    def test_the_second_message(self):
        page = text('film/README.md'); L = [json.loads(l) for l in text('film/w2/second-message.jsonl').splitlines()]; before = json.loads(text('film/w2/transcript.jsonl').splitlines()[-1]); self.assertEqual(L[0]['parentId'], before['id']); self.assertIn('> ' + L[0]['message']['content'] + '\n', page)
        ran = [x['message']['content'][0]['text'] for x in L if x['message'].get('toolName') == 'exec']; self.assertEqual(len(ran), 1); self.assertIn('```text\n' + ran[0] + '\n```', page); self.assertIn(ran[0], L[-1]['message']['content'][0]['text']); self.assertEqual(len(L[-1]['message']['content']), 1)
    @unittest.skipUnless(os.path.exists(songs.FOLDER + '/songs.json.gz'), 'needs the songs, from `songs.py get`')
    def test_the_refusal(self):
        page = text('film/README.md'); block = re.search(r'(?s)```text\n(Check 1 of 6.*?)```', page)[1]; lines = [shlex.split(l) for l in re.findall(r'(?m)^uv run --no-project --script (comparison/film/make_copy.py .*|skills/melody-book/take.py .*)$', page)]; self.assertEqual(len(lines), 2)
        with tempfile.TemporaryDirectory() as d:
            made, said = (subprocess.run([sys.executable, '-B', f'{ROOT}/{l[0]}', *[x.replace('copy-test', d) for x in l[1:]]], capture_output=True, text=True, cwd=d).stdout for l in lines)
            self.assertTrue(made.startswith('59 notes written')); self.assertEqual(said, block); self.assertEqual(sorted(os.listdir(d)), ['checks.jsonl', 'copy.mid'])
if __name__ == '__main__': unittest.main()
