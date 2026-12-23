import mido
# (start, length, MIDI note); bar 1 starts at beat 5 (file beat 4)
notes = [
    # bars 1–2, Gm
    (4,1,74),(5,1,70),(6,1,69),(7,1,67),(8.5,.5,67),(9.25,.5,69),(10,1,74),
    # bars 3–4, Am
    (12,1,74),(13,1,72),(14,1,69),(15,1,67),(16.5,.5,72),(17.25,.5,69),(18,1,64),
    # bars 5–6, Gm
    (20,1,74),(21,1,70),(22,1,69),(23,1,67),(24.5,.5,70),(25.25,.5,74),(26,1,67),
    # bars 7–8, Bb–Am / Gm–C
    (28,1,74),(29,1,72),(30,1,70),(31,1,69),(32.5,.5,67),(33.25,.5,69),(34,2,67),
]
bpm = 101
f = mido.MidiFile(ticks_per_beat=480); t = mido.MidiTrack(); f.tracks.append(t)
t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
now = 0
for tick, kind, pitch in sorted(e for s, l, p in notes for e in ((round(s * 480), 'note_on', p), (round((s + l) * 480), 'note_off', p))):
    t.append(mido.Message(kind, note=pitch, velocity=90 if kind == 'note_on' else 0, time=tick - now)); now = tick
f.save('melody.mid')
