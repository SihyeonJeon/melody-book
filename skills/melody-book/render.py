# /// script
# requires-python = ">=3.10"
# dependencies = ["mido==1.3.3", "numpy>=1.26", "soundfile==0.14.0"]
# ///
"""Render a melody with its chords and a bass under it, so that a person can hear it.

  uv run --script render.py melody.mid melody.mp3 --chords "Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C" --bar1 4

--chords  one entry per bar between | signs; chords inside a bar share it equally. Leave it out to hear the melody alone.
--bar1    how many beats of the file come before bar 1 (4 when the file has a free bar at the start).

Pitches, starts and lengths are the ones in the MIDI file. The file's instruments and velocities are not used: the melody is a
flute, the chords an electric piano, the bass a fingered bass, all from FluidR3 (see sounds/LICENSE). Output is MP3, WAV, FLAC or
OGG by file name, at -16 LUFS, with the melody 6 LU above the backing."""
import argparse, json, os, re, sys
from itertools import product
import mido, numpy as np, soundfile as sf

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sounds')
SR, TARGET, MARGIN, TAIL = 44100, -16.0, 6.0, 1.5

# ---- chords
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def pitch_class(name):
    return (STEP[name[0].upper()] + sum(1 if c in '#♯' else -1 for c in name[1:])) % 12
def chord(symbol):
    """'F#m7/E' -> bass pitch class, pitch classes above it"""
    m = re.fullmatch(r'([A-Ga-g][#b♯♭]?)([^/]*(?:/9[^/]*)?)(?:/([A-Ga-g][#b♯♭]?))?', symbol)
    if not m: sys.exit(f'chord not understood: {symbol}')
    root, q = pitch_class(m[1]), m[2].replace('Δ', 'maj7').replace('M', 'maj').replace('♭', 'b').replace('♯', '#').replace('(', '').replace(')', '')
    major7 = 'maj' in q
    minor = bool(re.match(r'(min|mi|m|-)(?!aj)', q))
    third, fifth = (3 if minor else 4), 7
    if q.startswith(('dim', '°', 'o')): third, fifth = 3, 6
    if q.startswith('ø') or 'b5' in q: third, fifth = (3 if q.startswith('ø') or minor else third), 6
    if q.startswith(('aug', '+')) or '#5' in q: fifth = 8
    if 'sus2' in q: third = 2
    elif 'sus' in q: third = 5
    n = [0, third, fifth]
    if q == '5': n = [0, 7]
    if q.startswith(('dim7', '°7', 'o7')): n.append(9)
    elif '6' in q: n.append(9)
    elif major7 and re.search(r'7|9|11|13', q): n.append(11)
    elif re.search(r'7|(?<!add)(?<!/)(?<!b)(?<!#)(9|11|13)', q) or q.startswith('ø'): n.append(10)
    if 'b9' in q: n.append(1)
    elif '#9' in q: n.append(3)
    elif '9' in q: n.append(2)
    if '13' in q: n.append(9)
    if len(n) > 4: n.remove(0)                              # the bass has the root
    if len(n) > 4 and 7 in n: n.remove(7)
    return pitch_class(m[3]) if m[3] else root, sorted({(root + x) % 12 for x in n})
def backing(text):
    """(start beat, beats, bass note, chord notes) for each chord; chord notes stay near the ones before"""
    out, last = [], None
    bars = text.strip().strip('|').split('|')
    for b, bar in enumerate(bars):
        names = bar.split()
        for i, name in enumerate(names):
            bass, pcs = chord(name)
            options = [sorted(v) for v in product(*[[p for p in range(50, 68) if p % 12 == c] for c in pcs])]
            options = [v for v in options if v[-1] - v[0] <= 14] or options
            near = lambda v: (sum(abs(x - y) for x, y in zip(v, last)) if last else 0) + abs(sum(v) / len(v) - 57.5)
            last = min(options, key=near)
            out.append((b * 4 + i * 4 / len(names), 4 / len(names), next(p for p in range(33, 45) if p % 12 == bass), last))
    return out, len(bars) * 4

