"""A MIDI file from a list of notes (start beat, length in beats, MIDI number), standard library only."""
def write(path, notes, bpm=100, tpb=480):
    v = lambda n: bytes([*(0x80 | (n >> s) & 127 for s in (21, 14, 7) if n >> s), n & 127])
    e = sorted([(round(s * tpb), 1, p) for s, l, p in notes] + [(round((s + l) * tpb), 0, p) for s, l, p in notes]); b = b'\0\xff\x51\x03' + round(6e7 / bpm).to_bytes(3, 'big'); at = 0
    for t, on, p in e: b += v(t - at) + bytes([0x90 if on else 0x80, p, 90 if on else 0]); at = t
    b += b'\0\xff\x2f\0'
    open(path, 'wb').write(b'MThd' + (6).to_bytes(4, 'big') + bytes([0, 0, 0, 1]) + tpb.to_bytes(2, 'big') + b'MTrk' + len(b).to_bytes(4, 'big') + b)
