import mido
# (start beat from file beginning, duration, MIDI pitch); bar 1 starts at beat 5.
# F major; one unaccompanied melodic line over: Gm | Gm | Am | Am | Gm | Gm | Bb Am | Gm C
notes = [
    # line 1: bar 1 beat 2 through bar 2 beat 3
    (5, .5, 74), (5.5, .5, 77), (6, .5, 79), (6.5, .5, 77), (7, 1, 74),
    (8, .5, 72), (8.5, .5, 74), (9, .5, 77), (9.5, .5, 74), (10, 1, 70),
    # line 2: bar 3 beat 2 through bar 4 beat 2
    (13, .5, 69), (13.5, .5, 72), (14, .5, 76), (14.5, .5, 72), (15, 1, 69),
    (16, .5, 72), (16.5, .5, 76), (17, 1, 81),
    # line 3: bar 4 beat 4.5 through bar 5 beat 3; leap into first high D
    (19.5, .5, 76), (20, .5, 81), (20.5, .5, 79), (21, .5, 81), (21.5, .5, 86),
    (22, .5, 81), (22.5, .5, 86), (23, 1, 82),
    # line 4: bar 5 beat 4.5 through bar 6 beat 3
    (23.5, .5, 79), (24, .5, 77), (24.5, .5, 74), (25, .5, 77), (25.5, 1, 79),
    (26.5, .5, 74), (27, 1, 70),
    # line 5: bar 6 beat 4.5 through bar 8 beat 1, with an open final bar
    (27.5, .5, 74), (28, .5, 77), (28.5, .5, 79), (29, .5, 77), (29.5, 1, 74),
    (30.5, .5, 72), (31, .5, 70), (31.5, .5, 69), (32, .5, 70), (32.5, 1, 74),
    (33, 2, 67),
]
bpm = 101
f = mido.MidiFile(ticks_per_beat=480); t = mido.MidiTrack(); f.tracks.append(t)
t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
now = 0
for tick, kind, pitch in sorted(e for s, l, p in notes for e in ((round(s * 480), 'note_on', p), (round((s + l) * 480), 'note_off', p))):
    t.append(mido.Message(kind, note=pitch, velocity=90 if kind == 'note_on' else 0, time=tick - now)); now = tick
f.save('melody.mid')