# ---- the MIDI file
def read(path):
    try: f = mido.MidiFile(path)
    except Exception as e: sys.exit(f'{path} cannot be read as MIDI ({e}). Write it again with the mido library.')
    q, notes, tempo = f.ticks_per_beat, [], []
    for track in f.tracks:
        t, on = 0, {}
        for m in track:
            t += m.time
            if m.type == 'set_tempo': tempo.append((t / q, m.tempo))
            elif m.type == 'note_on' and m.velocity: on.setdefault((m.channel, m.note), []).append(t)
            elif m.type in ('note_on', 'note_off') and on.get((m.channel, m.note)): notes.append((on[m.channel, m.note].pop(0) / q, t / q, m.note))
        if any(on.values()): sys.exit(f'{path} has a note that never ends.')
    if not notes: sys.exit(f'{path} has no notes.')
    return sorted(notes), sorted(tempo) or [(0, 500000)], bool(tempo)
def clock(tempo):
    def seconds(beat):
        s, at, v = 0.0, 0.0, 500000
        for b, w in tempo:
            if b >= beat: break
            s, at, v = s + (b - at) * v / 1e6, b, w
        return s + (beat - at) * v / 1e6
    return seconds

# ---- the sounds
class Instrument:
    def __init__(self, name):
        self.d = json.load(open(os.path.join(HERE, 'sounds.json')))['instruments'][name]
        self.x, _ = sf.read(os.path.join(HERE, self.d['file']), always_2d=True)
        if self.x.shape[1] == 1: self.x = np.repeat(self.x, 2, 1) * .7071
    def play(self, out, start, end, pitch):
        z = next(z for z in self.d['zones'] if z['keys'][0] <= pitch <= z['keys'][1]) if self.d['zones'][0]['keys'][0] <= pitch <= self.d['zones'][-1]['keys'][1] else min(self.d['zones'], key=lambda z: abs(z['root'] - pitch))
        x = self.x[z['offset']:z['offset'] + z['length']]
        a, held = int(start * SR), max(1, int((end - start) * SR))
        n = min(held + int(z['release'] * SR), len(out) - a)
        if n <= 0: return
        pos = np.arange(n) * 2 ** ((pitch - z['root'] + z['cents'] / 100) / 12) * z['rate'] / SR
        lo, hi = z['loop']
        pos = np.where(pos < hi, pos, lo + (pos - lo) % (hi - lo))
        i = pos.astype(int); f = (pos - i)[:, None]
        after = np.where(i + 1 >= hi, np.where(pos < hi - 1, i + 1, lo), i + 1)
        y = x[i] * (1 - f) + x[after] * f
        t = np.arange(n) / SR
        db = 100 * np.maximum(0, t - z['hold']) / z['decay'] if z['decay'] else np.zeros(n)
        db = db + 100 * np.maximum(0, t - held / SR) / z['release']
        out[a:a + n] += y * (10 ** (-db / 20) * np.minimum(1, np.arange(n) / 88))[:, None]
