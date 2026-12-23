import mido
notes = [
(4.5,.5,67),(5,1,70),(6,.5,74),(6.5,.5,72),(8,.5,74),(8.5,.5,72),(9,1,69),
(12.5,.5,67),(13,1,70),(14,.5,74),(14.5,1,72),(15.5,.5,69),
(20,1,77),
(21.5,.5,74),(22,.5,72),(23,.5,70),(24,.5,74),(24.5,.5,72),(25,1,69),
(28.0,.25,74),(28.5,.5,70),(29.5,.5,72),(31,.5,69),
]
bpm=101
f=mido.MidiFile(ticks_per_beat=480);t=mido.MidiTrack();f.tracks.append(t);t.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(bpm)));now=0
for tick,kind,pitch in sorted(e for s,l,p in notes for e in ((round(s*480),'note_on',p),(round((s+l)*480),'note_off',p))):
 t.append(mido.Message(kind,note=pitch,velocity=90 if kind=='note_on' else 0,time=tick-now));now=tick
f.save('melody.mid')
