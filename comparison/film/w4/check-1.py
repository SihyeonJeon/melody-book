import mido
# (start beat from file beginning, duration beats, MIDI pitch); section bar 1 begins at beat 5.
notes = [
    # Line 1 — Gm, Gm (starts bar 1 beat 1.5; ends bar 2 beat 1)
    (4.5,.5,62),(5,.5,67),(5.5,.5,70),(6,.5,69),(6.5,1,67),(8,.5,70),
    # Line 2 — Am, Am (starts bar 3 beat 1.5; ends bar 4 beat 1)
    (12.5,.5,64),(13,.5,69),(13.5,.5,72),(14,.5,69),(14.5,1,67),(16,.5,69),
    # Line 3 — Gm, Gm (peak at bar 5 beat 3.5, reached by leap)
    (20.5,.5,67),(21,.5,70),(21.5,.5,69),(22,.5,62),(22.5,.75,69),(23.25,.75,67),(24,.5,62),
    # Line 4 — Gm, Bb/Am, Gm/C (starts bar 6 beat 3; one final-bar note)
    (26,.5,62),(26.5,.5,70),(27,.5,67),(28.5,.5,62),(29,.5,65),(29.5,.5,62),(30,1.5,60),(32,.5,69),(33,1,67),
]
bpm = 101
f = mido.MidiFile(ticks_per_beat=480); t = mido.MidiTrack(); f.tracks.append(t)
t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
now = 0
for tick, kind, pitch in sorted(e for s, l, p in notes for e in ((round(s * 480), 'note_on', p), (round((s + l) * 480), 'note_off', p))):
    t.append(mido.Message(kind, note=pitch, velocity=90 if kind == 'note_on' else 0, time=tick - now)); now = tick
f.save('melody.mid')
