"""Build two seamless chicken loops from ONE real CC0 recording (BigSoundBank #0978 "Hens Lays", Joseph Sardin).
No synthesis: every sound is a slice of the recording, only pitch-shifted (resampled), trimmed, faded and mixed.
v1 = original melody played with real clucks (+ cluck bass / kick / hats), v2 = natural-sounding cluck loop.
Usage: python -I make_chicken_songs.py <hens_lays.wav> <out_dir>
"""
import sys, os, wave, random
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
SR = 44100
w = wave.open(SRC)
src_sr = w.getframerate()
raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
a = np.interp(np.arange(0, len(raw), src_sr / SR), np.arange(len(raw)), raw)  # -> 44.1 kHz
# gentle high-pass (remove rumble / handling noise) in FFT domain
F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR)
F *= np.clip((f - 120) / 80, 0, 1); a = np.fft.irfft(F, len(a))


def seg(t0, t1, pre=0.012, post=0.03):
    s = a[int((t0 - pre) * SR):int((t1 + post) * SR)].copy()
    n = len(s); fi = int(0.004 * SR); fo = int(0.025 * SR)
    s[:fi] *= np.linspace(0, 1, fi); s[-fo:] *= np.linspace(1, 0, fo)
    return s / (np.abs(s).max() + 1e-9) * 0.7  # level-match every slice


def shift(x, st):  # pitch shift by resampling (duration changes like a sampler)
    r = 2 ** (st / 12.0)
    return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)


def fit(x, dur):  # trim to a note length with a short fade
    n = int(dur * SR)
    if len(x) > n:
        x = x[:n].copy(); fo = min(len(x), int(0.02 * SR)); x[-fo:] *= np.linspace(1, 0, fo)
    return x


# clear slices picked from the segmentation of the recording
BUKS = [seg(*t) for t in [(2.88, 3.05), (3.15, 3.32), (4.20, 4.38), (4.43, 4.64), (4.68, 4.83), (15.80, 15.94),
                          (16.79, 16.94), (17.87, 17.98), (18.10, 18.23), (18.32, 18.47), (17.09, 17.22)]]
GAWKS = [seg(19.11, 19.58, post=0.06), seg(13.36, 13.96, post=0.06), seg(9.96, 10.54, post=0.06)]
LOWS = [seg(18.54, 18.65), seg(21.34, 21.43)]
BUK = BUKS[8]  # the cleanest single "buk" = melody voice (treated as note C)


def place(buf, x, t, g):
    s = int(t * SR) % len(buf)
    for i in range(0, len(x)):  # wrap tails around -> seamless loop
        pass
    end = s + len(x)
    if end <= len(buf):
        buf[s:end] += x * g
    else:
        k = len(buf) - s
        buf[s:] += x[:k] * g; buf[:end - len(buf)] += x[k:] * g


def master(buf, name):
    buf = buf / (np.abs(buf).max() + 1e-9) * 0.89
    rms = np.sqrt((buf ** 2).mean())
    pcm = (np.clip(buf, -1, 1) * 32767).astype('<i2')
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes(pcm.tobytes())
    print('%s: %.2fs rms %.1f dBFS' % (name, len(buf) / SR, 20 * np.log10(rms)))
    return buf


# ---------------- v1: original "Chicken Polka" melody, 132 BPM, 8 bars, all voices = real clucks ----------------
BPM = 132.0; E = 60.0 / BPM / 2  # eighth note
BAR = 8 * E
buf = np.zeros(int(8 * BAR * SR))
R = None
# melody in eighths (semitones from the buk's own pitch); None = rest, 'G' = real "ba-GAWK!"
mel = [
    [0, 0, 4, 4, 7, 7, 4, R], [5, 5, 4, 4, 2, 2, 0, R],
    [0, 2, 4, 7, 9, 7, 4, 2], [4, R, 2, R, 0, R, 'G', R],
    [7, 7, 9, 9, 7, 7, 4, R], [5, 5, 4, 4, 2, R, 4, R],
    [0, 2, 4, 2, 0, 2, 4, 7], [12, R, 7, R, 0, R, 'G', R],
]
chords = [0, 5, 0, 7, 0, 5, 7, 0]  # C F C G | C F G C (bass roots)
for b, bar in enumerate(mel):
    for i, n in enumerate(bar):
        t = b * BAR + i * E
        if n is None:
            continue
        if n == 'G':
            place(buf, GAWKS[(b // 4) % len(GAWKS)], t, 0.85)
        else:
            nb = BUKS[(b * 8 + i) % 5 + 6] if i % 2 else BUK  # alternate takes so it sounds alive
            place(buf, fit(shift(nb, n), E * 0.95), t, 1.0)
    root = chords[b] - 12 if chords[b] <= 5 else chords[b] - 24
    for beat in (0, 4):  # "oom" on 1 and 3: low buk
        place(buf, fit(shift(BUKS[1], root), E * 1.8), b * BAR + beat * E, 0.55)
    for beat in (2, 6):  # "pah" on 2 and 4: buk chord-ish fifth
        place(buf, fit(shift(BUKS[3], chords[b] + 7 - 12), E * 0.9), b * BAR + beat * E, 0.32)
    for beat in range(8):  # kick = real low cluck pitched down; hats = tiny high buk
        if beat in (0, 4):
            place(buf, fit(shift(LOWS[0], -7), 0.12), b * BAR + beat * E, 0.6)
        place(buf, fit(shift(BUKS[2], 12), 0.045), b * BAR + beat * E + E * 0.5, 0.12)
# start the loop one eighth late: the game uses the first 0.19 s as the short one-shot "buk", so begin on a
# clean melody note (no bass/kick). The loop is circular, so it stays seamless.
buf = np.roll(buf, -int(round(E * SR)))
master(buf, 'chicken_song_v1')

# ---------------- v2: natural real-cluck loop (egg-song phrasing), ~16 s ----------------
random.seed(978)
L = 16.0
buf = np.zeros(int(L * SR))
t = 0.0
while t < L - 0.3:
    for _ in range(random.randint(4, 8)):  # a run of buk-buk-buk ...
        x = shift(random.choice(BUKS), random.uniform(-0.6, 0.6))
        place(buf, x, t, random.uniform(0.75, 1.0))
        t += random.uniform(0.21, 0.30)
    t += 0.04
    place(buf, shift(random.choice(GAWKS), random.uniform(-0.4, 0.4)), t, 1.0)  # ... ba-GAWK!
    t += random.uniform(0.75, 0.95)
master(buf, 'chicken_song_v2')