def filtered(x, response, tail=0):
    """x through a frequency response, with a transform length that is quick to compute"""
    m = -(-(len(x) + tail) // 32768) * 32768
    return np.fft.irfft(np.fft.rfft(x, m, axis=0) * response(m), m, axis=0)[:len(x)]
def lowpass(x, cut):
    return filtered(x, lambda m: 1 / np.sqrt(1 + (np.fft.rfftfreq(m, 1 / SR) / cut) ** 4)[:, None])
def room(x, seconds=.9, level=.10):
    """a short room: decaying noise from a fixed seed, mixed in at a tenth of the dry level"""
    n = int(seconds * SR); h = np.random.default_rng(1).standard_normal((n, 2)) * 10 ** (-3 * np.arange(n) / n)[:, None]
    h[:int(.012 * SR)] = 0; h /= np.sqrt((h ** 2).sum(0))
    return x + level * lowpass(filtered(x, lambda m: np.fft.rfft(h, m, axis=0), n), 5000)

# ---- loudness, ITU-R BS.1770-4
def lufs(x):
    def biquad(w, kind, f0, q, gain=0):
        k, g = np.tan(np.pi * f0 / SR), 10 ** (gain / 20); a0 = 1 + k / q + k * k
        if kind == 'shelf': h = g ** .4996667741545416; b = [(g + h * k / q + k * k) / a0, 2 * (k * k - g) / a0, (g - h * k / q + k * k) / a0]
        else: b = [1, -2, 1]
        return (b[0] + b[1] * w + b[2] * w ** 2) / (1 + 2 * (k * k - 1) / a0 * w + (1 - k / q + k * k) / a0 * w ** 2)
    def k_weighting(m):
        w = np.exp(-2j * np.pi * np.arange(m // 2 + 1) / m)
        return (biquad(w, 'shelf', 1681.974450955533, .7071752369554196, 3.999843853973347) * biquad(w, 'high', 38.13547087602444, .5003270373238773))[:, None]
    y = filtered(x, k_weighting)
    e = np.concatenate([[0], np.cumsum((y ** 2).sum(1))]); n, hop = int(.4 * SR), int(.1 * SR)
    p = np.array([(e[i + n] - e[i]) / n for i in range(0, max(1, len(x) - n), hop)]); L = lambda v: -.691 + 10 * np.log10(v + 1e-12)
    p = p[L(p) > -70]
    if not len(p): return -70.0
    return float(L(p[L(p) > L(p.mean()) - 10].mean()))

def main(argv=None):
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('midi'); A.add_argument('out'); A.add_argument('--chords'); A.add_argument('--bar1', type=float, default=0)
    a = A.parse_args(argv)
    notes, tempo, given = read(a.midi); at = clock(tempo)
    chords, beats = backing(a.chords) if a.chords else ([], 0)
    first = min([notes[0][0]] + ([a.bar1] if chords else []))
    last = max([e for _, e, _ in notes] + [a.bar1 + beats])
    zero = max(0, at(first) - .1); N = int((at(last) - zero + TAIL) * SR); s = lambda b: at(b) - zero
    lead, back = np.zeros((N, 2)), np.zeros((N, 2))
    flute = Instrument('flute')
    for b, e, p in notes: flute.play(lead, s(b), s(e), p)
    mix = lead = room(lowpass(lead, flute.d['zones'][0]['lowpass']))
    if chords:
        piano, bass = Instrument('electric-piano'), Instrument('bass'); low = np.zeros((N, 2))
        for b, d, root, voices in chords:
            b += a.bar1; bass.play(low, s(b), s(b + d), root)
            for p in voices: piano.play(back, s(b), s(b + d), p)
        back = room(back, level=.06); back = back + low * 10 ** ((lufs(back) - 3 - lufs(low)) / 20)
        mix = lead * 10 ** ((lufs(back) + MARGIN - lufs(lead)) / 20) + back
    mix = mix * 10 ** ((TARGET - lufs(mix)) / 20) * np.minimum(1, np.arange(N, 0, -1) / (.3 * SR))[:, None]
    peak = np.abs(mix).max()
    if peak > .89: mix *= .89 / peak
    ext = os.path.splitext(a.out)[1].lower()
    if ext == '.mp3': sf.write(a.out, mix, SR, format='MP3', bitrate_mode='CONSTANT', compression_level=.4)
    else: sf.write(a.out, mix, SR)
    bpm = ', '.join(f'{60e6 / v:.2f}'.rstrip('0').rstrip('.') for _, v in tempo)
    print(f'{os.path.abspath(a.out)}: {N / SR:.1f} seconds, {len(notes)} notes, {bpm} BPM' + ('' if given else ' (the file names no tempo, so the MIDI default is used)') + (f', {len(chords)} chords under it' if chords else ', melody alone'))
    print(f'To attach it, end your reply with this line by itself:\nMEDIA:{os.path.abspath(a.out)}')
if __name__ == '__main__': main()
