import mido
# (start beat from file beginning, duration beats, MIDI pitch); section bar 1 begins at beat 5.
notes = [
    # Line 1 — Gm, Gm
    (4.5,.5,62),(5,.5,64),(5.5,.5,65),(6,.5,67),(6.5,.75,65),(7.25,.5,67),(8,.5,70),
    # Line 2 — Am, Am
    (12.5,.5,60),(13,.5,62),(13.5,.5,64),(14,.5,67),(14.5,.75,65),(15.25,.5,64),(16,.5,62),
    # Line 3 — Gm, Gm; A5 is the section peak at bar 5 beat 3.5
    (20.5,.5,62),(21,.5,64),(21.5,.5,65),(22,.5,62),(22.5,.75,69),(23.25,.75,67),(24,.5,62),
    # Line 4 — Gm, Bb/Am, Gm/C
    (26,.5,62),(26.5,.5,65),(27,.5,67),(27.75,.5,65),(28.5,.5,62),(29,.5,65),(29.5,.5,62),(30,.5,60),(30.5,.5,57),(31,.5,60),(31.5,.5,62),(32,.5,65),(33,1,67),
]
bpm = 101
f = mido.MidiFile(ticks_per_beat=480); t = mido.MidiTrack(); f.tracks.append(t)
t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
now = 0
for tick, kind, pitch in sorted(e for s, l, p in notes for e in ((round(s * 480), 'note_on', p), (round((s + l) * 480), 'note_off', p))):
    t.append(mido.Message(kind, note=pitch, velocity=90 if kind == 'note_on' else 0, time=tick - now)); now = tick
f.save('melody.mid')
