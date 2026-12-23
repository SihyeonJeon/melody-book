#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["mido==1.3.3"]
# ///
"""The copy check: how much of a layout's own song is met in a melody. It needs the three public corpora, which this skill leaves out.

  uv run --no-project --script songs.py get
        downloads the corpora (17 MB) from their owners, checks their hashes and keeps the songs on this machine
  uv run --no-project --script songs.py match melody.mid --key C [--plan ID] [--bar1 4]
        the match with the layout's song and its limit, and the nearest 8-bar stretch among all the songs

A note of a song is met when the melody has a note at the same half beat and on the same scale step, after the best single shift of
all steps up or down. The match is the share of the song's notes that are met. `take.py finish` refuses a melody whose match is above
30% and above its layout's limit in limits.json, or above 50%. The songs are kept outside the agent's workspace, in
~/.local/share/melody-book, or in the folder named by --songs or MELODY_BOOK_SONGS."""
import argparse, collections, csv, difflib, gzip, hashlib, io, json, os, random, re, sys, tarfile, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, HERE + '/book')
import book
FOLDER = os.environ.get('MELODY_BOOK_SONGS') or os.path.join(os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share'), 'melody-book')

GITHUB = 'https://codeload.github.com/{}/tar.gz/{}'
FILES = {    # name: (address, sha256, files used). For the GitHub archives the hash is taken over the files used, because GitHub may pack the same commit differently.
    'rock_corpus_v2-1.zip': ('https://rockcorpus.midside.com/versions/rock_corpus_v2-1.zip', '0869d2ca40274ae3c67fc9bbacd9a6b81802ed001445ec68ba72bdc80d01285a', None),
    'rs200_melody_nlt.zip': ('https://rockcorpus.midside.com/melodic_transcriptions/rs200_melody_nlt.zip', '92d2c3cf901533e146c69466e16826e0f49e353f25c1236b40dac4149cddd415', None),
    'rs200.txt': ('https://rockcorpus.midside.com/overview/rs200.txt', '7882b29b420e70b7493c66d593239f62a391ac62de84326af25e8ffdff8a1f3c', None),
    'cantopop.tar.gz': (GITHUB.format('jasonleeubc/Cantopop-corpus', '018e88540b917c40dc3f7248ed98908208544b54'), '592de3897d4b5f6f3842c3c79fc4fc8ccf19170334778149346af418b3aec9f4', r'(Humdrum-files/.*\.krn|.*list_final\.csv)$'),
    'pop909-structure.tar.gz': (GITHUB.format('Dsqvival/hierarchical-structure-analysis', '3a8d0d096e8dd2f62e38e48500bf0b230eeca585'), '95cf22b295de2cc6e368e751a8aacb6bddf2c2f1d843c7880329629a2de41c57', r'POP909/\d+/\w+\.txt$'),
    'pop909-cl.tar.gz': (GITHUB.format('AndyWeasley2004/POP909-CL-Dataset', '0e06063995ef237585c2ad48336cfae1b960beae'), '2af55058b1fe3cbfc5179319e94fb6d16e881dfedcd70c769f1aebdd390a8b37', r'(POP909_processed/\d+\.mid|POP909_chord_labels/\d+\.csv)$'),
}

# ---- the files
def tar(path, used):
    with tarfile.open(path) as t: return {m.name.split('/', 1)[1]: t.extractfile(m).read() for m in t if m.isfile() and '/' in m.name and re.match(used, m.name.split('/', 1)[1])}
def digest(path, used):
    if not used: return hashlib.sha256(open(path, 'rb').read()).hexdigest()
    h = hashlib.sha256()
    for n, d in sorted(tar(path, used).items()): h.update(f'{n} {hashlib.sha256(d).hexdigest()}\n'.encode())
    return h.hexdigest()
def get(folder):
    os.makedirs(folder, exist_ok=True)
    for name, (url, sha, used) in FILES.items():
        p = os.path.join(folder, name)
        if not os.path.exists(p):
            print('getting', url, flush=True); urllib.request.urlretrieve(url, p + '.part'); os.replace(p + '.part', p)
        if digest(p, used) != sha: sys.exit(f'{p} differs from the file the book was measured from; delete it and try again')
    songs = [{**s, 'body': b} for b, f in (('rs200', rolling_stone), ('pop909', pop909), ('cantopop', cantopop)) for s in f(folder)]
    with gzip.open(os.path.join(folder, 'songs.json.gz'), 'wt') as f: json.dump(songs, f)
    n = collections.Counter(s['body'] for s in songs); print('kept', ', '.join(f'{v} songs from {k}' for k, v in n.items()), 'in', folder)
def load(folder):
    with gzip.open(os.path.join(folder, 'songs.json.gz'), 'rt') as f: return json.load(f)

# ---- one shape for every corpus: beats from the first downbeat, notes [start, length, MIDI number], chords [start, end, root, quality], key [tonic, mode],
#      sections [start, end, label, role or None], L beats in a bar
def song(id, notes, chords, key, L, sections, **more):
    line = []
    for a, l, p in sorted((round(a * 48) / 48, round(l * 48) / 48, int(p)) for a, l, p in notes):
        if line and abs(line[-1][0] - a) < 1e-6:                   # of two notes that start together the higher one
            if p > line[-1][2]: line[-1] = [a, l, p]
            continue
        if line: line[-1][1] = min(line[-1][1], a - line[-1][0])
        line.append([a, l, p])
    return dict(id=str(id), notes=line, chords=[list(c) for c in sorted(chords)], key=list(key) if key else None, L=L, sections=[list(s) for s in sections], **more)
def usable(s, lengths=True):
    """enough notes, a key that most of them are in, and no overlaps"""
    N = s['notes']
    if len(N) < 8 or not s['key'] or any(l <= 0 for _, l, _ in N) or not all(30 <= p <= 100 for *_, p in N): return False
    if any(b[0] < a[0] + a[1] - 1e-6 for a, b in zip(N, N[1:])) or any(b[0] < a[1] - 1e-6 for a, b in zip(s['sections'], s['sections'][1:])): return False
    k = {(s['key'][0] + x) % 12 for x in ((0, 2, 4, 5, 7, 9, 11) if s['key'][1] == 'maj' else (0, 2, 3, 5, 7, 8, 10))}
    return not lengths or sum(p % 12 in k for *_, p in N) / len(N) >= .75

# ---- Rolling Stone corpus: melodies from the timed note lists, chords and section names from the harmonic analysis of the same person
ROMAN = {'I': 0, 'II': 2, 'III': 4, 'IV': 5, 'V': 7, 'VI': 9, 'VII': 11}
FELT = {'12/8': 4, '6/8': 2, '9/8': 3, '2/4': 2, '3/4': 3, '4/4': 4, '1/4': 1, '7/8': 3.5}      # felt beats in a bar
ROLES = [('Inst', 'instrumental'), ('Chend', 'chorus'), ('Ch', 'chorus'), ('CP', 'chorus'), ('CV', 'chorus'), ('Vr', 'verse'), ('VP', 'verse'), ('Vend', 'verse'), ('Rf', 'refrain'), ('Pc', 'pre-chorus'), ('Prec', 'pre-chorus'), ('Br', 'bridge'), ('Bk', 'instrumental'), ('In', 'intro'), ('So', 'instrumental'), ('Ou', 'outro'), ('Co', 'outro'), ('Fadeout', 'outro'), ('FP', 'outro'), ('Tg', 'tag'), ('Ln', 'link'), ('Li', 'link')]
role = lambda n: next((r for k, r in ROLES if n.strip().startswith(k)), None)
def roman(c):
    m = re.match(r'^([#b]?)([IViv]+)(.*)$', c.split('/')[0])
    if not m or m[2].upper() not in ROMAN: return None
    a, n, x = m.groups(); r = ROMAN[n.upper()] + (a == '#') - (a == 'b'); q = 'maj' if n.isupper() else 'min'
    if x[:1] in ('o', 'h', 'x'): q = 'dim'
    elif x.startswith('a'): q = 'aug'
    elif 's4' in x: q = 'sus4'
    elif 's2' in x: q = 'sus2'
    elif x.startswith('5'): q = '5'
    if '/' in c: b = roman(c.split('/')[1]); r += b[0] if b else 0
    return r % 12, q
class Harmony:
    """a .har file: rules that expand to bars. bars [{metre, key, chords}], sections [(first bar, last bar + 1, name, role)]"""
    def __init__(s, text):
        s.rules = {}; s.bars = []; s.sections = []; s.key = None; s.metre = '4/4'; s.last = None
        for l in text.split('\n'):
            l = l.split('%')[0].strip()
            if ':' in l: k, v = l.split(':', 1); s.rules[k.strip()] = v
        s.walk('S', None, 0)
    def named(s, n, d=0): return role(n) is not None or (d < 6 and any(s.named(x, d + 1) for x in re.findall(r"\$([A-Za-z0-9_']+)", s.rules.get(n, ''))))
    def walk(s, n, inside, d):
        key, metre = s.key, s.metre; cell = []
        for t in re.findall(r"\[[^\]]*\]|\$[A-Za-z0-9_']+(?:\*\d+)?|\|(?:\*\d+)?|[^\s|\[\]$]+", s.rules[n]):
            if t[0] == '[':
                if '/' in t or t == '[0]': s.metre = t[1:-1]
                else: s.key = book.pc(t[1:-1])
            elif t[0] == '$':
                m = re.match(r"\$([A-Za-z0-9_']+)(?:\*(\d+))?", t); k = m[1]
                for _ in range(int(m[2] or 1)):
                    if inside is None and (role(k) or not s.named(k)): a = len(s.bars); s.walk(k, k, d + 1); s.sections.append((a, len(s.bars), k, role(k)))
                    else: s.walk(k, inside, d + 1)
            elif t[0] == '|':
                b = len(s.bars)
                for turn in range(int(t[2:]) if '*' in t else 1):
                    out = []
                    for i, x in enumerate(cell if turn == 0 else []):
                        if x == '.': continue
                        z = None if x == 'R' else roman(x)
                        if x == 'R': s.last = None; out.append((i / len(cell), None))
                        elif z: s.last = ((s.key + z[0]) % 12, z[1]); out.append((i / len(cell), s.last))
                    if not out or out[0][0] > 0: out.insert(0, (0, s.bars[-1]['chords'][-1][1] if s.bars else None))
                    s.bars.append(dict(metre=s.metre, key=s.key, chords=out))
                if inside is None: s.sections.append((b, len(s.bars), 'x', None))
                cell = []
            else: cell.append(t)
        s.key, s.metre = s.key if key is None else key, metre
def rolling_stone(folder):
    years = {v[0]: int(v[4]) for v in (l.split('\t') for l in open(f'{folder}/rs200.txt', encoding='latin-1')) if len(v) > 4 and v[4]}
    H, M = zipfile.ZipFile(f'{folder}/rock_corpus_v2-1.zip'), zipfile.ZipFile(f'{folder}/rs200_melody_nlt.zip')
    for f in sorted(n for n in M.namelist() if n.startswith('rs200_melody_nlt/') and n.endswith('.nlt')):
        name, who = re.match(r'.*/(.*)_(dt|tdc)\.', f).groups(); h = Harmony(H.read(f'rock_corpus_v2-1/rs200_harmony/{name}_{who}.har').decode('latin-1'))
        beats = [FELT.get(b['metre'], 4) for b in h.bars]; at = [0]
        for b in beats: at.append(at[-1] + b)
        notes = set()
        for v in map(str.split, M.read(f).decode('latin-1').split('\n')):
            if len(v) < 4 or v[0] == 'Error:': continue
            k = int(float(v[1])); part = float(v[1]) - k                                    # bar number and place in the bar
            if k >= len(beats): beats.append(beats[-1] if beats else 4); at.append(at[-1] + beats[-1])
            near = min((abs(part - z / q), q, z / q) for q in (16, 12, 24, 32) for z in range(q + 1) if abs(part - z / q) < .0061 or q == 32)[2]
            near = min(((q != 16, q, z / q) for q in (16, 12, 24, 32) for z in range(q) if abs(part - z / q) <= .0055), default=(1, 1, near))[2]
            notes.add((at[k] + near * beats[k], int(v[2])))
        notes = sorted(notes); notes = [(a, notes[i + 1][0] - a if i + 1 < len(notes) else 1, p) for i, (a, p) in enumerate(notes)]; notes = [n for n in notes if n[1] > 0]; chords = []
        for i, b in enumerate(h.bars):
            c = b['chords']
            for j, (a, z) in enumerate(c):
                x, y = at[i] + a * beats[i], at[i] + (c[j + 1][0] if j + 1 < len(c) else 1) * beats[i]
                if z is None: continue
                if chords and chords[-1][2:] == z and abs(chords[-1][1] - x) < 1e-6: chords[-1] = (chords[-1][0], y) + z
                else: chords.append((x, y) + z)
        metres = [b['metre'] for b in h.bars]; metre = max(set(metres), key=metres.count); keys = [b['key'] for b in h.bars if b['key'] in range(12)]; k = max(set(keys), key=keys.count)
        third = sum((p - k) % 12 == 4 for *_, p in notes) - sum((p - k) % 12 == 3 for *_, p in notes)
        tonic = sum((y - x) * (1 if q in ('maj', 'aug') else -1) for x, y, r, q in chords if r == k and q in ('maj', 'min', 'aug', 'dim'))
        year = years.get(name) or years[max(years, key=lambda y: difflib.SequenceMatcher(None, y, name).ratio())]     # four file names are spelled another way in the list
        s = song(name, notes, chords, (k, 'min' if tonic < 0 or (tonic == 0 and third < 0) else 'maj'), FELT.get(metre, 4), [(at[a], at[b], l, r) for a, b, l, r in h.sections if b > a], year=year, compound=metre in ('12/8', '6/8', '9/8'))
        if usable(s, False): yield s

# ---- POP909: melodies, barlines and people's section letters from the structure set; chords from POP909-CL, only where both sets put the barline in the same place
def melody_of(data):
    import mido
    m = mido.MidiFile(file=io.BytesIO(data)); notes, metres = [], []
    for t in m.tracks:
        c = 0
        for x in t:
            c += x.time
            if x.type == 'time_signature': metres.append((x.numerator, x.denominator))
            if t.name == 'MELODY' and x.type == 'note_on' and x.velocity: notes.append((c / 480, x.note))
    return notes, metres, m.ticks_per_beat
def offset(a, b):
    """beats that lay b on a, and the share of a's notes met then"""
    A = {(round(t * 4), p) for t, p in a}; C = collections.Counter(); by = collections.defaultdict(list)
    for t, p in b: by[p].append(round(t * 4))
    for t, p in A: C.update(t - x for x in by[p])
    if not C: return 0, 0
    d = C.most_common(1)[0][0]; return d / 4, len(A & {(round(t * 4) + e + d, p) for t, p in b for e in (-1, 0, 1)}) / len(A)
CL = {'M': 'maj', 'm': 'min', 'm7': 'min', 'M7': 'maj', 'D7': 'maj', 'sus4': 'sus4', 'sus2': 'sus2', 'o': 'dim', '/o7': 'dim', 'o7': 'dim', '+': 'aug', '+7': 'aug', 'mM7': 'min'}
def pop909(folder):
    S, C = (tar(f'{folder}/{n}', FILES[n][2]) for n in ('pop909-structure.tar.gz', 'pop909-cl.tar.gz')); words = lambda i, n: S[f'POP909/{i}/{n}.txt'].decode()
    for i in sorted({n.split('/')[1] for n in S}):
        t = 0; notes = []; end = 0; sections = []; a = 0
        for p, k in (map(int, l.split()) for l in words(i, 'melody').split('\n') if l.split()):
            if p: notes.append((t / 4, k / 4, p))
            t += k
        for l in words(i, 'finalized_chord').split('\n'):
            if l.strip(): end += float(l.split(']')[1].split()[-1])
        k = words(i, 'analyzed_key').split(); k = (book.pc(k[0].split(':')[0]), k[0].split(':')[1][:3]) if len(k) == 1 else None
        for l, n in re.findall(r'([A-Za-z]+)(\d+)', words(i, 'human_label1')): sections.append((a * 4, (a + int(n)) * 4, l + n, None)); a += int(n)
        s = song(i, notes, [], k, 4, sections, tempo=float(words(i, 'tempo').split()[0])); f = f'POP909_processed/{i}.mid'
        if not usable(s) or f not in C: continue
        m, metres, tpb = melody_of(C[f]); d, met = offset([(x[0], x[2]) for x in s['notes']], m); o = round(d)
        if met < .9 or not metres or metres[0] != (4, 4) or tpb != 480 or abs(d - o) > .26 or o % 4: continue
        rows = list(csv.DictReader(io.StringIO(C[f'POP909_chord_labels/{i}.csv'].decode()))); s['chords'] = []
        for x, y in zip(rows, rows[1:] + [None]):
            a, b = float(x['offset_qb']) + o, float(y['offset_qb']) + o if y else end
            if x['root'] != 'N' and b > a: s['chords'].append([a, b, book.pc(x['root']), CL.get(x['quality'], 'maj')])
        yield s

# ---- Cantopop corpus: Humdrum files, no chords
CANTO = {'verse': 'verse', 'strophe': 'verse', 'chorus': 'chorus', 'prechorus': 'pre-chorus', 'bridge': 'bridge'}
def length(x):
    m = re.search(r'(\d+)(?:%(\d+))?(\.*)', x)
    if not m or 'q' in x or 'Q' in x: return 0
    return (4 * int(m[2] or 1) / int(m[1]) if int(m[1]) else 8.) * (2 - .5 ** len(m[3]))
def pitch(x):
    m = re.search(r'([a-gA-G])\1*', x); s = m.group(); r = x[m.end():]; p = book.pc(s[0].upper()) + (60 + 12 * (len(s) - 1) if s[0].islower() else 48 - 12 * (len(s) - 1))
    return p + (len(r) - len(r.lstrip('#'))) - (len(r) - len(r.lstrip('-')))
def cantopop(folder):
    T = tar(f'{folder}/cantopop.tar.gz', FILES['cantopop.tar.gz'][2]); years = {r['ID']: int(r['Year']) for r in csv.DictReader(io.StringIO(next(v for k, v in T.items() if k.endswith('.csv')).decode('utf-8-sig')))}
    for f in sorted(n for n in T if n.endswith('.krn')):
        i = os.path.basename(f)[:-4]; t = 0.; N, S, M, K, bars = [], [], [], [], []; tie = False
        for x in (l.split('\t')[0] for l in T[f].decode('utf8', 'replace').replace('\r\n', '\n').split('\n')):
            if not x or x[0] == '!' or x.startswith('**'): continue
            if x[0] == '=': bars.append(t)
            elif x[0] == '*':
                if m := re.match(r'\*M(\d+)/(\d+)$', x): M.append((t, int(m[1]), int(m[2])))
                elif m := re.match(r'\*([A-Ga-g])([#-]*):', x): K.append((t, (book.pc(m[1].upper() + m[2].replace('-', 'b')), 'maj' if m[1].isupper() else 'min')))
                elif x.startswith('*>'): S.append((t, x[2:].strip()))
            elif x != '.':
                y = x.split(' ')[-1]; d = length(y)
                if 'r' in x: tie = False
                elif d:
                    if tie and N and (']' in x or '_' in x): N[-1][1] = t + d - N[-1][0]
                    else: N.append([t, d, pitch(re.sub(r'[^a-gA-G#\-\d.%nqQ]', '', y))])
                    tie = '[' in x or '_' in x
                t += d
        if not M or not K: continue
        most = lambda V: collections.Counter({v: sum(b[0] - a[0] for a, b in zip(V, V[1:] + [(t,)]) if a[1:] == v) for v in dict.fromkeys(a[1:] for a in V)}).most_common(1)[0][0]
        n, d = most(M); unit = 1.5 if d == 8 and n % 3 == 0 else 4 / d; W = round(n * 4 / d / unit); two = W == 2 and unit != 1.5     # 2/4: two written bars count as one
        first = bars[0] if bars and 0 < bars[0] < n * 4 / d - 1e-6 else 0.; q = lambda v: (v - first) / unit; lines = sorted({round(q(b), 4) for b in bars} | {0.})
        def bar(x):
            """section names stand where the voice enters: the next barline when it is two beats away or less (one in 2/4), otherwise the one just passed"""
            lo = [b for b in lines if b <= x + .01]; hi = [b for b in lines if b > x + .01]; lo = lo[-1] if lo else 0.
            return lo if x - lo < .02 or not hi or hi[0] - x > (1. if two else 2.) + .01 else hi[0]
        g = []
        for a, l in S:
            z = bar(q(a))
            if not g or z > g[-1][0]: g.append((z, l))
        s = song(i, [(q(a), l / unit, p) for a, l, p in N], [], most(K)[0], 4 if two else W, [(a, b, l, CANTO.get(l, 'other')) for (a, l), (b, _) in zip(g, g[1:] + [(bar(q(t)) if t else 0, '')]) if b > a], year=years.get(i), keys=[[q(a), k] for a, k in K], compound=unit == 1.5)
        if usable(s): yield s

# ---- songs to sung sections, each counted from its own bar 1
def sections(s):
    """(book.Section, role or 'section', turn) for each sung section of 2 to 24 whole bars"""
    N, L = s['notes'], s['L']; st = [x[0] for x in N]; turns = collections.Counter(); out = []
    for a, b, l, r in s['sections']:
        if not (r in ('verse', 'chorus', 'refrain', 'pre-chorus', 'bridge') if r else s['body'] == 'pop909' and l[0].isupper() and l[0] != 'X'): continue
        bars = (b - a) / L; i = next((k for k, x in enumerate(st) if x >= a - 1e-6), None)
        if abs(bars - round(bars)) > 1e-6 or not 2 <= bars <= 24 or i is None: continue
        j = i                                                       # notes in the last two beats before the bar line belong here when they follow a stop
        while j > 0 and st[j - 1] >= a - 2 and st[j] - st[j - 1] < 1.5 - 1e-6: j -= 1
        if not (j < i and (j == 0 or st[j] - st[j - 1] >= 1.5 - 1e-6)): j = i
        k = next((q for q, x in enumerate(st) if x >= b - 1e-6), len(N)); e = k     # and such notes before the next section belong to that one
        while e > i and st[e - 1] >= b - 2 and e < len(N) and st[e] - st[e - 1] < 1.5 - 1e-6: e -= 1
        if not (i < e < k and st[e] - st[e - 1] >= 1.5 - 1e-6): e = k
        if e - j < 6: continue
        key = ([k for x, k in s['keys'] if x <= a + 1] or [s['keys'][0][1]])[-1] if s.get('keys') else s['key']; turns[l] += 1
        out.append((book.Section([(x[0] - a, x[2]) for x in N[j:e]], int(round(bars)), [(p - a, q - a, c, d) for p, q, c, d in s['chords'] if q > a - 2 and p < b] if L == 4 else [], tuple(key)), r or 'section', turns[l]))
    return out
def measured(songs):
    """the sections behind the book, in the order they were measured: (song, section, role, is it the song's first)"""
    out = []
    for s in songs:
        if s['L'] != 4 or s.get('compound'): continue
        seen = set()
        for x, r, turn in sections(s):
            if x.bars == 8 and turn == 1 and r not in seen: out.append((s, x, r, not seen)); seen.add(r)
    return out
def ids(M):
    """the plan ids of those sections. They were drawn by chance, so an id says nothing about its song"""
    R = random.Random(20261224); num = {}
    for b in ('rs200', 'pop909', 'cantopop'):
        mine = [i for i, (s, *_) in enumerate(M) if s['body'] == b]; n = list(range(1, len(mine) + 1)); R.shuffle(n); num.update({i: f'{b}-n{x:03d}' for i, x in zip(mine, n)})
    return [num[i] for i in range(len(M))]

# ---- the match
def places(section): return sorted({(book.g(x[0]), x[2]) for x in section.n})
def of_file(path, key, bar1):
    """the melody in a MIDI file, as places"""
    n = [(t - bar1, p) for t, p in book.midi(path)]; return places(book.Section([x for x in n if -4 <= x[0] < 32], 8, (), book.key(key)))
def met(mine, song):
    """(share of the song's notes that are met under the best single shift, where those notes stand); both are lists of (half beat, scale step)"""
    A = collections.defaultdict(set)
    for t, y in mine: A[t].add(y)
    shift = collections.Counter(z - y for t, z in song for y in A.get(t, ())).most_common(1)
    if not shift: return 0., []
    at = [t for t, z in song if z - shift[0][0] in A.get(t, ())]; return shift[0][1] / len(song), at
def stretches(songs):
    """every 8-bar stretch of every sung section of 4 bars or more, at each bar, with 12 notes or more"""
    for s in songs:
        if s['L'] != 4: continue
        for x, r, turn in sections(s):
            for w in range(max(1, x.bars - 7) if x.bars >= 4 else 0):
                n = [(book.g(q[0]) - 8 * w, q[2]) for q in x.n if (w * 4 if w else -4) - 1e-6 <= q[0] < (w + 8) * 4 - 1e-6]
                if len(n) >= 12: yield s, sorted(set(n))
def place(workspace=None):
    """where the corpora are kept, or None when the script is outside a skills folder and no workspace is given"""
    up = os.path.dirname(HERE); base = workspace or (os.path.dirname(up) if os.path.basename(up) == 'skills' else None)
    return base and os.path.join(base, 'melody-book', 'corpora')
def limit(plan):
    """the match above which a melody is refused: 30%, or what 99 in 100 random melodies written to the layout stayed at when that is higher, and never more than 50%"""
    with open(HERE + '/limits.json', encoding='utf8') as f: return max(.3, min(.5, json.load(f)['p99'][plan]))
def own(folder, path, key, plan, bar1):
    """the melody against its layout's song: {match, limit, over, bars that hold the shared notes, song}; None when the songs are not on this machine"""
    if not os.path.exists(os.path.join(folder, 'songs.json.gz')): return None
    M = measured(load(folder)); at = {q: m for q, m in zip(ids(M), M)}
    if plan not in at: sys.exit('no such layout')
    s, x = at[plan][:2]; v, where = met(of_file(path, key, bar1), [(book.g(z[0]), z[2]) for z in x.n]); n = collections.Counter(max(0, t // 8 + 1) for t in where)
    return dict(match=v, limit=limit(plan), over=round(v, 3) > limit(plan), bars=sorted(b for b in n if n[b] >= 2) or sorted(n), song=s)

if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('do', choices=['get', 'match']); A.add_argument('file', nargs='?')
    A.add_argument('--key', default='C'); A.add_argument('--plan'); A.add_argument('--bar1', type=float, default=4); A.add_argument('--songs', default=FOLDER); A.add_argument('--name', action='store_true', help="also print the corpus's own number or file name of a song")
    a = A.parse_args(); tell = lambda s: f' ({s["body"]} {s["id"]})' if a.name else ''
    if a.do == 'get': get(a.songs); sys.exit()
    if not a.file: A.error('match needs a MIDI file')
    if not os.path.exists(os.path.join(a.songs, 'songs.json.gz')): print(f'not run: no songs in {a.songs}; `songs.py get` fetches them'); sys.exit(3)
    if a.plan: r = own(a.songs, a.file, a.key, a.plan, a.bar1); print(f"the layout's song{tell(r['song'])}: {r['match']:.0%} of its notes met, limit {r['limit']:.0%}: {'over' if r['over'] else 'under'}")
    mine = of_file(a.file, a.key, a.bar1); v, s, k = max(((met(mine, n)[0], s, len(n)) for s, n in stretches(load(a.songs))), key=lambda q: q[0]); print(f'the nearest 8-bar stretch among all the songs{tell(s)}: {v:.0%} of its {k} notes met')
