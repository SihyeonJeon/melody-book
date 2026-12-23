import mido
# (start beat, length beats, MIDI pitch); file bar 1 begins at beat 5 (offset 4)
notes = [
    # line 1: bar 1 beat 1.5 to bar 2 beat 2
    (4.5,.5,67),(5.0,1,70),(6.0,.5,74),(6.5,.5,72),(8.0,.5,74),(8.5,.5,72),(9.0,1,69),
    # line 2: bar 3 beat 1.5 to beat 4, recalls bar 1's places and pitches
    (12.5,.5,67),(13.0,1,70),(14.0,.5,74),(14.5,1,72),(15.5,.5,69),
    # line 3: bar 5 opens at the section high point
    (20.0,1,77),
    # line 4: bar 5 beat 2.5 to bar 6 beat 2
    (21.5,.5,74),(22.0,.5,72),(23.0,.5,70),(24.0,.5,74),(24.5,.5,72),(25.0,1,69),
    # line 5: bar 7; bar 8 deliberately open
    (28.5,.5,74),(29.0,1,70),(30.0,.5,72),(31.5,.5,69),
]
bpm = 101
f = mido.MidiFile(ticks_per_beat=480); t = mido.MidiTrack(); f.tracks.append(t)
t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
now = 0
for tick, kind, pitch in sorted(e for s, l, p in notes for e in ((round(s * 480), 'note_on', p), (round((s + l) * 480), 'note_off', p))):
    t.append(mido.Message(kind, note=pitch, velocity=90 if kind == 'note_on' else 0, time=tick - now)); now = tick
f.save('melody.mid')
