#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["mido==1.3.3"]
# ///
"""Makes the test file of the refusal near the end of the video: a melody that is the song behind a layout, on purpose. It needs the songs (`songs.py get`); this repository holds none.

  uv run --no-project --script comparison/film/make_copy.py pop909-n216 F 101 /tmp/copy-test/copy.mid

It writes the 8-bar section behind the layout in the key and tempo given: the same places, the same scale steps, one free bar before bar 1. It prints the number of notes and nothing about them."""
import os, statistics, sys
sys.dont_write_bytecode = True; SKILL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/skills/melody-book'; sys.path[:0] = [SKILL, SKILL + '/book']
import book, mido, songs

def make(plan, key, tempo, out):
    M = songs.measured(songs.load(songs.FOLDER)); s, x = dict(zip(songs.ids(M), M))[plan][:2]; home = lambda k: k[0] if k[1] == 'maj' else (k[0] + 3) % 12
    shift = (home(book.key(key)) - home(x.key)) % 12; n = [(t, p + shift) for t, p, _ in x.n if -4 <= t < 32]; up = round((70 - statistics.median(p for _, p in n)) / 12) * 12; ev = []
    for (t, p), (after, _) in zip(n, n[1:] + [(n[-1][0] + 1, 0)]): a = round((t + 4) * 480); ev += [(a, 1, p + up), (a + max(60, round(min(1.0, after - t) * 480) - 10), 0, p + up)]
    m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(tempo), time=0)); now = 0
    for at, on, p in sorted(ev): tr.append(mido.Message('note_on' if on else 'note_off', note=p, velocity=80 if on else 0, time=at - now)); now = at
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); m.save(out); return len(n)

if __name__ == '__main__':
    if len(sys.argv) != 5: sys.exit(__doc__)
    plan, key, tempo, out = sys.argv[1:]; print(make(plan, key, int(tempo), out), 'notes written to', out)
