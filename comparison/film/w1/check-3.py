import mido
# (start, duration, MIDI pitch); beat 5 is bar 1
notes = [
    # pickup through bar 2: Gm | Gm
    (3, .5, 62), (3.5, .5, 65), (4, .5, 62), (4.5, .5, 70), (5, .5, 67), (5.5, .5, 70),
    (6, .5, 65), (6.5, .5, 70), (7, .5, 67), (7.5, .5, 72), (8, .5, 70), (8.5, .5, 67),
    (9, .5, 76), (9.5, .5, 77), (10, .5, 77),
    # bar 3 to bar 4 beat 1: Am | Am
    (12, .5, 69), (12.5, .5, 72), (13, .5, 77), (13.5, .5, 72), (14, .5, 69), (14.5, .5, 72), (15, .5, 67), (15.5, .5, 72), (16, .5, 76),
    # bar 4 beat 4 through bar 6 beat 3: Am | Gm | Gm
    (19, .5, 72), (19.5, .5, 69), (20, .5, 72), (20.5, .5, 67), (21, .5, 77), (21.5, .5, 69),
    (22, .5, 67), (22.5, .5, 70), (23, .5, 65), (23.5, .5, 70), (24, .5, 69), (24.5, .5, 72),
    (25, .5, 67), (25.5, .5, 70), (26, .5, 74),
    # bar 7 to bar 8 beat 1: Bb Am | Gm C
    (28, .5, 70), (28.5, .5, 74), (29, .5, 77), (29.5, .5, 74), (30, .5, 72), (30.5, .5, 69),
    (31, .5, 70), (31.5, .5, 72), (32, 1, 74),
]
bpm = 101
f = mido.MidiFile(ticks_per_beat=480); t = mido.MidiTrack(); f.tracks.append(t)
t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
now = 0
for tick, kind, pitch in sorted(e for s, l, p in notes for e in ((round(s * 480), 'note_on', p), (round((s + l) * 480), 'note_off', p))):
    t.append(mido.Message(kind, note=pitch, velocity=90 if kind == 'note_on' else 0, time=tick - now)); now = tick
f.save('melody.mid')
