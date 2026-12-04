# -*- coding: utf-8 -*-
"""Makes every sound of Notebook Library from scratch, using only the Python standard library.

Because the sounds are computed here, they belong to you: no other program's
sounds are used. Run it again to rebuild them:

    python tools/make_sounds.py

Design rules (for people who listen with a screen reader all day):
  * Short. Browsing sounds are about 40 ms, the others at most 0.5 s.
  * Soft. The loudest file peaks at about -14 dBFS; the browsing sounds at -24 dBFS.
    Nothing starts or ends with a click (every sound has a fade in and fade out).
  * Pure, warm tones (sine waves with a gentle bell-like decay) in a mid-low range,
    so they do not fight with the screen reader's speech.
  * Each event has its own SHAPE, so it can be told apart without thinking:
      rising  = something was made, opened or found
      falling = something was removed or not found
      one soft tick = you moved onto an item
      two equal ticks = you reached a boundary / wrapped around
  * Mono, 16 bit, 44100 Hz.
"""
import math
import os
import struct
import wave

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "notebooklibrary", "resources", "sounds")

# Note frequencies (Hz), a pentatonic set: any two together sound pleasant.
C4, D4, E4, G4, A4 = 261.63, 293.66, 329.63, 392.00, 440.00
C5, D5, E5, G5, A5, C6 = 523.25, 587.33, 659.25, 783.99, 880.00, 1046.50
G3, A3 = 196.00, 220.00


def tone(freq, dur, peak, attack=0.006, decay=None, harmonics=((1, 1.0), (2, 0.18), (3, 0.05)), glide=None):
    """One soft bell-like note. `glide` = (start_freq, end_freq) bends the pitch."""
    n = int(RATE * dur)
    out = []
    decay = decay if decay is not None else dur / 4.0
    phase = [0.0] * len(harmonics)
    for i in range(n):
        t = i / RATE
        f = freq
        if glide:
            f = glide[0] + (glide[1] - glide[0]) * (i / max(1, n - 1))
        env = min(1.0, t / attack) * math.exp(-t / decay)
        # smooth fade out over the last 12 ms so the end never clicks
        tail = dur - t
        if tail < 0.012:
            env *= max(0.0, tail / 0.012)
        s = 0.0
        for k, (mult, amp) in enumerate(harmonics):
            phase[k] += 2 * math.pi * f * mult / RATE
            s += amp * math.sin(phase[k])
        out.append(s * env * peak)
    return out


def silence(dur):
    return [0.0] * int(RATE * dur)


def mix(*parts):
    """Lay the given (offset_seconds, samples) parts on top of each other."""
    length = max(int(RATE * off) + len(smp) for off, smp in parts)
    buf = [0.0] * length
    for off, smp in parts:
        start = int(RATE * off)
        for i, v in enumerate(smp):
            buf[start + i] += v
    return buf


def seq(*notes):
    """Notes one after another: (freq, dur, peak[, extra kwargs])."""
    parts = []
    t = 0.0
    for note in notes:
        freq, dur, peak = note[:3]
        kw = note[3] if len(note) > 3 else {}
        parts.append((t, tone(freq, dur, peak, **kw)))
        t += dur * 0.62          # notes overlap a little so they ring into each other
    return mix(*parts)


def to_db(x):
    return 10 ** (x / 20.0)


def write(name, samples, peak_db):
    top = max(abs(v) for v in samples) or 1.0
    gain = to_db(peak_db) / top
    data = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, v * gain)) * 32767)) for v in samples)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)
    print("%-16s %5.0f ms  peak %4.0f dBFS" % (name, 1000 * len(samples) / RATE, peak_db))


def build():
    # Browsing: one very short, soft tick. Notes are higher, notebooks lower and a little longer.
    write("browse_note", tone(A4, 0.045, 1.0, attack=0.004, decay=0.012, harmonics=((1, 1.0), (2, 0.1))), -26)
    write("browse_notebook", tone(E4 / 1.0, 0.070, 1.0, attack=0.005, decay=0.020,
                                  harmonics=((1, 1.0), (2, 0.25), (3, 0.06))), -24)

    # Opening a note: a gentle upward breath, like a page being lifted.
    write("open_note", tone(0, 0.26, 1.0, attack=0.05, decay=0.12, harmonics=((1, 1.0), (2, 0.12)),
                            glide=(G4, D5)), -20)

    # Save: two very soft ticks going up (a small 'done'). Much quieter than before.
    write("save", seq((G4, 0.10, 1.0, dict(decay=0.03)), (C5, 0.16, 0.9, dict(decay=0.05))), -26)
    # Auto-save happens by itself, so it is almost a whisper: a single soft low tick.
    write("autosave", tone(G4, 0.07, 1.0, attack=0.005, decay=0.02, harmonics=((1, 1.0),)), -34)

    # Created: three rising notes, the friendliest sound in the set.
    write("create", seq((C5, 0.16, 0.9, dict(decay=0.05)), (E5, 0.16, 0.9, dict(decay=0.05)),
                        (G5, 0.30, 1.0, dict(decay=0.10))), -20)

    # Deleted: two falling low notes (gentle, not alarming).
    write("delete", seq((G4, 0.14, 1.0, dict(decay=0.05)), (D4, 0.26, 0.9, dict(decay=0.09))), -22)

    # Search found: two bright quick notes going up (a 'ding-ding').
    write("search_found", seq((E5, 0.09, 0.9, dict(decay=0.03)), (A5, 0.20, 1.0, dict(decay=0.07))), -22)
    # Search found nothing: one low soft note sliding down.
    write("search_none", tone(0, 0.30, 1.0, attack=0.02, decay=0.14, harmonics=((1, 1.0), (2, 0.1)),
                              glide=(A3, G3)), -23)

    # Wrapped around, or reached the first/last item: two equal quick ticks.
    t1 = tone(D5, 0.045, 1.0, attack=0.004, decay=0.014, harmonics=((1, 1.0),))
    write("wrap", mix((0.0, t1), (0.085, t1)), -26)

    # Bookmark set or removed: a short rounded 'pop' with a soft overtone.
    write("bookmark", seq((C5, 0.07, 1.0, dict(decay=0.02)), (G5, 0.15, 0.7, dict(decay=0.05))), -25)

    # A large note has finished loading: a calm three-note arrival, slower than 'create'.
    write("loaded", seq((G4, 0.12, 0.8, dict(decay=0.05)), (D5, 0.12, 0.9, dict(decay=0.05)),
                        (G5, 0.34, 1.0, dict(decay=0.12))), -22)

    # Error: two low notes with a small gap. Clear, but not a harsh buzzer.
    low = tone(A3, 0.11, 1.0, attack=0.008, decay=0.05, harmonics=((1, 1.0), (2, 0.3), (3, 0.1)))
    write("error", mix((0.0, low), (0.15, low)), -20)


if __name__ == "__main__":
    build()
