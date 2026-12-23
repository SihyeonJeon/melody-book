"""take.py: the draw, the reply for a finished file, and what it says about one that misses its layout. Needs mido, numpy, soundfile."""
import json, os, re, subprocess, sys, tempfile, unittest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE) + '/skills/melody-book'; sys.path[:0] = [HERE, SKILL, SKILL + '/book']
import midi
from test_book import CHORDS, FOLLOWS, KEY, PLAN, SCALE
def run(*a): p = subprocess.run([sys.executable, '-B', SKILL + '/take.py', *a], capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
class Take(unittest.TestCase):
    def test_draw(self):
        self.assertNotIn('Choose by these words', run('draw', '--kind', 'rs200')[1])
        with tempfile.TemporaryDirectory() as w:
            a, b = (run('draw', '--kind', 'rs200', '--workspace', w)[1] for _ in range(2)); s = re.search(r'seed (\d+)', a)[1]; self.assertNotEqual(s, re.search(r'seed (\d+)', b)[1])
            self.assertEqual(run('draw', '--kind', 'rs200', '--seed', s, '--workspace', w)[1], a); self.assertEqual(len(re.findall(r'^rs200-n\d+$', a, re.M)), 3); self.assertIn('no verdicts yet', a)
            subprocess.run([sys.executable, '-B', SKILL + '/verdicts.py', 'add', '--take', 't', '--words', 'less busy', '--workspace', w], check=True, capture_output=True); self.assertIn('the user said: less busy', run('draw', '--kind', 'rs200', '--workspace', w)[1])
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
    def test_a_layout_with_an_empty_half_is_passed_over(self):
        for (kind, seed), old, new in ((('rs200', 7), ['rs200-n114', 'rs200-n016', 'rs200-n121'], ['rs200-n114', 'rs200-n121', 'rs200-n067']), (('rs200/bridge', 5), ['rs200-n081', 'rs200-n019', 'rs200-n028'], ['rs200-n081', 'rs200-n019', 'rs200-n042'])):
            import book, random; every = [p for p in book.load('plans.json')['plans'] if kind in p['kinds']]; self.assertEqual([p['id'] for p in random.Random(seed).sample(every, 3)], old)
            with tempfile.TemporaryDirectory() as w: self.assertEqual(re.findall(r'^\w+-n\d+$', run('draw', '--kind', kind, '--seed', str(seed), '--workspace', w)[1], re.M), new)
        every = book.load('plans.json')['plans']; self.assertEqual((len(every), [p['id'] for p in every if not book.both_halves(p)]), (627, ['rs200-n016', 'rs200-n028']))
        for k in book.load('kinds.json')['kinds']: self.assertEqual(k['songs'], sum(k['kind'] in p['kinds'] for p in every))
    def test_a_missing_return_says_what_the_two_bars_share(self):
        import book, take, types
        with tempfile.TemporaryDirectory() as d:
            f = d + '/m.mid'; a = types.SimpleNamespace(file=f, bar1=4, key='C'); bar = lambda b, *at: [(4 * b + t, .5, p) for t, p in at]; put = lambda *n: midi.write(f, sorted(sum(n, [])))
            put(bar(1, (0, 60), (1, 62), (2, 64)), bar(2, (0, 60), (1, 62), (2.5, 64)))
            self.assertEqual(take.shared(a, ['bar 2 brings back bar 1, places only']), ' Bar 2 shares 2 of 3 notes with bar 1, and three in four are needed. Beats in bar 1 alone: 3; in bar 2 alone: 3.5.')
            put([(3.5, .5, 60)], bar(1, (0, 60), (1, 62)), bar(2, (0, 60), (1, 65)))
            self.assertEqual(take.shared(a, ['line 1 starts at bar 1 beat 1', 'bar 2 brings back bar 1, places and pitches']), ' Bar 2 shares 1 of 3 notes with bar 1, and three in four are needed. Beats in bar 1 alone: 4.5 of the bar before; in bar 2 alone: none; on the same beat with another pitch: 2. Notes before bar 1 count as part of bar 1.')
            self.assertNotIn('count as', take.shared(a, ['bar 3 brings back bar 2, places only'])); self.assertEqual(take.shared(a, ['last bar, no note']), '')
    def test_an_item_of_a_kind_it_has_not_met_passes_through(self):
        import book, take
        old = book.check; book.check = lambda *a: print('5 notes\n\nPlan x (rules)\n  lines: 1 in the plan, 1 in the melody\n  line 1 starts at bar 1 beat 1: found; ends at bar 2 beat 1: not found\n    something new about it: not found\n  a whole new thing (within 1): found\n    not checked, give --chords')
        try: good, extra = take.items('f', 'x', 'C', 'C', 4)
        finally: book.check = old
        self.assertEqual(good, [('line 1 starts at bar 1 beat 1', True), ('line 1 has its last note start at bar 2 beat 1', False), ('line 1 something new about it', False), ('a whole new thing (within 1)', True)]); self.assertEqual(extra, '')
    def test_a_change_after_a_version_was_sent_keeps_what_the_user_said(self):
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(d + '/t'); f = d + '/t/melody.mid'; go = lambda *w: run('finish', f, '--kind', 'rs200', '--seed', '5', '--plan', PLAN, '--key', KEY, '--chords', CHORDS, '--workspace', d, *w)[1]; put = lambda up: midi.write(f, [(s + 4, l, p + up) for s, l, p in FOLLOWS])
            put(0); self.assertIn('\nFINISHED.', go()); put(12); t = go(); self.assertIn('NOT CHECKED. You have sent a version of this melody already.', t); self.assertNotIn('MEDIA:', t)
            t = go('--words', 'an octave higher, please'); self.assertIn('Check 1 of 6. ', t); self.assertIn('\nFINISHED.', t); self.assertIn('the user said: an octave higher, please', run('draw', '--kind', 'rs200', '--workspace', d)[1])
    def test_earlier_words_stand_below_the_layouts_and_the_reply_says_what_was_done_about_them(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, '-B', SKILL + '/verdicts.py', 'add', '--take', 'first', '--plan', PLAN, '--words', 'too many repeats', '--workspace', d], check=True, capture_output=True)
            t = run('draw', '--kind', 'rs200', '--seed', '5', '--workspace', d)[1]; self.assertGreater(t.index('the user said: too many repeats'), t.index(PLAN + '\n')); self.assertGreater(t.index('Choose by these words.'), t.index('the user said: too many repeats'))
            f = d + '/melody.mid'; midi.write(f, [(s + 4, l, p) for s, l, p in FOLLOWS]); go = lambda *w: run('finish', f, '--kind', 'rs200', '--seed', '5', '--plan', PLAN, '--key', KEY, '--chords', CHORDS, '--workspace', d, *w)[1]
            t = go(); self.assertIn('NOT CHECKED. The user has said this', t); self.assertIn(f'first, layout {PLAN}: too many repeats', t); self.assertNotIn('MEDIA:', t); self.assertFalse(os.path.exists(d + '/checks.jsonl'))
            t = go('--heard', 'too many repeats:\nI took the layout with the fewest'); self.assertIn('the five lines below', t); self.assertEqual(t.strip().split('\n')[-4], 'What you said about earlier melodies: too many repeats: I took the layout with the fewest'); self.assertEqual(json.loads(open(d + '/checks.jsonl').readline())['heard'], 'too many repeats: I took the layout with the fewest')
            self.assertIn('\nWhat you said about earlier melodies: nothing that bears on this one.\n', go('--heard', 'none'))
    def test_finish(self):
        with tempfile.TemporaryDirectory() as d:
            f = d + '/melody.mid'; go = lambda: run('finish', f, '--kind', 'rs200', '--seed', '5', '--plan', PLAN, '--key', KEY, '--chords', CHORDS)[1]; put = lambda notes: midi.write(f, [(s + 4, l, p) for s, l, p in notes])
            put(SCALE); t = go(); self.assertIn('Check 1 of 6. ', t); self.assertIn('Not found: line 1 starts at beat 4 of the bar before bar 1', t); self.assertIn('\nNOT FINISHED. Change the melody', t); self.assertNotIn('MEDIA:', t)
            self.assertIn('Bar 5 shares ', t)
            for _ in range(6): t = go()                     # the same file again and again is one version
            self.assertIn('Check 1 of 6. ', t); self.assertIn('\nNOT FINISHED. This is the file of an earlier check, and a version counts once.', t)
            put(FOLLOWS); t = go(); self.assertIn('Check 2 of 6. ', t); self.assertIn('\nFINISHED.', t); self.assertNotIn('Not found', t); self.assertEqual(len(re.findall(r'^\| \d', t, re.M)), len(FOLLOWS)); self.assertIn('| 0 | 4 | G4 | 1 |', t)
            end = t.strip().split('\n')[-4:]; self.assertTrue(end[0].startswith(f'Kind rs200, seed 5, layout {PLAN}: ')); self.assertTrue(end[1].startswith('Copy check: ')); self.assertEqual(end[2:], [f'MEDIA:{os.path.abspath(d)}/melody.{x}' for x in ('mid', 'mp3')]); self.assertGreater(os.path.getsize(d + '/melody.mp3'), 100000)
            self.assertEqual([len(json.loads(l)['missing']) > 0 for l in open(d + '/checks.jsonl')], [True, False])
    def test_the_figure_on_notes_outside_the_chord_is_compared_and_never_missing(self):
        # sequence P15 of the comparison, written by gpt-5.6-terra with book-d: all 7 such notes go one step, the layout has about 7 in 10
        n = [(1, 0.5, 71), (1.5, 0.5, 73), (2.5, 0.5, 71), (3.5, 0.5, 68), (4, 0.5, 68), (4.5, 0.5, 70), (5, 0.5, 68), (5.5, 0.5, 70), (6, 0.75, 68), (9, 0.5, 73), (9.5, 0.5, 73), (10.5, 0.5, 70), (11.5, 0.5, 70), (12, 0.5, 73),
             (13, 0.75, 73), (15.5, 0.5, 70), (16, 0.5, 68), (16.5, 0.5, 75), (17, 0.5, 75), (17.5, 0.5, 75), (18, 0.75, 68), (19.5, 0.5, 71), (20, 0.5, 68), (20.5, 0.5, 70), (21, 0.5, 68), (21.5, 0.5, 68), (22, 0.75, 68), (23.5, 0.5, 73),
             (24, 0.5, 68), (24.5, 0.5, 68), (25, 0.5, 70), (25.5, 0.5, 71), (26, 0.5, 70), (27, 0.5, 75), (28, 1, 73)]
        out = 'notes outside the chord that move to another pitch go one scale step'
        with tempfile.TemporaryDirectory() as d:
            t = run('draw', '--kind', 'pop909/middle', '--seed', '15', '--workspace', d)[1]; self.assertIn('pop909-n216\n', t); self.assertEqual(len(re.findall(out, t)), len(re.findall(out + '; for comparison, never counted as missing\n', t))); self.assertIn(f'  about 7 in 10 {out}; for', t)
            f = d + '/melody.mid'; midi.write(f, [(s + 4, l, p) for s, l, p in n]); go = lambda: run('finish', f, '--kind', 'pop909/middle', '--seed', '15', '--plan', 'pop909-n216', '--key', 'G#m', '--chords', 'G#m | C#m | F# | B D# | G#m | C#m | F# | B G#', '--workspace', d)[1]; t = go(); told = f'26 of 26 items of the layout found. For comparison, not counted: in the layout about 7 in 10 {out}; in the melody 7 of 7.'
            self.assertIn('Check 1 of 6. ' + told, t); self.assertIn('\nFINISHED.', t); self.assertNotIn('Not found', t); self.assertIn(told, t.strip().split('\n')[-4])
            midi.write(f, [(s + 4, l, p) for s, l, p in n if s < 28]); os.remove(d + '/checks.jsonl'); t = go(); self.assertRegex(t, r'Not found: [^\n]*For comparison, not counted: '); self.assertIn('\nNOT FINISHED.', t); self.assertNotIn(out, t.split('Not found: ')[1].split(' For comparison')[0])
    def test_after_six_versions_it_finishes_and_names_what_is_missing(self):
        with tempfile.TemporaryDirectory() as d:
            for k in range(6): midi.write(d + '/melody.mid', [(s + 4, l, p + k) for s, l, p in SCALE]); t = run('finish', d + '/melody.mid', '--kind', 'rs200', '--seed', '5', '--plan', PLAN, '--key', KEY, '--chords', CHORDS)[1]; self.assertEqual('MEDIA:' in t, k == 5); self.assertNotIn('\nFINISHED', t)
        self.assertRegex(t, r'\nNO CHECKS LEFT, \d+ OF 21 ITEMS STILL MISSING\.'); self.assertIn('Not found: ', t.strip().split('\n')[-4])
if __name__ == '__main__': unittest.main()
