import mido
# (start beat, duration beats, MIDI pitch); bar 1 begins at beat 4.
notes = [
    # Line 1 — Gm | Gm
    (4, 1, 74), (5, 1, 70), (6, 1, 69), (7, 1, 67), (8, 1, 69),
    # Line 2 — Am | Am; peak first at bar 3 beat 3
    (12, 1, 69), (13, 1, 72), (14, 1, 86), (15, 1, 72), (16, 1, 72),
    # Line 3 — Gm | Gm
    (20, 1, 74), (21, 1, 70), (22, 1, 69), (23, 1, 67),
    (24, 1, 67), (25, 1, 72), (26, 1, 74),
    # Line 4 — Bb Am | Gm C; open final bar
    (28, 1, 74), (29, 1, 77), (30, 1, 76), (31, 1, 72), (32, 2, 72),
]
bpm = 101
f = mido.MidiFile(ticks_per_beat=480)
t = mido.MidiTrack(); f.tracks.append(t)
t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
now = 0
for tick, kind, pitch in sorted(e for s, l, p in notes for e in ((round(s * 480), 'note_on', p), (round((s + l) * 480), 'note_off', p))):
    t.append(mido.Message(kind, note=pitch, velocity=90 if kind == 'note_on' else 0, time=tick - now)); now = tick
f.save('melody.mid')
