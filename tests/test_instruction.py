"""SKILL.md: the kinds it lists are the ones in the book, and its script writes a file the check can read. Needs mido."""
import json, os, re, subprocess, sys, tempfile, unittest
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/skills/melody-book'; TEXT = open(SKILL + '/SKILL.md', encoding='utf8').read()
class Instruction(unittest.TestCase):
    def test_the_kinds(self):
        said = re.findall(r'`([^`]+)`', re.search(r'KIND is one of (.*?)\. `python3', TEXT)[1]); self.assertEqual(said, [k['kind'] for k in json.load(open(SKILL + '/book/kinds.json'))['kinds']])
    def test_the_script(self):
        code = re.sub('(?m)^   ', '', re.search(r'```python\n(.*?)```', TEXT, re.S)[1]); self.assertIn('notes = []', code)
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, '-c', code.replace('notes = []', 'notes = [(4 + i, 1, 60 + i % 5) for i in range(32)]')], cwd=d, check=True)
            out = subprocess.run([sys.executable, '-B', SKILL + '/book/book.py', 'check', d + '/melody.mid', '--bar1', '4'], capture_output=True, text=True).stdout
        self.assertTrue(out.startswith('32 notes, 1 line\n'), out)
    def test_every_file_and_option_it_names_exists(self):
        for f in re.findall(r'\{baseDir\}/([\w/.-]+)', TEXT): self.assertTrue(os.path.exists(f'{SKILL}/{f}'), f)
        for script, options in re.findall(r'\{baseDir\}/([\w/.-]+\.py)([^`]*)`', TEXT):
            for o in re.findall(r'--(\w+)', options): self.assertRegex(open(f'{SKILL}/{script}').read(), rf"['\"-]{o}\b", f'{script} --{o}')
    def test_the_description_fits_the_list(self): self.assertLess(len(re.search(r'^description: (.*)$', TEXT, re.M)[1]), 160)
if __name__ == '__main__': unittest.main()
