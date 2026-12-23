"""README.md against the files: every rate and count of the book that it states is read again from the shipped data. Standard library only."""
import json, os, re, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SKILL = ROOT + '/skills/melody-book'
def load(name):
    with open(f'{SKILL}/{name}', encoding='utf8') as f: return json.load(f)
with open(ROOT + '/README.md', encoding='utf8') as f: TEXT = f.read()
ROWS = {'A line stops and a new one starts at the middle': 'middle_stop', 'The last bar is left open': 'last_bar_open', 'The melody starts before bar 1': 'starts_before_the_bar', 'Most lines start inside the bar': 'starts_inside_the_bar',
        'Most lines open with the same pitch twice': 'knock', 'Bars 5 to 8 copy the rhythm of bars 1 to 4 with other pitches': 'copied_rhythm', 'Bar 4 ends away from the keynote, bar 8 on it': 'open_then_closed',
        'At least one in eight moves inside the lines stays on the same pitch': 'same_pitch_again', 'A third of the notes or more fall between two beats': 'between_beats', 'The most used pitch takes a quarter of the notes or more': 'one_pitch_returns',
        'After a jump of 5 semitones or more the melody goes on in the same direction, among melodies with such a jump': 'jump_goes_on'}
CARDS = {c['id']: c for g in load('book/cards.json')['findings'] for c in g['cards']}; KINDS = {k['kind']: k['songs'] for k in load('book/kinds.json')['kinds']}; PLANS = load('book/plans.json')['plans']; BODIES = ('rs200', 'pop909', 'cantopop')
WORDS = dict(zip('seven eleven twelve'.split(), (7, 11, 12)))
def pct(cell):
    """The files store rates with three decimals; the count behind one is recovered before it is rounded to a percentage."""
    rate, n = cell[:2]; return f'{round(rate * n) / n:.0%}'[:-1]
number = lambda w: WORDS.get(w) or int(w)
class Readme(unittest.TestCase):
    def said(self, pattern):
        found = re.findall(pattern, TEXT); self.assertTrue(found, pattern); return found
    def test_the_table_of_the_gap(self):
        rows = re.findall(r'^\| ([^|]+) \| (\d+)% \| (\d+)% \| (\d+)% \| (\d+)% \|$', TEXT, re.M); self.assertEqual(len(rows), number(self.said(r'these are (\w+)\.')[0]))
        for name, *values in rows:
            c = CARDS[ROWS[name]]; self.assertEqual([int(v) for v in values], [int(pct(x)) for x in [c['rates'][b] for b in BODIES] + [c['stock']]], name)
        head = self.said(r'corpus, (\d+) songs \| POP909, (\d+) songs \| Cantopop corpus, (\d+) songs \| Agent, (\d+) melodies')[0]; self.assertEqual([int(v) for v in head], [KINDS[b] for b in BODIES] + [CARDS['middle_stop']['stock'][1]])
    def test_the_counts(self):
        for n in self.said(r'of (\d+) (?:known )?songs (?:do|differ)'): self.assertEqual(int(n), sum(KINDS[b] for b in BODIES))
        self.assertEqual({number(n) for n in self.said(r'The book has (\w+) such cards') + self.said(r'`book\.py`, (\d+) cards')}, {len(CARDS)}); self.assertEqual({int(n) for n in self.said(r'(\d+) layouts, \d+ kinds') + self.said(r'all (\d+) layouts') + self.said(r'of the (\d+) layouts')}, {len(PLANS)}); self.assertEqual({int(n) for n in self.said(r'(\d+) kinds')}, {len(KINDS)})
        self.assertEqual(int(self.said(r'all (\d+) card rates')[0]), sum(len(c['rates']) for c in CARDS.values())); self.assertEqual(int(self.said(r'For (\d+) of the \d+ layouts it is above 50%')[0]), sum(p > .5 for p in load('limits.json')['p99'].values()))
    def test_the_cards_without_a_gap(self):
        shown = [re.search(r'(?<!not )shown on ([^;.]*)', c['gap']) for c in CARDS.values()]; none = sum(s is None for s in shown); one = sum(s is not None and s[1] == 'RS200' for s in shown)
        a, b = self.said(r'(\w+) cards show no gap to the agent in any corpus, and (\w+) shows? it in the Rolling Stone corpus only')[0]; self.assertEqual((a, b), ({2: 'Two'}[none], {1: 'one', 2: 'two'}[one]))
        c = CARDS['same_start_new_ending']; r = sorted(c['rates'][x] for x in BODIES); mine, low, high = self.said(r"in the agent's melodies \((\d+)%[^)]*\) as in the songs \((\d+)% to (\d+)%\)")[0]; self.assertEqual([mine, low, high], [pct(x) for x in (c['stock'], r[0], r[-1])])
    def test_the_layout_it_prints(self):
        import subprocess, sys; block = self.said(r'(?s)```text\n(rs200-n144.*?)```')[0]; out = subprocess.run([sys.executable, '-B', SKILL + '/book/book.py', 'plan', '--id', 'rs200-n144'], capture_output=True, text=True).stdout.strip(); self.assertEqual(block.strip().split('\n'), out.split('\n')[:-1])
if __name__ == '__main__': unittest.main()
