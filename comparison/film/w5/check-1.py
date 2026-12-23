import mido
# (start beat from file start, duration in beats, MIDI note); bar 1 starts at beat 4
# F major: Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C
notes = [
    # line 1: bars 1-2
    (4, 0.75, 67), (5, 0.75, 74), (6, 0.75, 70), (7, 0.75, 77), (8, 1.0, 74),
    # line 2: bars 3-4 — rhythm echoes line 1
    (12, 0.75, 69), (13, 0.75, 72), (14, 0.75, 76), (15, 0.75, 77), (16, 1.0, 76),
    # line 3: bar 5
    (20, 0.75, 67), (21, 0.75, 74), (22, 1.0, 77),
    # line 4: bar 6
    (24, 0.75, 67), (25, 0.75, 74), (26, 1.0, 76),
    # line 5: bars 7-8
    (28, 0.75, 70), (29, 0.75, 74), (30, 0.75, 69), (31, 0.75, 72), (32, 1.0, 74),
]
bpm = 101
f = mido.MidiFile(ticks_per_beat=480); t = mido.MidiTrack(); f.tracks.append(t)
t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
now = 0
for tick, kind, pitch in sorted(e for s, l, p in notes for e in ((round(s * 480), 'note_on', p), (round((s + l) * 480), 'note_off', p))):
    t.append(mido.Message(kind, note=pitch, velocity=90 if kind == 'note_on' else 0, time=tick - now)); now = tick
f.save('melody.mid')
