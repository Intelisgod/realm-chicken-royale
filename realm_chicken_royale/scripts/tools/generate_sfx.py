import math
import os
import random
import struct
import wave
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "audio")
os.makedirs(OUT_DIR, exist_ok=True)

SR = 44100
BGM_SR = 44100

# Exact looping stream stems matching AudioManager.LOOP_STREAMS (never apply edge fades!)
LOOP_STEMS = {
    "ambient_meadow_wind", "ambient_forge_fire", "ambient_arcane_hum", "final_circle_tension",
    "ambient_twilight_night", "storm_wind_howl", "ambient_ocean_waves",
    "alpine_wind_gust", "desert_wind_whisper", "volcanic_rumble_ambience", "tavern_hearth_ambience",
    "campfire_stew_simmer", "ambient_spirit_forest",
    "ambient_autumn_rustle", "glider_wind_loop", "zipline_pulley_loop",
    "wind_chime_pavilion", "river_cascade_stereo", "mill_wheel_oak_creak",
    "alpine_pine_breeze", "desert_oasis_harp", "cozy_meadow_birds",
    "bgm_ghibli_menu", "bgm_ghibli_meadow", "bgm_ghibli_battle", "bgm_ghibli_victory", "bgm_ghibli_boss",
    "bgm_ghibli_twilight_forest", "bgm_ghibli_desert_autumn",
}

_HALL_IR_CACHE = {}


def _is_loop_file(name):
    stem = os.path.splitext(os.path.basename(name))[0]
    return (
        stem in LOOP_STEMS
        or stem.startswith("bgm_")
        or stem.startswith("ambient_")
        or stem.endswith("_loop")
        or stem.endswith("_ambience")
        or stem.endswith("_ambient")
    )


def _next_pow2(n):
    return 1 << (int(max(1, n)) - 1).bit_length()


def _fft_filter(arr, sr=44100, lp_hz=None, hp_hz=None, order=2, is_loop=False):
    """Smooth zero-phase Butterworth-magnitude filter via rfft/irfft (circular for loops, padded for one-shots)."""
    x = np.asarray(arr, dtype=np.float64)
    n = x.size
    if n < 16 or (lp_hz is None and hp_hz is None):
        return x.copy()
    if is_loop:
        n_fft = n
        X = np.fft.rfft(x, n=n_fft)
    else:
        pad = min(4096, max(256, n // 2))
        n_fft = _next_pow2(n + pad * 2)
        X = np.fft.rfft(x, n=n_fft)
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / float(sr))
    gain = np.ones_like(freqs)
    if lp_hz is not None and lp_hz > 1.0:
        ratio = freqs / float(lp_hz)
        gain /= np.sqrt(1.0 + ratio ** (2 * order))
    if hp_hz is not None and hp_hz > 0.1:
        gain[0] = 0.0
        nz = freqs > 0.0
        ratio = float(hp_hz) / freqs[nz]
        gain[nz] /= np.sqrt(1.0 + np.minimum(ratio, 1e4) ** (2 * order))
    y = np.fft.irfft(X * gain, n=n_fft)
    return y[:n]


def _dc_block(arr, sr=44100, fc=25.0, is_loop=False):
    """Remove DC offset and sub-25 Hz rumble without introducing loop-seam clicks."""
    x = np.asarray(arr, dtype=np.float64)
    if x.size == 0:
        return x.copy()
    x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
    x = x - float(np.mean(x))
    if x.size < 64:
        return x
    y = _fft_filter(x, sr=sr, hp_hz=fc, order=2, is_loop=is_loop)
    y -= float(np.mean(y))
    return y


def _fft_shelf_eq(arr, sr=44100, low_hz=120.0, low_db=0.0, high_hz=7200.0, high_db=0.0,
                  mid_hz=None, mid_db=0.0, mid_q=1.2, is_loop=True):
    """Smooth mastering shelf + optional bell EQ via rfft/irfft."""
    x = np.asarray(arr, dtype=np.float64)
    n = x.size
    if n < 32:
        return x.copy()
    n_fft = n if is_loop else _next_pow2(n + 2048)
    X = np.fft.rfft(x, n=n_fft)
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / float(sr))
    f_safe = np.maximum(freqs, 1e-3)
    db = np.zeros_like(freqs)
    if abs(low_db) > 1e-4:
        w = 1.0 / (1.0 + (f_safe / float(low_hz)) ** 2)
        db += low_db * w
    if abs(high_db) > 1e-4:
        w = 1.0 / (1.0 + (float(high_hz) / f_safe) ** 2)
        db += high_db * w
    if mid_hz is not None and abs(mid_db) > 1e-4:
        oct_dist = np.log2(f_safe / float(mid_hz))
        sigma = 0.5 / max(0.25, float(mid_q))
        db += mid_db * np.exp(-0.5 * (oct_dist / sigma) ** 2)
    gain = 10.0 ** (db / 20.0)
    y = np.fft.irfft(X * gain, n=n_fft)
    return y[:n]


def _soft_clip_ceiling(arr, ceiling=0.91, knee_ratio=0.72):
    """C1-continuous tanh soft-clipper: 100% transparent below knee, strict peak < ceiling."""
    x = np.asarray(arr, dtype=np.float64)
    knee = ceiling * knee_ratio
    span = max(1e-6, ceiling - knee)
    ax = np.abs(x)
    over = ax > knee
    if not np.any(over):
        return x
    y = x.copy()
    y[over] = np.sign(x[over]) * (knee + span * np.tanh((ax[over] - knee) / span))
    return y


def _master_audio(channels, name, sr=44100, target_rms_db=None, ceiling=0.91):
    """RMS-targeted mastering with 25 Hz DC block, soft-clip ceiling, and click-free fades on one-shots."""
    is_loop = _is_loop_file(name)
    is_bgm = os.path.basename(name).startswith("bgm_")
    sr_i = int(sr)
    cleaned = [_dc_block(ch, sr=sr_i, fc=25.0, is_loop=is_loop) for ch in channels]
    n = cleaned[0].size
    if n == 0:
        return [np.zeros(1, dtype=np.float64) for _ in channels]

    if target_rms_db is None:
        if is_bgm:
            target_rms_db = -15.0
        elif is_loop:
            target_rms_db = -15.5
        else:
            target_rms_db = -13.0

    stacked = np.concatenate(cleaned) if len(cleaned) > 1 else cleaned[0]
    peak = float(np.max(np.abs(stacked)))
    if peak < 1e-7:
        return [np.zeros(n, dtype=np.float64) for _ in channels]

    full_rms = float(np.sqrt(np.mean(stacked * stacked)))
    if is_loop:
        meas_rms = full_rms
        max_drive_peak = 1.48
    else:
        # Blend full RMS with gated active RMS so percussive tails stay punchy without over-squashing
        active = stacked[np.abs(stacked) > peak * 0.045]
        act_rms = float(np.sqrt(np.mean(active * active))) if active.size >= 16 else full_rms
        meas_rms = 0.55 * full_rms + 0.45 * act_rms
        max_drive_peak = 1.85

    meas_rms = max(meas_rms, 1e-7)
    target_rms = 10.0 ** (float(target_rms_db) / 20.0)
    gain = target_rms / meas_rms
    # Clamp gain to avoid extreme noise-floor boost or excessive transient squashing
    gain = min(gain, max_drive_peak / peak, 32.0)

    out = [_soft_clip_ceiling(ch * gain, ceiling=ceiling) for ch in cleaned]

    if not is_loop and n > 32:
        fi = min(max(8, int(round(0.002 * sr_i))), n // 8)
        fo = min(max(16, int(round(0.008 * sr_i))), n // 6)
        fade_in = 0.5 - 0.5 * np.cos(math.pi * np.arange(fi, dtype=np.float64) / float(fi))
        fade_out = 0.5 + 0.5 * np.cos(math.pi * np.arange(fo, dtype=np.float64) / float(fo))
        for ch in out:
            ch[:fi] *= fade_in
            ch[-fo:] *= fade_out
    return out


# Not generated here any more: chicken_cluck.wav is the chicken-form song loop built from a real CC0 recording by
# scripts/tools/make_chicken_songs.py (see assets/audio/chicken_cluck_SOURCE.txt). Never overwrite it.
PROTECTED_WAVS = {"chicken_cluck.wav"}


def save_wav(name, samples, sr=SR, target_rms_db=None):
    """Save a 16-bit PCM mono WAV with RMS-targeted soft-clipped mastering."""
    if name in PROTECTED_WAVS:
        return
    path = os.path.join(OUT_DIR, name)
    arr = np.asarray(samples, dtype=np.float64)
    if arr.size == 0:
        arr = np.zeros(1, dtype=np.float64)
    (mastered,) = _master_audio([arr], name, sr=sr, target_rms_db=target_rms_db, ceiling=0.91)
    pcm = np.clip(np.rint(mastered * 32767.0), -32767, 32767).astype("<i2")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sr))
        wf.writeframes(pcm.tobytes())


def save_wav_stereo(name, left, right, sr=BGM_SR, target_rms_db=None):
    """Save a True Stereo 2-Channel 16-bit PCM WAV with RMS-targeted soft-clipped mastering."""
    path = os.path.join(OUT_DIR, name)
    l_arr = np.asarray(left, dtype=np.float64)
    r_arr = np.asarray(right, dtype=np.float64)
    n = min(l_arr.size, r_arr.size)
    if n == 0:
        l_arr = np.zeros(1, dtype=np.float64)
        r_arr = np.zeros(1, dtype=np.float64)
        n = 1
    else:
        l_arr = l_arr[:n]
        r_arr = r_arr[:n]
    ml, mr = _master_audio([l_arr, r_arr], name, sr=sr, target_rms_db=target_rms_db, ceiling=0.91)
    stereo = np.empty(n * 2, dtype=np.float64)
    stereo[0::2] = ml
    stereo[1::2] = mr
    pcm = np.clip(np.rint(stereo * 32767.0), -32767, 32767).astype("<i2")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(int(sr))
        wf.writeframes(pcm.tobytes())


def _get_concert_hall_ir(sr=BGM_SR, rt60=2.0, seed=44100):
    """Generate (and cache) a warm, frequency-damped true-stereo Schroeder/diffuse concert-hall IR."""
    key = (int(sr), round(float(rt60), 2), int(seed))
    if key in _HALL_IR_CACHE:
        return _HALL_IR_CACHE[key]
    sr_i = int(sr)
    n_ir = int(round(rt60 * 1.12 * sr_i))
    t = np.arange(n_ir, dtype=np.float64) / float(sr_i)
    rng = np.random.default_rng(seed)

    # 3-band frequency-dependent decay (real wooden concert hall: warm lows, fast-damping airy highs)
    nl = rng.standard_normal(n_ir)
    nr = rng.standard_normal(n_ir)
    lo_l = _fft_filter(nl, sr_i, lp_hz=950.0, order=2, is_loop=True)
    lo_r = _fft_filter(nr, sr_i, lp_hz=950.0, order=2, is_loop=True)
    mid_l = _fft_filter(nl, sr_i, hp_hz=950.0, lp_hz=3800.0, order=2, is_loop=True)
    mid_r = _fft_filter(nr, sr_i, hp_hz=950.0, lp_hz=3800.0, order=2, is_loop=True)
    hi_l = _fft_filter(nl, sr_i, hp_hz=3800.0, lp_hz=11000.0, order=2, is_loop=True)
    hi_r = _fft_filter(nr, sr_i, hp_hz=3800.0, lp_hz=11000.0, order=2, is_loop=True)

    # Smooth diffuse late-tail onset (predelay ~22ms, bloom to 85ms)
    onset = np.clip((t - 0.022) / 0.068, 0.0, 1.0)
    onset = 0.5 - 0.5 * np.cos(math.pi * onset)
    env_lo = onset * np.exp(-6.9078 * t / (rt60 * 1.05))
    env_mid = onset * np.exp(-6.9078 * t / (rt60 * 0.72))
    env_hi = onset * np.exp(-6.9078 * t / (rt60 * 0.36))

    ir_l = lo_l * env_lo * 0.62 + mid_l * env_mid * 0.34 + hi_l * env_hi * 0.14
    ir_r = lo_r * env_lo * 0.62 + mid_r * env_mid * 0.34 + hi_r * env_hi * 0.14

    # Early reflections (asymmetric prime-like taps for wooden chamber clarity)
    early_taps = [
        (0.013, 0.42, 0.24), (0.019, 0.22, 0.40), (0.027, 0.34, 0.19),
        (0.034, 0.17, 0.32), (0.043, 0.27, 0.21), (0.052, 0.19, 0.25),
        (0.063, 0.21, 0.15), (0.074, 0.14, 0.20), (0.087, 0.15, 0.13),
    ]
    for d_s, gl, gr in early_taps:
        idx = int(round(d_s * sr_i))
        if idx < n_ir - 2:
            ir_l[idx] += gl
            ir_r[idx + 1] += gr

    # Warm the early reflections slightly and normalize IR RMS energy
    ir_l = _fft_filter(ir_l, sr_i, lp_hz=7600.0, hp_hz=45.0, order=1, is_loop=True)
    ir_r = _fft_filter(ir_r, sr_i, lp_hz=7600.0, hp_hz=45.0, order=1, is_loop=True)
    norm = math.sqrt(0.5 * (float(np.sum(ir_l * ir_l)) + float(np.sum(ir_r * ir_r))))
    if norm > 1e-9:
        ir_l /= norm
        ir_r /= norm
    _HALL_IR_CACHE[key] = (ir_l, ir_r)
    return ir_l, ir_r


def spatialize_orchestral_stereo(buf, sr=BGM_SR, spread_ms=11.5, hall_ms=27.0, width=0.58):
    """Lush seamless-loop master BGM chain: circular 2.0s stereo hall reverb, warm chorus, mono-bass anchor & EQ."""
    arr = np.asarray(buf, dtype=np.float64)
    if arr.ndim == 2 and arr.shape[0] == 2:
        dry_l, dry_r = arr[0].copy(), arr[1].copy()
        already_stereo = True
    else:
        m = arr.ravel()
        dry_l, dry_r = m.copy(), m.copy()
        already_stereo = False
    n = dry_l.size
    if n < 256:
        return dry_l, dry_r
    sr_i = int(sr)
    dur = n / float(sr_i)

    # 1. Seamless circular 2.0s stereo concert-hall reverb (wraps last-bar tail smoothly into bar 1!)
    rt60 = 1.95 + (width - 0.54) * 2.5
    ir_l, ir_r = _get_concert_hall_ir(sr_i, rt60=max(1.6, min(2.35, rt60)), seed=44100 + int(hall_ms * 10))
    if ir_l.size >= n:
        ir_l = ir_l[:n]
        ir_r = ir_r[:n]
    DL = np.fft.rfft(dry_l, n=n)
    DR = np.fft.rfft(dry_r, n=n)
    HL = np.fft.rfft(ir_l, n=n)
    HR = np.fft.rfft(ir_r, n=n)
    rev_l = np.fft.irfft(DL * HL * 0.84 + DR * HR * 0.16, n=n)
    rev_r = np.fft.irfft(DR * HR * 0.84 + DL * HL * 0.16, n=n)
    wet_rev = 0.25 if already_stereo else 0.30
    left = dry_l * (1.0 - wet_rev * 0.22) + rev_l * wet_rev
    right = dry_r * (1.0 - wet_rev * 0.22) + rev_r * wet_rev

    # 2. If input was mono, add subtle Haas width above 220 Hz
    if not already_stereo:
        mono_hi = _fft_filter(0.5 * (left + right), sr_i, hp_hz=220.0, order=1, is_loop=True)
        d_l = max(1, int(round(spread_ms * 0.001 * sr_i)))
        d_r = max(1, int(round((spread_ms + 5.2) * 0.001 * sr_i)))
        side = (np.roll(mono_hi, d_l) - np.roll(mono_hi, d_r)) * (0.42 * width)
        left += side
        right -= side

    # 3. Subtle warm stereo chorus (exact integer cycles over loop duration -> zero seam click!)
    t = np.arange(n, dtype=np.float64) / float(sr_i)
    cyc = max(1.0, round(dur * 0.28))
    lfo_l = 0.001 * (10.5 + 2.8 * np.sin(math.tau * cyc * t / dur)) * sr_i
    lfo_r = 0.001 * (11.2 + 2.8 * np.sin(math.tau * cyc * t / dur + math.pi * 0.65)) * sr_i
    base_idx = np.arange(n, dtype=np.float64)
    mid_hi_l = _fft_filter(dry_l, sr_i, hp_hz=240.0, lp_hz=6800.0, order=1, is_loop=True)
    mid_hi_r = _fft_filter(dry_r, sr_i, hp_hz=240.0, lp_hz=6800.0, order=1, is_loop=True)

    idx_l = (base_idx - lfo_l) % n
    i0_l = idx_l.astype(np.int32)
    fr_l = idx_l - i0_l
    ch_l = mid_hi_l[i0_l] * (1.0 - fr_l) + mid_hi_l[(i0_l + 1) % n] * fr_l

    idx_r = (base_idx - lfo_r) % n
    i0_r = idx_r.astype(np.int32)
    fr_r = idx_r - i0_r
    ch_r = mid_hi_r[i0_r] * (1.0 - fr_r) + mid_hi_r[(i0_r + 1) % n] * fr_r

    left += ch_r * 0.10
    right += ch_l * 0.10

    # 4. Mid/Side polish: tight mono bass < 160 Hz, warm expansive upper stereo width
    mid = 0.5 * (left + right)
    side = 0.5 * (left - right)
    side = _fft_filter(side, sr_i, hp_hz=160.0, order=2, is_loop=True) * (0.95 + (width - 0.50) * 1.1)
    left = mid + side
    right = mid - side

    # 5. Master EQ: +1.5 dB low-shelf warmth @ 120 Hz, -0.7 dB gentle clarity dip @ 3 kHz, -1.8 dB warm air rolloff @ 7.2 kHz
    left = _fft_shelf_eq(left, sr_i, low_hz=120.0, low_db=1.5, high_hz=7200.0, high_db=-1.8, mid_hz=3000.0, mid_db=-0.7, mid_q=1.1, is_loop=True)
    right = _fft_shelf_eq(right, sr_i, low_hz=120.0, low_db=1.5, high_hz=7200.0, high_db=-1.8, mid_hz=3000.0, mid_db=-0.7, mid_q=1.1, is_loop=True)
    left -= float(np.mean(left))
    right -= float(np.mean(right))
    return left, right


def env_exp(t, dur, decay=6.0):
    if t >= dur:
        return 0.0
    attack = min(1.0, t / 0.008)
    return attack * math.exp(-decay * t / max(0.01, dur))


def gen_sweep(dur, f0, f1, decay=5.0, noise=0.1, sq=0.0):
    n = int(SR * dur)
    out = []
    phase = 0.0
    rng = random.Random(int((f0 + f1) * 100))
    for i in range(n):
        t = i / SR
        p = t / dur
        freq = f0 + (f1 - f0) * p
        phase += math.tau * freq / SR
        tone = math.sin(phase) * (1.0 - sq) + (1.0 if math.sin(phase) >= 0 else -1.0) * sq
        if noise > 0.0:
            tone = tone * (1.0 - noise) + (rng.uniform(-1.0, 1.0)) * noise
        out.append(tone * env_exp(t, dur, decay))
    return out


def gen_chord(dur, freqs, decay=3.5):
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        v = sum(math.sin(math.tau * f * t) for f in freqs) / max(1, len(freqs))
        out.append(v * env_exp(t, dur, decay))
    return out


def gen_arpeggio(notes, note_dur=0.11, decay=3.2):
    total = []
    for idx, f in enumerate(notes):
        seg = gen_chord(note_dur * 1.8, [f, f * 1.5], decay)
        start = int(idx * note_dur * SR)
        while len(total) < start + len(seg):
            total.append(0.0)
        for j, s in enumerate(seg):
            total[start + j] += s
    return total


def mix(*tracks):
    length = max((len(t) for t in tracks), default=0)
    out = [0.0] * length
    for tr in tracks:
        for i, v in enumerate(tr):
            out[i] += v
    return out


def gen_seamless_wind(dur=6.0):
    """Gentle fantasy meadow breeze with soft distant ocean surf, seamlessly crossfaded."""
    n = int(SR * dur)
    rng = random.Random(202601)
    # 2-pole low-pass filtered noise modulated by slow periodic swells (exact integer cycles for seamless loop!)
    raw = []
    lp1 = 0.0
    lp2 = 0.0
    for i in range(n + int(SR * 0.5)):
        t = i / SR
        swell = 0.45 + 0.35 * math.sin(math.tau * 1.0 * t / dur) + 0.20 * math.sin(math.tau * 2.0 * t / dur + 1.2)
        w = rng.uniform(-1.0, 1.0)
        alpha = 0.025 + 0.028 * swell
        lp1 += alpha * (w - lp1)
        lp2 += (alpha * 0.75) * (lp1 - lp2)
        # Whisper-soft airy harmonic shimmer
        air = math.sin(math.tau * 220.0 * t) * 0.012 * swell + math.sin(math.tau * 330.0 * t) * 0.008 * swell
        raw.append(lp2 * (1.2 + 0.8 * swell) + air)
    # Crossfade overlap tail into start for zero click on loop wrap
    ov = int(SR * 0.4)
    out = raw[:n]
    for j in range(ov):
        f = j / float(ov)
        out[j] = out[j] * f + raw[n + j] * (1.0 - f)
    return out


def gen_seamless_forge_fire(dur=4.0):
    """Warm blacksmith forge hearth rumble with crisp periodic ember crackles."""
    n = int(SR * dur)
    rng = random.Random(202602)
    raw = []
    lp = 0.0
    crackle_env = 0.0
    for i in range(n + int(SR * 0.35)):
        t = i / SR
        hum = math.sin(math.tau * 55.0 * t) * 0.16 + math.sin(math.tau * 110.0 * t) * 0.09
        w = rng.uniform(-1.0, 1.0)
        lp += 0.055 * (w - lp)
        if rng.random() < 0.0018:
            crackle_env = rng.uniform(0.35, 0.85)
        crackle_env *= 0.965
        crackle = rng.uniform(-1.0, 1.0) * crackle_env * 0.55
        flicker = 0.75 + 0.25 * math.sin(math.tau * 3.0 * t / dur)
        raw.append((lp * 1.5 + hum) * flicker + crackle)
    ov = int(SR * 0.3)
    out = raw[:n]
    for j in range(ov):
        f = j / float(ov)
        out[j] = out[j] * f + raw[n + j] * (1.0 - f)
    return out


def main():
    save_wav("bow_shoot.wav", mix(gen_sweep(0.18, 540, 220, 5.5, 0.35), gen_sweep(0.12, 920, 420, 7.0, 0.1)))
    save_wav("fireball_cast.wav", mix(gen_sweep(0.32, 220, 680, 4.0, 0.45), gen_sweep(0.28, 120, 320, 3.0, 0.25)))
    save_wav("fireball_explode.wav", mix(gen_sweep(0.45, 160, 42, 4.5, 0.72), gen_sweep(0.30, 95, 34, 3.2, 0.4)))
    save_wav("sniper_shot.wav", mix(gen_sweep(0.26, 1300, 140, 6.5, 0.55, 0.3), gen_sweep(0.18, 220, 55, 5.0, 0.2)))
    save_wav("axe_swing.wav", gen_sweep(0.22, 340, 110, 5.0, 0.5))
    save_wav("hit_marker.wav", gen_chord(0.09, [1320, 1760], 8.0))
    save_wav("armor_break.wav", mix(gen_sweep(0.24, 1500, 400, 5.0, 0.4, 0.4), gen_chord(0.22, [880, 1174, 1480], 4.5)))
    save_wav("chicken_transform.wav", gen_arpeggio([380, 560, 490, 760], 0.06, 4.5))

    # Chicken cluck: double warbled nasal chirp
    c1 = gen_sweep(0.09, 620, 880, 4.0, 0.15, 0.25)
    c2 = gen_sweep(0.11, 790, 520, 4.5, 0.15, 0.25)
    save_wav("chicken_cluck.wav", c1 + [0.0] * int(0.03 * SR) + c2)

    save_wav("chicken_revive.wav", gen_arpeggio([440, 554, 659, 880], 0.08, 3.0))
    save_wav("horse_summon.wav", gen_arpeggio([260, 390, 520, 680], 0.07, 4.0))
    save_wav("horse_gallop.wav", mix(gen_sweep(0.08, 170, 65, 8.0, 0.6), gen_sweep(0.07, 240, 80, 7.0, 0.4)))
    save_wav("chest_open.wav", gen_arpeggio([523, 659, 784, 1046], 0.065, 3.5))
    save_wav("pickup_loot.wav", gen_arpeggio([660, 990], 0.055, 5.0))
    save_wav("disenchant.wav", gen_sweep(0.22, 920, 320, 4.5, 0.25))
    save_wav("forge_start.wav", mix(gen_chord(0.35, [220, 440, 660], 3.5), gen_sweep(0.25, 140, 420, 4.0, 0.3)))
    save_wav("forge_complete.wav", gen_arpeggio([523, 659, 784, 1046, 1318], 0.09, 2.5))
    save_wav("potion_drink.wav", gen_arpeggio([480, 600, 720, 960], 0.06, 4.0))
    save_wav("ability_dash.wav", gen_sweep(0.22, 240, 980, 4.5, 0.45))
    save_wav("victory_fanfare.wav", gen_arpeggio([523, 659, 784, 1046, 784, 1046, 1568], 0.12, 2.2))
    save_wav("ping_beacon.wav", gen_arpeggio([1046.5, 1568.0, 2093.0], 0.055, 4.2))
    save_wav("ambient_meadow_wind.wav", gen_seamless_wind(6.0))
    save_wav("ambient_forge_fire.wav", gen_seamless_forge_fire(4.0))
    save_wav("footstep_grass.wav", mix(gen_sweep(0.09, 135, 55, 9.0, 0.72), gen_sweep(0.07, 420, 180, 10.0, 0.85)))
    save_wav("footstep_stone.wav", mix(gen_sweep(0.08, 620, 210, 11.0, 0.55), gen_chord(0.05, [980.0, 1460.0], 14.0)))
    save_wav("crit_hit.wav", mix(gen_chord(0.24, [1568.0, 2093.0, 2637.0], 5.2), gen_sweep(0.14, 1320, 2640, 6.5, 0.08)))
    save_wav("emote_cheer.wav", gen_arpeggio([587.3, 880.0, 1174.7, 1480.0], 0.065, 3.2))
    save_wav("kill_streak.wav", mix(gen_arpeggio([440.0, 659.2, 880.0, 1318.5], 0.085, 2.4), gen_chord(0.42, [220.0, 440.0], 3.0)))
    # Arcane Storm shrinking siren horn (deep mythic brass fifth + rising ethereal shimmer)
    save_wav(
        "storm_warn.wav",
        mix(
            gen_chord(0.95, [146.8, 220.0, 293.7], 2.1),
            gen_sweep(0.85, 196.0, 392.0, 2.4, 0.22, 0.15),
            gen_sweep(0.65, 587.3, 440.0, 3.0, 0.12),
        ),
    )
    # Crisp tactical Duo Callout chime (F1-F4)
    save_wav("duo_callout.wav", gen_arpeggio([880.0, 1318.5, 1760.0], 0.048, 4.8))
    # Epic fantasy match start war-drum + brass fifth
    drum1 = gen_sweep(0.22, 115.0, 48.0, 6.0, 0.35)
    drum2 = [0.0] * int(0.18 * SR) + gen_sweep(0.26, 125.0, 44.0, 5.2, 0.32)
    horn = [0.0] * int(0.28 * SR) + gen_chord(0.75, [261.6, 392.0, 523.2], 2.4)
    save_wav("match_start.wav", mix(drum1, drum2, horn))
    # Warm harp-chime Zone Discovery toast
    save_wav("zone_discover.wav", gen_arpeggio([392.0, 493.9, 587.3, 784.0, 987.8], 0.075, 2.8))
    # Soft rushing feathered wing flap whoosh
    save_wav("wing_flap.wav", mix(gen_sweep(0.24, 380.0, 140.0, 4.8, 0.72), gen_sweep(0.18, 190.0, 95.0, 5.5, 0.45)))
    # Crisp crystal countdown tick (final 3s Chicken Revive & Duel Countdown)
    save_wav("countdown_tick.wav", mix(gen_chord(0.11, [1174.7, 1760.0], 11.0), gen_sweep(0.08, 2200.0, 1400.0, 13.0, 0.05)))
    # Arcane Jump Pad skyward launch burst (rising resonant wind + crystal arpeggio)
    save_wav("jump_pad.wav", mix(gen_sweep(0.42, 180.0, 1180.0, 3.4, 0.35), gen_arpeggio([523.2, 784.0, 1046.5, 1568.0], 0.055, 3.5)))
    # Playful chicken customization chirp chime
    save_wav("chicken_customize.wav", mix(gen_arpeggio([659.2, 987.8, 1318.5], 0.048, 4.8), gen_sweep(0.10, 580.0, 860.0, 5.5, 0.12)))
    # Radiant Arcane Shrine blessing chime (ascending ethereal harp-bell chord)
    save_wav(
        "shrine_blessing.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 987.8, 1046.5, 1318.5], 0.068, 2.5),
            gen_chord(0.82, [261.6, 523.2, 784.0], 2.2),
        ),
    )
    # Crisp tactile fantasy UI click
    save_wav("ui_click.wav", mix(gen_chord(0.055, [987.8, 1480.0], 18.0), gen_sweep(0.045, 720.0, 280.0, 20.0, 0.18)))

    # Seamless 2.0s 3D spatial arcane hum loop (for Jump Pads & Healing Shrines)
    hum_n = int(2.0 * SR)
    hum_samples = []
    for i in range(hum_n):
        t = i / SR
        breath = 0.72 + 0.28 * math.sin(2.0 * math.pi * 0.5 * t)
        shimmer = 0.65 + 0.35 * math.sin(2.0 * math.pi * 1.5 * t)
        val = (
            0.34 * math.sin(2.0 * math.pi * 220.0 * t)
            + 0.26 * math.sin(2.0 * math.pi * 330.0 * t) * breath
            + 0.16 * math.sin(2.0 * math.pi * 440.0 * t)
            + 0.14 * math.sin(2.0 * math.pi * 660.0 * t) * shimmer
            + 0.08 * math.sin(2.0 * math.pi * 880.0 * t) * shimmer
        ) * 0.42
        hum_samples.append(val)
    save_wav("ambient_arcane_hum.wav", hum_samples)

    # Seamless 2.0s Final Circle Tension loop (rhythmic heartbeat war-drum + dark mythic drone)
    tens_n = int(2.0 * SR)
    tens_samples = []
    for i in range(tens_n):
        t = i / SR
        # Heartbeat double-pulse every 1.0 second (at 0.0s & 0.26s)
        t_mod = t % 1.0
        beat1 = math.exp(-t_mod * 14.0) * math.sin(2.0 * math.pi * (72.0 - 22.0 * min(t_mod * 4.0, 1.0)) * t_mod)
        t_b2 = t_mod - 0.26
        beat2 = (math.exp(-t_b2 * 16.0) * math.sin(2.0 * math.pi * 64.0 * t_b2)) if t_b2 >= 0.0 else 0.0
        drone = (
            0.20 * math.sin(2.0 * math.pi * 110.0 * t)
            + 0.14 * math.sin(2.0 * math.pi * 165.0 * t) * (0.7 + 0.3 * math.sin(2.0 * math.pi * 1.0 * t))
            + 0.08 * math.sin(2.0 * math.pi * 220.0 * t)
        )
        tens_samples.append((0.68 * beat1 + 0.46 * beat2 + drone) * 0.55)
    save_wav("final_circle_tension.wav", tens_samples)

    # Round 17: 3 Tactical Rune SFX (Shield Ward, Frost Nova, Phoenix Feather)
    save_wav(
        "rune_shield.wav",
        mix(
            gen_chord(0.45, [440.0, 659.2, 880.0], 3.2),
            gen_sweep(0.32, 220.0, 660.0, 4.0, 0.14),
        ),
    )
    save_wav(
        "rune_frost.wav",
        mix(
            gen_sweep(0.42, 1960.0, 420.0, 4.5, 0.48),
            gen_arpeggio([1760.0, 1568.0, 1318.5, 1046.5], 0.045, 5.0),
        ),
    )
    save_wav(
        "rune_phoenix.wav",
        mix(
            gen_sweep(0.46, 260.0, 1320.0, 3.0, 0.36),
            gen_chord(0.58, [523.2, 784.0, 1046.5], 2.4),
        ),
    )
    # Round 18: Crystal Fountain Heal, 1v1 Duel Overdrive Horn & Duo Partner Radio Ack
    save_wav(
        "fountain_heal.wav",
        mix(
            gen_arpeggio([659.2, 880.0, 1174.7, 1568.0], 0.055, 3.6),
            gen_sweep(0.32, 920.0, 1480.0, 4.2, 0.08),
        ),
    )
    save_wav(
        "overdrive_horn.wav",
        mix(
            gen_chord(0.88, [196.0, 293.7, 392.0, 587.3], 2.0),
            gen_sweep(0.72, 220.0, 880.0, 2.5, 0.25, 0.12),
        ),
    )
    save_wav(
        "duo_ack.wav",
        gen_arpeggio([784.0, 1174.7], 0.065, 5.2),
    )
    # Round 19: King Bounty Claimed & Tier-4 Mythic Weapon Forged Upgrade
    save_wav(
        "bounty_claim.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1318.5], 0.068, 2.6),
            gen_chord(0.75, [261.6, 523.2, 784.0], 2.2),
        ),
    )
    save_wav(
        "mythic_upgrade.wav",
        mix(
            gen_chord(0.55, [440.0, 659.2, 880.0, 1318.5], 2.6),
            gen_sweep(0.45, 330.0, 1320.0, 3.2, 0.16),
        ),
    )
    # Round 20: Seamless 3.0s Twilight Night Ambient Loop (mystic breeze + melodic night crickets)
    tw_n = int(3.0 * SR)
    tw_samples = []
    for i in range(tw_n):
        t = i / SR
        breeze = 0.07 * math.sin(2.0 * math.pi * 0.6667 * t) * math.sin(2.0 * math.pi * 145.0 * t)
        shimmer = 0.05 * math.sin(2.0 * math.pi * 293.7 * t) * (0.65 + 0.35 * math.sin(2.0 * math.pi * 1.0 * t))
        # Rhythmic soft night cricket pulses twice per 3.0s loop
        c_mod = t % 1.5
        chirp = 0.0
        if 0.15 <= c_mod <= 0.42:
            c_env = math.sin(math.pi * (c_mod - 0.15) / 0.27) * (0.5 + 0.5 * math.sin(2.0 * math.pi * 22.0 * c_mod))
            chirp = 0.11 * c_env * math.sin(2.0 * math.pi * 3840.0 * t)
        elif 0.52 <= c_mod <= 0.72:
            c_env = math.sin(math.pi * (c_mod - 0.52) / 0.20) * (0.5 + 0.5 * math.sin(2.0 * math.pi * 24.0 * c_mod))
            chirp = 0.08 * c_env * math.sin(2.0 * math.pi * 4120.0 * t)
        tw_samples.append((breeze + shimmer + chirp) * 0.82)
    save_wav("ambient_twilight_night.wav", tw_samples)
    # Round 21: Volatile Mana Barrel Explosion & Emerald Gale Wind-Boost Gate Whoosh
    save_wav(
        "mana_barrel_explode.wav",
        mix(
            gen_sweep(0.62, 165.0, 38.0, 3.8, 0.72),
            gen_arpeggio([1568.0, 1318.5, 1975.5, 2349.3, 1760.0], 0.042, 6.2),
        ),
    )
    save_wav(
        "wind_boost.wav",
        mix(
            gen_sweep(0.55, 320.0, 1480.0, 2.8, 0.34),
            gen_arpeggio([587.3, 880.0, 1174.7, 1760.0], 0.055, 4.0),
        ),
    )
    # Round 22: Secret Golden Relic Unlock Fanfare & Weapon Inspect Flourish
    save_wav(
        "relic_unlock.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1318.5, 1568.0], 0.062, 2.4),
            gen_chord(0.85, [392.0, 587.3, 784.0, 1174.7], 2.0),
        ),
    )
    save_wav(
        "weapon_inspect.wav",
        mix(
            gen_sweep(0.28, 720.0, 1980.0, 6.0, 0.16),
            gen_arpeggio([1046.5, 1568.0], 0.055, 5.5),
        ),
    )
    # Round 23: Arcane Waystone Teleporter Warp & Forge Quick-Craft Spark
    save_wav(
        "portal_warp.wav",
        mix(
            gen_sweep(0.62, 180.0, 1680.0, 2.4, 0.36),
            gen_chord(0.65, [392.0, 587.3, 987.8, 1318.5], 2.8),
        ),
    )
    save_wav(
        "quick_craft.wav",
        mix(
            gen_arpeggio([880.0, 1318.5, 1760.0], 0.045, 5.0),
            gen_sweep(0.22, 620.0, 1440.0, 5.5, 0.22),
        ),
    )
    # Round 24: Mythic Ascended Synergy Awakening & Seamless 3.0s Storm Wind Howl Loop
    save_wav(
        "ascended_awaken.wav",
        mix(
            gen_chord(0.95, [261.6, 392.0, 523.2, 659.2, 1046.5], 1.8),
            gen_arpeggio([523.2, 784.0, 1046.5, 1318.5, 1568.0, 2093.0], 0.058, 2.4),
        ),
    )
    sw_n = int(3.0 * SR)
    sw_samples = []
    for i in range(sw_n):
        t = i / SR
        gust = 0.55 + 0.45 * math.sin(2.0 * math.pi * 0.6667 * t)
        howl = 0.14 * gust * math.sin(2.0 * math.pi * (185.0 + 38.0 * math.sin(2.0 * math.pi * 0.3333 * t)) * t)
        sub = 0.10 * math.sin(2.0 * math.pi * 78.0 * t) * (0.6 + 0.4 * math.cos(2.0 * math.pi * 1.0 * t))
        whis = 0.06 * gust * math.sin(2.0 * math.pi * 620.0 * t) * math.sin(2.0 * math.pi * 1.3333 * t)
        sw_samples.append((howl + sub + whis) * 0.85)
    save_wav("storm_wind_howl.wav", sw_samples)
    # Round 25: Power Surge 4th-Shot Charged Strike Boom
    save_wav(
        "power_shot.wav",
        mix(
            gen_sweep(0.36, 980.0, 220.0, 4.2, 0.55),
            gen_arpeggio([880.0, 1318.5, 1760.0, 2349.3], 0.032, 6.0),
        ),
    )
    # Round 26: Seamless 3.5s Coastal Ocean Waves Ambient Loop & Electrifying Rapid Multi-Kill Combo Fanfare (60 WAV Milestone!)
    ow_n = int(3.5 * SR)
    ow_samples = []
    rng_ow = random.Random(2626)
    lp_val = 0.0
    for i in range(ow_n):
        t = i / SR
        swell = 0.45 + 0.55 * (0.5 - 0.5 * math.cos(2.0 * math.pi * (t / 3.5)))
        raw_n = rng_ow.uniform(-1.0, 1.0)
        lp_val = lp_val * 0.92 + raw_n * 0.08
        foam = lp_val * (0.34 * swell + 0.08)
        undertow = 0.06 * swell * math.sin(2.0 * math.pi * (62.0 + 12.0 * math.sin(2.0 * math.pi * t / 3.5)) * t)
        ow_samples.append((foam + undertow) * 0.88)
    save_wav("ambient_ocean_waves.wav", ow_samples)
    save_wav(
        "multi_kill_combo.wav",
        mix(
            gen_arpeggio([587.3, 880.0, 1174.7, 1480.0, 1760.0, 2349.3], 0.048, 3.2),
            gen_chord(0.75, [293.7, 587.3, 880.0, 1174.7], 2.2),
        ),
    )
    # Round 27: World Boss Titan Roar, Boss Defeat Fanfare, Match Perk Draft Chime & Smart Loot Ping Bell (64 WAVs!)
    save_wav(
        "boss_roar.wav",
        mix(
            gen_sweep(0.85, 195.0, 52.0, 2.2, 0.85),
            gen_chord(0.82, [82.4, 123.5, 164.8], 2.6),
        ),
    )
    save_wav(
        "boss_defeat.wav",
        mix(
            gen_chord(1.15, [261.6, 392.0, 523.2, 659.2, 784.0], 1.5),
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1318.5, 1568.0, 2093.0], 0.055, 2.0),
        ),
    )
    save_wav(
        "perk_unlock.wav",
        mix(
            gen_arpeggio([659.2, 880.0, 1174.7, 1568.0, 2093.0], 0.045, 3.6),
            gen_chord(0.65, [440.0, 659.2, 880.0], 2.5),
        ),
    )
    save_wav(
        "loot_ping.wav",
        mix(
            gen_arpeggio([1046.5, 1568.0, 2093.0], 0.040, 4.8),
            gen_sweep(0.24, 920.0, 1860.0, 5.5, 0.25),
        ),
    )
    # Round 28: Starfall Meteor Impact, Cursed Vault Unlock Fanfare, Pegasus Wing Sweep & Starlight Emote Sparkle (68 WAVs!)
    save_wav(
        "meteor_fall.wav",
        mix(
            gen_sweep(0.95, 1480.0, 68.0, 2.0, 0.72),
            gen_chord(0.88, [110.0, 220.0, 329.6, 523.2], 2.4),
        ),
    )
    save_wav(
        "vault_unlock.wav",
        mix(
            gen_arpeggio([440.0, 554.4, 659.2, 880.0, 1108.7, 1318.5, 1760.0], 0.052, 2.2),
            gen_chord(1.05, [220.0, 440.0, 659.2, 880.0], 1.6),
        ),
    )
    save_wav(
        "pegasus_wing.wav",
        mix(
            gen_sweep(0.42, 420.0, 1180.0, 3.8, 0.36),
            gen_arpeggio([784.0, 1174.7, 1568.0], 0.048, 4.4),
        ),
    )
    save_wav(
        "emote_sparkle.wav",
        mix(
            gen_arpeggio([880.0, 1174.7, 1480.0, 1760.0, 2349.3], 0.038, 4.6),
            gen_chord(0.45, [587.3, 880.0, 1174.7], 3.2),
        ),
    )
    # Round 29: Royal Bounty Complete, Waterwheel Meadow Chime, Low-HP Heartbeat Pulse & Victory Trophy Fanfare (72 WAVs!)
    save_wav(
        "bounty_complete.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1318.5, 1568.0], 0.048, 2.6),
            gen_chord(0.85, [261.6, 523.2, 784.0, 1046.5], 2.0),
        ),
    )
    save_wav(
        "waterwheel_chime.wav",
        mix(
            gen_arpeggio([784.0, 987.8, 1174.7, 1568.0], 0.060, 3.8),
            gen_sweep(0.42, 620.0, 340.0, 4.5, 0.16),
        ),
    )
    hb1 = gen_sweep(0.14, 78.0, 36.0, 8.5, 0.22)
    hb2 = [0.0] * int(0.17 * SR) + gen_sweep(0.16, 68.0, 32.0, 7.8, 0.18)
    save_wav("heartbeat_low.wav", mix(hb1, hb2))
    save_wav(
        "trophy_fanfare.wav",
        mix(
            gen_arpeggio([392.0, 523.2, 659.2, 784.0, 1046.5, 1318.5, 1568.0, 2093.0], 0.065, 1.8),
            gen_chord(1.30, [261.6, 392.0, 523.2, 784.0], 1.4),
        ),
    )
    # Round 30: Portable Sanctuary Campfire Deploy & Heal Tick, Wishing Fountain Chime & MVP Badge Unlock (76 WAVs!)
    save_wav(
        "campfire_deploy.wav",
        mix(
            gen_sweep(0.32, 160.0, 380.0, 5.2, 0.48),
            gen_chord(0.44, [293.7, 440.0, 587.3], 4.2),
        ),
    )
    save_wav(
        "campfire_heal_tick.wav",
        mix(
            gen_arpeggio([659.2, 880.0, 1046.5], 0.042, 5.5),
            gen_chord(0.28, [440.0, 659.2], 5.0),
        ),
    )
    save_wav(
        "wishing_fountain_chime.wav",
        mix(
            gen_arpeggio([659.2, 784.0, 987.8, 1318.5, 1568.0], 0.065, 2.8),
            gen_chord(0.70, [329.6, 659.2, 987.8], 2.4),
        ),
    )
    save_wav(
        "mvp_badge_unlock.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1568.0], 0.052, 2.4),
            gen_chord(0.82, [261.6, 523.2, 1046.5], 2.0),
        ),
    )

    # Round 31 / Wave 2: 44.1 kHz Rich 60s Multi-Section Studio Ghibli Orchestral BGM Loops!
    for bgm_name, bgm_fn in [
        ("bgm_ghibli_menu.wav", gen_bgm_ghibli_menu),
        ("bgm_ghibli_meadow.wav", gen_bgm_ghibli_meadow),
        ("bgm_ghibli_battle.wav", gen_bgm_ghibli_battle),
        ("bgm_ghibli_victory.wav", gen_bgm_ghibli_victory),
    ]:
        bl, br = spatialize_orchestral_stereo(bgm_fn(), sr=BGM_SR)
        save_wav_stereo(bgm_name, bl, br, sr=BGM_SR)

    # Round 33: 4 New Class Passive & Ghibli Emote SFX (84 WAVs total!)
    save_wav(
        "phantom_ambush_ready.wav",
        mix(
            gen_sweep(0.32, 340.0, 920.0, 5.0, 0.24),
            gen_arpeggio([587.3, 880.0, 1174.7], 0.045, 5.2),
        ),
    )
    save_wav(
        "phantom_ambush_strike.wav",
        mix(
            gen_sweep(0.28, 1680.0, 210.0, 6.2, 0.42),
            gen_chord(0.30, [440.0, 659.2, 1318.5], 5.5),
        ),
    )
    save_wav(
        "arcane_flow_stack.wav",
        mix(
            gen_arpeggio([659.2, 987.8, 1318.5, 1760.0], 0.042, 4.4),
            gen_chord(0.36, [523.2, 784.0], 4.2),
        ),
    )
    save_wav(
        "emote_wave_chime.wav",
        mix(
            gen_arpeggio([784.0, 987.8, 1174.7, 1568.0], 0.052, 4.0),
            gen_chord(0.45, [523.2, 784.0, 1046.5], 3.4),
        ),
    )
    # Round 34: Royal Chicken Emote Dance, Chicken Revive Grace Shield, Duo Partner Wave & Twilight Firefly Chime
    save_wav(
        "chicken_emote_dance.wav",
        mix(
            gen_arpeggio([659.2, 784.0, 1046.5, 987.8, 1318.5], 0.068, 4.2),
            gen_sweep(0.24, 520.0, 980.0, 5.2, 0.25),
        ),
    )
    save_wav(
        "chicken_revive_shield.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1318.5], 0.055, 3.2),
            gen_chord(0.68, [523.2, 784.0, 1046.5, 1568.0], 2.6),
        ),
    )
    save_wav(
        "duo_partner_wave.wav",
        mix(
            gen_arpeggio([880.0, 1174.7, 1318.5], 0.058, 4.2),
            gen_chord(0.38, [587.3, 880.0, 1174.7], 3.6),
        ),
    )
    save_wav(
        "firefly_chime_ambient.wav",
        mix(
            gen_arpeggio([1318.5, 1568.0, 2093.0, 1760.0], 0.075, 3.8),
            gen_chord(0.55, [784.0, 1174.7], 3.0),
        ),
    )
    # Round 35: 1v1 Duel Crystal Spawn & Claim, Cozy Kitten Companion Chime & Victory Podium Dance Fanfare
    save_wav(
        "duel_crystal_spawn.wav",
        mix(
            gen_arpeggio([523.2, 784.0, 1046.5, 1568.0, 2093.0], 0.062, 3.0),
            gen_chord(0.75, [261.6, 523.2, 784.0, 1046.5], 2.2),
        ),
    )
    save_wav(
        "duel_crystal_claim.wav",
        mix(
            gen_arpeggio([659.2, 987.8, 1318.5, 1975.5], 0.048, 3.2),
            gen_chord(0.65, [523.2, 659.2, 987.8, 1318.5], 2.8),
        ),
    )
    save_wav(
        "kitten_purr_chime.wav",
        mix(
            gen_arpeggio([1046.5, 1318.5, 1568.0], 0.055, 4.6),
            gen_sweep(0.22, 620.0, 1120.0, 5.5, 0.22),
        ),
    )
    save_wav(
        "podium_dance_fanfare.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1318.5, 1568.0], 0.058, 3.4),
            gen_chord(0.72, [523.2, 784.0, 1046.5], 2.5),
        ),
    )
    # Round 36: Forge Anvil Hammer Clink, Warrior Slam Shield Surge, Hunter Longshot Twang & Seaside Bakery Shop Bell
    save_wav(
        "forge_hammer_clink.wav",
        mix(
            gen_chord(0.32, [1046.5, 1661.2, 2489.0], 7.5),
            gen_sweep(0.12, 1850.0, 420.0, 9.0, 0.35),
        ),
    )
    save_wav(
        "warrior_slam_shield.wav",
        mix(
            gen_sweep(0.28, 340.0, 110.0, 4.8, 0.48),
            gen_chord(0.45, [392.0, 587.3, 784.0], 4.0),
        ),
    )
    save_wav(
        "hunter_longshot_twang.wav",
        mix(
            gen_sweep(0.26, 1480.0, 620.0, 6.0, 0.32),
            gen_arpeggio([880.0, 1318.5, 1760.0], 0.036, 5.2),
        ),
    )
    save_wav(
        "bakery_bell_chime.wav",
        mix(
            gen_arpeggio([1174.7, 1568.0, 1975.5], 0.068, 3.6),
            gen_chord(0.62, [784.0, 1174.7, 1568.0], 2.8),
        ),
    )
    # Round 37 (100 WAV Milestone!): Spirit Bathhouse Lantern Chime, Warm Bakery Pastry Heal, Storm 10s Warning Bell & Duo Bot Danger Ping
    save_wav(
        "bathhouse_lantern_chime.wav",
        mix(
            gen_arpeggio([587.3, 880.0, 1174.7, 1318.5, 1760.0], 0.072, 3.4),
            gen_chord(0.85, [293.7, 440.0, 880.0], 2.4),
        ),
    )
    save_wav(
        "bakery_pastry_heal.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5], 0.055, 3.8),
            gen_chord(0.58, [523.2, 784.0, 987.8], 3.1),
        ),
    )
    save_wav(
        "storm_warning_chime.wav",
        mix(
            gen_chord(0.95, [392.0, 587.3, 932.3], 2.4),
            gen_sweep(0.62, 660.0, 392.0, 2.8, 0.28),
        ),
    )
    save_wav(
        "bot_danger_ping.wav",
        mix(
            gen_arpeggio([987.8, 1318.5, 987.8], 0.052, 5.2),
            gen_chord(0.32, [659.2, 987.8], 5.6),
        ),
    )
    # Round 38: Yuzu Onsen Steam Splash & Soak Heal, Duo Emergency Potion Toss & Calcifer Cozy Hearth Crackle
    save_wav(
        "onsen_steam_splash.wav",
        mix(
            gen_sweep(0.45, 320.0, 680.0, 3.2, 0.72),
            gen_sweep(0.38, 420.0, 740.0, 3.6, 0.26),
        ),
    )
    save_wav(
        "onsen_soak_heal.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 880.0, 1046.5], 0.085, 3.4),
            gen_chord(0.75, [392.0, 587.3, 880.0], 2.5),
        ),
    )
    save_wav(
        "duo_potion_toss.wav",
        mix(
            gen_sweep(0.28, 360.0, 1280.0, 4.6, 0.34),
            gen_arpeggio([784.0, 1046.5, 1318.5, 1568.0], 0.044, 4.2),
        ),
    )
    save_wav(
        "calcifer_crackle_giggle.wav",
        mix(
            gen_arpeggio([880.0, 1174.7, 1318.5, 1760.0], 0.048, 4.8),
            gen_sweep(0.22, 1200.0, 2200.0, 6.5, 0.58),
        ),
    )
    # Round 39 / Wave 2: 44.1 kHz 60s Studio Ghibli Boss Battle Orchestral Theme + Catbus Horn, Forest Stag Chime, Mage Soar Gust & Assassin Shadow Chime
    bl_boss, br_boss = spatialize_orchestral_stereo(gen_bgm_ghibli_boss(), sr=BGM_SR, spread_ms=13.0, hall_ms=31.0, width=0.58)
    save_wav_stereo("bgm_ghibli_boss.wav", bl_boss, br_boss, sr=BGM_SR)
    save_wav(
        "catbus_express_horn.wav",
        mix(
            gen_chord(0.42, [349.2, 523.2, 659.2], 3.2),
            gen_arpeggio([659.2, 784.0, 1046.5], 0.068, 3.8),
        ),
    )
    save_wav(
        "forest_stag_chime.wav",
        mix(
            gen_arpeggio([587.3, 880.0, 1046.5, 1318.5, 1760.0], 0.065, 3.0),
            gen_chord(0.90, [293.7, 440.0, 659.2], 2.2),
        ),
    )
    save_wav(
        "mage_soar_gust.wav",
        mix(
            gen_sweep(0.36, 340.0, 1180.0, 4.2, 0.48),
            gen_arpeggio([659.2, 987.8, 1318.5], 0.052, 4.5),
        ),
    )
    save_wav(
        "assassin_shadow_chime.wav",
        mix(
            gen_sweep(0.26, 1520.0, 380.0, 6.2, 0.38),
            gen_arpeggio([987.8, 1318.5, 1975.5], 0.036, 5.4),
        ),
    )
    # Round 40: Furin Wind-Chime Pavilion, Sakura Breeze & Golden Updraft Weather, Duo Harmony Chime & Airship Bell (114 WAVs!)
    save_wav(
        "wind_chime_pavilion.wav",
        mix(
            gen_arpeggio([1568.0, 2093.0, 2349.3, 2637.0, 3136.0], 0.058, 3.6),
            gen_chord(0.75, [1046.5, 1318.5, 1568.0], 3.0),
        ),
    )
    save_wav(
        "weather_sakura_breeze.wav",
        mix(
            gen_sweep(0.85, 280.0, 740.0, 2.4, 0.55),
            gen_arpeggio([523.2, 659.2, 784.0, 987.8, 1318.5], 0.082, 2.8),
        ),
    )
    save_wav(
        "weather_golden_updraft.wav",
        mix(
            gen_sweep(0.78, 320.0, 1480.0, 3.0, 0.48),
            gen_arpeggio([587.3, 880.0, 1174.7, 1480.0], 0.068, 3.2),
        ),
    )
    save_wav(
        "duo_harmony_chime.wav",
        mix(
            gen_arpeggio([659.2, 784.0, 1046.5, 1318.5, 1568.0], 0.056, 3.4),
            gen_chord(0.82, [523.2, 659.2, 784.0, 1046.5], 2.6),
        ),
    )
    save_wav(
        "airship_propeller_bell.wav",
        mix(
            gen_chord(0.55, [880.0, 1318.5, 1760.0], 4.2),
            gen_sweep(0.48, 190.0, 560.0, 3.6, 0.44),
        ),
    )
    # Round 41: Witch Herb Greenhouse Harvest & 4 Forge Spirit Enchantment Scrolls (120 WAV Milestone!)
    save_wav(
        "herb_greenhouse_harvest.wav",
        mix(
            gen_arpeggio([659.2, 784.0, 987.8, 1318.5, 1568.0], 0.052, 3.4),
            gen_chord(0.70, [523.2, 784.0, 1174.7], 2.8),
        ),
    )
    save_wav(
        "forge_scroll_craft.wav",
        mix(
            gen_arpeggio([587.3, 880.0, 1174.7, 1480.0, 1760.0], 0.048, 3.0),
            gen_sweep(0.38, 420.0, 1420.0, 3.8, 0.22),
        ),
    )
    save_wav(
        "scroll_flame_ignite.wav",
        mix(
            gen_sweep(0.50, 180.0, 740.0, 3.2, 0.56),
            gen_chord(0.62, [440.0, 554.4, 659.2, 880.0], 3.2),
        ),
    )
    save_wav(
        "scroll_river_ward.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1318.5], 0.056, 3.6),
            gen_chord(0.72, [261.6, 392.0, 587.3], 2.6),
        ),
    )
    save_wav(
        "scroll_gale_rush.wav",
        mix(
            gen_sweep(0.52, 340.0, 1620.0, 2.8, 0.34),
            gen_arpeggio([784.0, 1046.5, 1318.5, 1760.0], 0.045, 4.4),
        ),
    )
    save_wav(
        "scroll_starlight_burst.wav",
        mix(
            gen_arpeggio([1046.5, 1318.5, 1568.0, 2093.0, 2637.0], 0.044, 3.8),
            gen_chord(0.66, [523.2, 784.0, 1046.5, 1568.0], 3.0),
        ),
    )
    # Round 42: 6 Spirit Overcharge Ultimate & Ghibli Clockwork Train Station WAVs (126 WAV Milestone!)
    save_wav(
        "overcharge_ready.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1318.5, 1568.0], 0.045, 3.2),
            gen_chord(0.75, [523.2, 784.0, 1046.5, 1568.0], 2.6),
        ),
    )
    save_wav(
        "overcharge_warrior_slam.wav",
        mix(
            gen_sweep(0.62, 185.0, 46.0, 4.2, 0.72),
            gen_chord(0.72, [196.0, 293.7, 392.0, 587.3], 2.8),
        ),
    )
    save_wav(
        "overcharge_mage_barrage.wav",
        mix(
            gen_arpeggio([659.2, 880.0, 1174.7, 1568.0, 1975.5], 0.052, 3.4),
            gen_sweep(0.55, 960.0, 220.0, 3.8, 0.36),
        ),
    )
    save_wav(
        "overcharge_assassin_tempest.wav",
        mix(
            gen_sweep(0.46, 1520.0, 340.0, 4.6, 0.42, 0.25),
            gen_arpeggio([880.0, 1046.5, 1318.5, 1760.0], 0.042, 4.0),
        ),
    )
    save_wav(
        "overcharge_hunter_volley.wav",
        mix(
            gen_arpeggio([784.0, 987.8, 1174.7, 1568.0, 1975.5], 0.036, 4.2),
            gen_sweep(0.42, 640.0, 1320.0, 3.8, 0.22),
        ),
    )
    save_wav(
        "train_station_bell.wav",
        mix(
            gen_arpeggio([987.8, 1318.5, 987.8, 1318.5], 0.11, 2.8),
            gen_chord(0.88, [493.9, 987.8, 1480.0], 2.2),
        ),
    )
    # Round 43: Adriatic Sea-Pilot & Moving Spirit Express Train SFX (131 WAV Milestone!)
    save_wav(
        "train_whistle.wav",
        mix(
            gen_chord(0.86, [440.0, 554.4, 659.2, 880.0], 1.75),
            gen_sweep(0.82, 430.0, 446.0, 1.9, 0.22),
        ),
    )
    save_wav(
        "train_chug_arrive.wav",
        mix(
            gen_arpeggio([165.0, 220.0, 165.0, 220.0, 261.6], 0.085, 4.6),
            gen_sweep(0.68, 420.0, 110.0, 3.2, 0.42),
        ),
    )
    save_wav(
        "spirit_ticket_claim.wav",
        mix(
            gen_arpeggio([659.2, 784.0, 987.8, 1318.5, 1568.0, 1975.5], 0.048, 3.2),
            gen_chord(0.78, [392.0, 587.3, 784.0, 1174.7], 2.5),
        ),
    )
    save_wav(
        "seaplane_prop_rev.wav",
        mix(
            gen_sweep(0.72, 115.0, 340.0, 2.4, 0.58),
            gen_chord(0.65, [146.8, 220.0, 293.7], 3.1),
        ),
    )
    save_wav(
        "sky_ace_boost.wav",
        mix(
            gen_sweep(0.54, 340.0, 1520.0, 2.9, 0.36),
            gen_arpeggio([587.3, 880.0, 1174.7, 1760.0], 0.046, 3.8),
        ),
    )
    # Round 44: Ponyo Sea-Bubble, Coastal Boathouse & Tidal Treasure Drift SFX (136 WAV Milestone!)
    save_wav(
        "tidal_chest_washup.wav",
        mix(
            gen_sweep(0.84, 180.0, 620.0, 2.2, 0.38, 0.32),
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1318.5], 0.064, 3.0),
        ),
    )
    save_wav(
        "tidal_treasure_open.wav",
        mix(
            gen_arpeggio([587.3, 784.0, 987.8, 1174.7, 1568.0, 2093.0], 0.044, 2.9),
            gen_chord(0.82, [392.0, 587.3, 784.0, 1174.7], 2.4),
        ),
    )
    save_wav(
        "harbor_bell_chime.wav",
        mix(
            gen_arpeggio([880.0, 1174.7, 880.0], 0.14, 2.6),
            gen_chord(0.92, [440.0, 880.0, 1318.5], 2.1),
        ),
    )
    save_wav(
        "sea_bubble_pop.wav",
        mix(
            gen_sweep(0.22, 420.0, 1280.0, 6.2, 0.42),
            gen_arpeggio([987.8, 1318.5, 1760.0], 0.032, 6.8),
        ),
    )
    save_wav(
        "sailor_whistle_cheer.wav",
        mix(
            gen_sweep(0.46, 1180.0, 1760.0, 2.8, 0.32),
            gen_arpeggio([784.0, 987.8, 1174.7, 1568.0], 0.055, 3.4),
        ),
    )
    # Round 45: Arrietty Tiny-Garden, Whisper Clockwork Antique Shop & Sunflower Windmill SFX (141 WAV Milestone!)
    save_wav(
        "antique_clock_chime.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 523.2, 1046.5], 0.145, 2.2),
            gen_chord(1.05, [261.6, 523.2, 784.0, 1046.5], 1.85),
        ),
    )
    save_wav(
        "clockwork_gears_spin.wav",
        mix(
            gen_arpeggio([880.0, 1174.7, 987.8, 1318.5, 1174.7, 1568.0], 0.042, 4.8),
            gen_sweep(0.48, 320.0, 940.0, 3.6, 0.24),
        ),
    )
    save_wav(
        "sunflower_pollen_gust.wav",
        mix(
            gen_sweep(0.76, 260.0, 1180.0, 2.3, 0.34, 0.28),
            gen_arpeggio([587.3, 740.0, 880.0, 1174.7, 1480.0], 0.058, 3.1),
        ),
    )
    save_wav(
        "garden_harp_sparkle.wav",
        mix(
            gen_arpeggio([659.2, 784.0, 987.8, 1318.5, 1568.0, 1975.5, 2349.3], 0.046, 3.4),
            gen_chord(0.76, [329.6, 659.2, 987.8, 1318.5], 2.6),
        ),
    )
    save_wav(
        "borrower_pin_glint.wav",
        mix(
            gen_arpeggio([1318.5, 1760.0, 2093.0], 0.036, 5.4),
            gen_sweep(0.28, 920.0, 1960.0, 5.2, 0.26),
        ),
    )

    # Round 46: Kaguya Bamboo Moon-Shrine & Baron Starlight Hot-Air Balloon SFX (146 WAV Milestone!)
    save_wav(
        "bamboo_flute_chime.wav",
        mix(
            gen_arpeggio([587.3, 659.2, 880.0, 1174.7, 1318.5], 0.13, 2.4),
            gen_chord(1.15, [293.7, 440.0, 587.3, 880.0], 2.0),
        ),
    )
    save_wav(
        "balloon_burner_whoosh.wav",
        mix(
            gen_sweep(0.78, 120.0, 290.0, 2.2, noise=0.76),
            gen_sweep(0.68, 220.0, 440.0, 3.0, noise=0.38),
        ),
    )
    save_wav(
        "moon_parcel_drop.wav",
        mix(
            gen_arpeggio([1568.0, 1318.5, 1046.5, 880.0, 1174.7], 0.085, 3.6),
            gen_sweep(0.65, 1480.0, 520.0, 3.2, 0.30),
        ),
    )
    save_wav(
        "lunar_gravity_float.wav",
        mix(
            gen_arpeggio([659.2, 880.0, 1174.7, 1568.0], 0.075, 3.0),
            gen_sweep(0.55, 420.0, 1240.0, 2.6, 0.32),
        ),
    )
    save_wav(
        "baron_cane_chime.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 1046.5, 1568.0], 0.068, 3.8),
            gen_chord(0.75, [523.2, 784.0, 1046.5], 2.6),
        ),
    )

    # Round 47: When Marnie Was There & The Wind Rises Pack SFX (151 WAV Milestone!)
    save_wav(
        "marsh_tide_bell.wav",
        mix(
            gen_arpeggio([440.0, 523.2, 659.2, 880.0, 1318.5], 0.115, 2.3),
            gen_chord(1.10, [220.0, 329.6, 440.0, 659.2], 1.9),
        ),
    )
    save_wav(
        "marsh_mist_cloak.wav",
        mix(
            gen_sweep(0.68, 280.0, 620.0, 2.4, 0.52),
            gen_arpeggio([523.2, 659.2, 784.0, 987.8], 0.072, 2.8),
        ),
    )
    save_wav(
        "paper_plane_launch.wav",
        mix(
            gen_sweep(0.56, 460.0, 1460.0, 2.8, 0.28),
            gen_arpeggio([659.2, 880.0, 1174.7, 1568.0], 0.048, 3.6),
        ),
    )
    save_wav(
        "paper_plane_relay.wav",
        mix(
            gen_arpeggio([784.0, 987.8, 1174.7, 1568.0, 1975.5], 0.055, 3.2),
            gen_chord(0.68, [392.0, 587.3, 784.0, 1174.7], 2.5),
        ),
    )
    save_wav(
        "wind_observatory_chime.wav",
        mix(
            gen_arpeggio([587.3, 784.0, 987.8, 1174.7, 1568.0], 0.095, 2.5),
            gen_chord(1.00, [293.7, 587.3, 880.0], 2.1),
        ),
    )

    # Round 48: Northern Snowy Alpine Biome & Frost Crystal Shrine SFX (156 WAV Milestone!)
    save_wav(
        "alpine_chime_shrine.wav",
        mix(
            gen_arpeggio([784.0, 987.8, 1318.5, 1568.0, 2093.0], 0.092, 2.4),
            gen_chord(1.15, [392.0, 587.3, 784.0, 1174.7], 2.0),
        ),
    )
    save_wav(
        "frost_aegis_activate.wav",
        mix(
            gen_sweep(0.62, 620.0, 1680.0, 2.8, 0.22),
            gen_arpeggio([659.2, 880.0, 1174.7, 1760.0], 0.064, 3.2),
        ),
    )
    save_wav(
        "frost_aegis_duo_link.wav",
        mix(
            gen_arpeggio([880.0, 1174.7, 1318.5, 1760.0], 0.058, 3.3),
            gen_chord(0.75, [440.0, 659.2, 987.8], 2.5),
        ),
    )
    save_wav(
        "snow_crunch_step.wav",
        mix(
            gen_sweep(0.14, 480.0, 180.0, 9.5, 0.78),
            gen_sweep(0.12, 160.0, 75.0, 10.5, 0.45),
        ),
    )
    save_wav(
        "alpine_wind_gust.wav",
        mix(
            gen_sweep(1.10, 320.0, 760.0, 1.8, 0.65),
            gen_chord(0.95, [293.7, 440.0, 659.2], 2.2),
        ),
    )
    # Round 49: Golden Dunes & Mirage Oasis Biome SFX (161 WAV Milestone!)
    save_wav(
        "desert_oasis_chime.wav",
        mix(
            gen_arpeggio([587.3, 622.3, 784.0, 880.0, 1174.7], 0.088, 2.5),
            gen_chord(1.15, [293.7, 440.0, 587.3, 880.0], 2.1),
        ),
    )
    save_wav(
        "mirage_sunburst_activate.wav",
        mix(
            gen_sweep(0.65, 480.0, 1480.0, 2.6, 0.20),
            gen_arpeggio([587.3, 740.0, 880.0, 1174.7, 1480.0], 0.058, 3.1),
        ),
    )
    save_wav(
        "mirage_duo_link.wav",
        mix(
            gen_arpeggio([740.0, 880.0, 1174.7, 1480.0], 0.062, 3.2),
            gen_chord(0.85, [370.0, 587.3, 880.0], 2.6),
        ),
    )
    save_wav(
        "desert_sand_step.wav",
        mix(
            gen_sweep(0.14, 1280.0, 420.0, 7.2, 0.72),
            gen_sweep(0.10, 2200.0, 860.0, 8.8, 0.48),
        ),
    )
    save_wav(
        "desert_wind_whisper.wav",
        mix(
            gen_sweep(1.20, 260.0, 620.0, 1.7, 0.62),
            gen_chord(1.05, [293.7, 440.0, 587.3], 2.0),
        ),
    )
    # Wave 2: 4 Crisp New Combat & Progression WAVs (165 WAV Milestone!)
    save_wav(
        "warrior_melee_cleave.wav",
        mix(
            gen_sweep(0.28, 420.0, 95.0, 4.4, 0.56),
            gen_sweep(0.18, 1380.0, 380.0, 6.2, 0.24, 0.18),
            gen_chord(0.26, [220.0, 330.0, 659.2], 5.5),
        ),
    )
    flap1 = gen_sweep(0.11, 320.0, 760.0, 5.2, 0.58)
    flap2 = [0.0] * int(0.065 * SR) + gen_sweep(0.13, 460.0, 1180.0, 4.8, 0.50)
    chirp_zip = [0.0] * int(0.03 * SR) + gen_arpeggio([784.0, 1046.5, 1318.5], 0.038, 5.4)
    save_wav("chicken_flutter_dash.wav", mix(flap1, flap2, chirp_zip))
    save_wav(
        "level_up_fanfare.wav",
        mix(
            gen_arpeggio([523.2, 659.2, 784.0, 987.8, 1046.5, 1318.5, 1568.0], 0.072, 2.2),
            gen_chord(1.18, [261.6, 523.2, 659.2, 784.0, 1174.7], 1.65),
        ),
    )
    save_wav(
        "milestone_unlock.wav",
        mix(
            gen_arpeggio([659.2, 880.0, 1174.7, 1318.5, 1760.0, 2093.0], 0.056, 2.6),
            gen_chord(0.95, [392.0, 587.3, 880.0, 1174.7], 2.0),
        ),
    )
    # Round 53: 5 Crisp 44.1 kHz Volcanic Caldera, Thermal Geyser, Magma Colossus & Dynamic Weather WAVs (170 WAV Milestone!)
    save_wav("volcanic_rumble_ambience.wav", gen_volcanic_rumble_ambience(4.0, BGM_SR), sr=BGM_SR)
    save_wav("geyser_thermal_launch.wav", gen_geyser_thermal_launch(1.15, BGM_SR), sr=BGM_SR)
    save_wav("magma_boss_slam.wav", gen_magma_boss_slam(1.10, BGM_SR), sr=BGM_SR)
    save_wav("weather_wind_shift.wav", gen_weather_wind_shift(1.45, BGM_SR), sr=BGM_SR)
    save_wav("caldera_shrine_chime.wav", gen_caldera_shrine_chime(1.40, BGM_SR), sr=BGM_SR)
    # Round 54: 5 Crisp 44.1 kHz Laputa Sky Citadel, Sky-Lift Launch, Frost/Ember Barrels & Training Dummy WAVs (175 WAV Milestone!)
    save_wav("laputa_sky_chime.wav", gen_laputa_sky_chime(1.65, BGM_SR), sr=BGM_SR)
    save_wav("sky_lift_launch.wav", gen_sky_lift_launch(1.25, BGM_SR), sr=BGM_SR)
    save_wav("frost_barrel_shatter.wav", gen_frost_barrel_shatter(1.05, BGM_SR), sr=BGM_SR)
    save_wav("ember_barrel_blast.wav", gen_ember_barrel_blast(1.12, BGM_SR), sr=BGM_SR)
    save_wav("dummy_wood_thwack.wav", gen_dummy_wood_thwack(0.48, BGM_SR), sr=BGM_SR)
    # Round 55: 5 Crisp 44.1 kHz Royal Sky Airship, Parachute Crate, Bounty Contracts & 4-Class Tactical [F] WAVs (180 WAV Milestone!)
    save_wav("airship_horn_drop.wav", gen_airship_horn_drop(1.95, BGM_SR), sr=BGM_SR)
    save_wav("parachute_crate_land.wav", gen_parachute_crate_land(1.15, BGM_SR), sr=BGM_SR)
    save_wav("bounty_accept_horn.wav", gen_bounty_accept_horn(1.35, BGM_SR), sr=BGM_SR)
    save_wav("bounty_complete_fanfare.wav", gen_bounty_complete_fanfare(1.75, BGM_SR), sr=BGM_SR)
    save_wav("class_tactical_f.wav", gen_class_tactical_f(0.62, BGM_SR), sr=BGM_SR)
    # Round 56: 5 Lively 44.1 kHz Active Chicken Counterplay & Dynamic Pony Mount Traversal WAVs (185 WAV Milestone!)
    save_wav("chicken_peck.wav", gen_chicken_peck(0.34, BGM_SR), sr=BGM_SR)
    save_wav("chicken_egg_lay.wav", gen_chicken_egg_lay(0.52, BGM_SR), sr=BGM_SR)
    save_wav("chicken_egg_burst.wav", gen_chicken_egg_burst(0.78, BGM_SR), sr=BGM_SR)
    save_wav("mount_gallop_spur.wav", gen_mount_gallop_spur(0.82, BGM_SR), sr=BGM_SR)
    save_wav("mount_saddle_vault.wav", gen_mount_saddle_vault(0.72, BGM_SR), sr=BGM_SR)
    # Round 57: 5 Studio Ghibli 44.1 kHz Sky-Cable Zipline & Ancient Spirit Vault WAVs (190 WAV Milestone!)
    save_wav("zipline_latch.wav", gen_zipline_latch(0.54, BGM_SR), sr=BGM_SR)
    save_wav("zipline_hum_ride.wav", gen_zipline_hum_ride(1.25, BGM_SR), sr=BGM_SR)
    save_wav("zipline_dismount.wav", gen_zipline_dismount(0.66, BGM_SR), sr=BGM_SR)
    save_wav("vault_key_pickup.wav", gen_vault_key_pickup(0.98, BGM_SR), sr=BGM_SR)
    save_wav("vault_unlock_chime.wav", gen_vault_unlock_chime(1.95, BGM_SR), sr=BGM_SR)
    # Round 58: 5 Studio Ghibli 44.1 kHz High-Ground Combat, Indoor Tavern & Balcony WAVs (195 WAV Milestone!)
    save_wav("high_ground_crit.wav", gen_high_ground_crit(0.68, BGM_SR), sr=BGM_SR)
    save_wav("indoor_wood_step.wav", gen_indoor_wood_step(0.24, BGM_SR), sr=BGM_SR)
    save_wav("balcony_wind_chime.wav", gen_balcony_wind_chime(1.45, BGM_SR), sr=BGM_SR)
    save_wav("upstairs_chest_sparkle.wav", gen_upstairs_chest_sparkle(1.35, BGM_SR), sr=BGM_SR)
    save_wav("tavern_hearth_ambience.wav", gen_tavern_hearth_ambience(4.0, BGM_SR), sr=BGM_SR)
    # Round 59: 5 Studio Ghibli 44.1 kHz Fishing Piers, Soot-Sprite Gold Carrier & Spirit Lantern Rune WAVs (200 WAV MILESTONE!!)
    save_wav("fishing_cast_splash.wav", gen_fishing_cast_splash(0.92, BGM_SR), sr=BGM_SR)
    save_wav("fishing_catch_fanfare.wav", gen_fishing_catch_fanfare(1.55, BGM_SR), sr=BGM_SR)
    save_wav("soot_goblin_giggle.wav", gen_soot_goblin_giggle(0.88, BGM_SR), sr=BGM_SR)
    save_wav("soot_goblin_burst.wav", gen_soot_goblin_burst(1.65, BGM_SR), sr=BGM_SR)
    save_wav("rune_spirit_lantern.wav", gen_rune_spirit_lantern(1.55, BGM_SR), sr=BGM_SR)
    # Round 60: 5 Studio Ghibli 44.1 kHz Frostpeak Glacier Wyrm, Starforged Ascension & Campfire Stew Feast WAVs (205 WAV MILESTONE!!)
    save_wav("frost_wyrm_roar.wav", gen_frost_wyrm_roar(1.85, BGM_SR), sr=BGM_SR)
    save_wav("frost_wyrm_blizzard.wav", gen_frost_wyrm_blizzard(1.60, BGM_SR), sr=BGM_SR)
    save_wav("forge_mythic_ascend.wav", gen_forge_mythic_ascend(2.10, BGM_SR), sr=BGM_SR)
    save_wav("campfire_stew_simmer.wav", gen_campfire_stew_simmer(2.20, BGM_SR), sr=BGM_SR)
    save_wav("feast_buff_chime.wav", gen_feast_buff_chime(1.45, BGM_SR), sr=BGM_SR)
    # Round 61: 5 Studio Ghibli 44.1 kHz Dune Sphinx Sun-Guardian, Konpeito Starfall & Oasis Sun-Sail WAVs (210 WAV MILESTONE!!)
    save_wav("sphinx_sand_roar.wav", gen_sphinx_sand_roar(1.95, BGM_SR), sr=BGM_SR)
    save_wav("sphinx_solar_flare.wav", gen_sphinx_solar_flare(1.70, BGM_SR), sr=BGM_SR)
    save_wav("starfall_event_chime.wav", gen_starfall_event_chime(2.15, BGM_SR), sr=BGM_SR)
    save_wav("starfall_crystal_harvest.wav", gen_starfall_crystal_harvest(1.25, BGM_SR), sr=BGM_SR)
    save_wav("sun_sail_launch.wav", gen_sun_sail_launch(1.45, BGM_SR), sr=BGM_SR)
    # Round 62: 5 Studio Ghibli 44.1 kHz Duo Spirit Resonance, Autumn Clocktower, Koriko Sea-Breeze & Starforged Impact WAVs (215 WAV MILESTONE!!)
    save_wav("duo_synergy_link.wav", gen_duo_synergy_link(1.45, BGM_SR), sr=BGM_SR)
    save_wav("duo_synergy_burst.wav", gen_duo_synergy_burst(1.85, BGM_SR), sr=BGM_SR)
    save_wav("clocktower_chime.wav", gen_clocktower_chime(2.45, BGM_SR), sr=BGM_SR)
    save_wav("koriko_sea_breeze.wav", gen_koriko_sea_breeze(1.95, BGM_SR), sr=BGM_SR)
    save_wav("starforged_hit_ring.wav", gen_starforged_hit_ring(0.68, BGM_SR), sr=BGM_SR)
    # Round 63: 5 Studio Ghibli 44.1 kHz Sakura Moon-Festival & Spirit Night-Market WAVs (220 WAV MILESTONE!!)
    save_wav("night_market_bell.wav", gen_night_market_bell(1.45, BGM_SR), sr=BGM_SR)
    save_wav("festival_dango_heal.wav", gen_festival_dango_heal(1.55, BGM_SR), sr=BGM_SR)
    save_wav("sky_lantern_release.wav", gen_sky_lantern_release(2.15, BGM_SR), sr=BGM_SR)
    save_wav("champion_streak_chime.wav", gen_champion_streak_chime(1.95, BGM_SR), sr=BGM_SR)
    save_wav("festival_taiko_flourish.wav", gen_festival_taiko_flourish(1.15, BGM_SR), sr=BGM_SR)
    # Round 64: 5 Studio Ghibli 44.1 kHz Aerial Sky-Glider Rings, Wishing Well & Sky-Drop Ambush WAVs (225 WAV MILESTONE!!)
    save_wav("sky_ring_chime.wav", gen_sky_ring_chime(1.35, BGM_SR), sr=BGM_SR)
    save_wav("sky_course_fanfare.wav", gen_sky_course_fanfare(1.95, BGM_SR), sr=BGM_SR)
    save_wav("wishing_well_toss.wav", gen_wishing_well_toss(1.35, BGM_SR), sr=BGM_SR)
    save_wav("wishing_well_blessing.wav", gen_wishing_well_blessing(1.85, BGM_SR), sr=BGM_SR)
    save_wav("sky_ambush_strike.wav", gen_sky_ambush_strike(0.85, BGM_SR), sr=BGM_SR)
    # Round 65: 5 Studio Ghibli 44.1 kHz Tactile Combat, Movement & Duo Rescue WAVs (230 WAV MILESTONE!!)
    save_wav("armor_break_shatter.wav", gen_armor_break_shatter(0.92, BGM_SR), sr=BGM_SR)
    save_wav("chicken_knockdown_pop.wav", gen_chicken_knockdown_pop(0.78, BGM_SR), sr=BGM_SR)
    save_wav("heavy_landing_thud.wav", gen_heavy_landing_thud(0.46, BGM_SR), sr=BGM_SR)
    save_wav("camera_shoulder_whoosh.wav", gen_camera_shoulder_whoosh(0.14, BGM_SR), sr=BGM_SR)
    save_wav("duo_auto_rescue_chime.wav", gen_duo_auto_rescue_chime(1.45, BGM_SR), sr=BGM_SR)
    # Round 66: 5 Studio Ghibli 44.1 kHz Elemental Reaction, Wind-Step Dodge, Forge Siege/Stoke & Spirit Forest WAVs (235 WAV MILESTONE!!)
    save_wav("elemental_reaction_burst.wav", gen_elemental_reaction_burst(0.52, BGM_SR), sr=BGM_SR)
    save_wav("perfect_dodge_chime.wav", gen_perfect_dodge_chime(0.34, BGM_SR), sr=BGM_SR)
    save_wav("forge_threat_alarm.wav", gen_forge_threat_alarm(0.58, BGM_SR), sr=BGM_SR)
    save_wav("forge_stoke_bellows.wav", gen_forge_stoke_bellows(0.38, BGM_SR), sr=BGM_SR)
    save_wav("ambient_spirit_forest.wav", gen_ambient_spirit_forest(4.0, BGM_SR), sr=BGM_SR)
    # Round 67: 5 Studio Ghibli 44.1 kHz Auto-Pickup, Area Disenchant, Final Showdown, Chicken Clutch & Water Footstep WAVs (240 WAV MILESTONE!!)
    save_wav("auto_pickup_chime.wav", gen_auto_pickup_chime(0.19, BGM_SR), sr=BGM_SR)
    save_wav("area_disenchant_sweep.wav", gen_area_disenchant_sweep(0.42, BGM_SR), sr=BGM_SR)
    save_wav("final_showdown_fanfare.wav", gen_final_showdown_fanfare(0.88, BGM_SR), sr=BGM_SR)
    save_wav("chicken_clutch_heartbeat.wav", gen_chicken_clutch_heartbeat(0.36, BGM_SR), sr=BGM_SR)
    save_wav("footstep_water.wav", gen_footstep_water(0.24, BGM_SR), sr=BGM_SR)
    # Round 68: 5 Studio Ghibli 44.1 kHz Boss Enrage, Spectator Cheer, Map Ping Clear, Class Mastery & Duo Revive WAVs (245 WAV MILESTONE!!)
    save_wav("boss_phase2_enrage.wav", gen_boss_phase2_enrage(0.72, BGM_SR), sr=BGM_SR)
    save_wav("spectator_cheer_chime.wav", gen_spectator_cheer_chime(0.36, BGM_SR), sr=BGM_SR)
    save_wav("map_ping_clear.wav", gen_map_ping_clear(0.18, BGM_SR), sr=BGM_SR)
    save_wav("class_mastery_proc.wav", gen_class_mastery_proc(0.32, BGM_SR), sr=BGM_SR)
    save_wav("duo_revive_in_progress.wav", gen_duo_revive_in_progress(0.56, BGM_SR), sr=BGM_SR)
    # Round 69: 5 Studio Ghibli 44.1 kHz Sky-Drop, Practice Sandbox, Weather Synergy & Duel Match Point WAVs (250 WAV MILESTONE!!)
    save_wav("sky_drop_deploy.wav", gen_sky_drop_deploy(0.62, BGM_SR), sr=BGM_SR)
    save_wav("sandbox_class_swap.wav", gen_sandbox_class_swap(0.32, BGM_SR), sr=BGM_SR)
    save_wav("sandbox_power_refill.wav", gen_sandbox_power_refill(0.38, BGM_SR), sr=BGM_SR)
    save_wav("weather_synergy_chime.wav", gen_weather_synergy_chime(0.44, BGM_SR), sr=BGM_SR)
    save_wav("duel_match_point_horn.wav", gen_duel_match_point_horn(0.68, BGM_SR), sr=BGM_SR)
    # Round 70: 5 Studio Ghibli 44.1 kHz Mount Combat, 6-Biome Discovery & LAN Ready WAVs (255 WAV MILESTONE!!)
    save_wav("mount_hoof_kick.wav", gen_mount_hoof_kick(0.34, BGM_SR), sr=BGM_SR)
    save_wav("mount_road_gallop_chime.wav", gen_mount_road_gallop_chime(0.26, BGM_SR), sr=BGM_SR)
    save_wav("biome_discovery_fanfare.wav", gen_biome_discovery_fanfare(0.64, BGM_SR), sr=BGM_SR)
    save_wav("lan_ready_chime.wav", gen_lan_ready_chime(0.28, BGM_SR), sr=BGM_SR)
    save_wav("mount_vault_empowered.wav", gen_mount_vault_empowered(0.36, BGM_SR), sr=BGM_SR)
    # Round 71: 5 Studio Ghibli 44.1 kHz Wind-Slide, Build Harmony & Forge Ember-Rush WAVs (260 WAV MILESTONE!!)
    save_wav("tactical_slide_whoosh.wav", gen_tactical_slide_whoosh(0.42, BGM_SR), sr=BGM_SR)
    save_wav("slide_jump_vault.wav", gen_slide_jump_vault(0.34, BGM_SR), sr=BGM_SR)
    save_wav("build_harmony_activate.wav", gen_build_harmony_activate(0.72, BGM_SR), sr=BGM_SR)
    save_wav("forge_ember_rush.wav", gen_forge_ember_rush(0.58, BGM_SR), sr=BGM_SR)
    save_wav("harmony_leech_chime.wav", gen_harmony_leech_chime(0.32, BGM_SR), sr=BGM_SR)
    # Round 72: 5 Studio Ghibli 44.1 kHz Storm Forecast, Shield-Crack, Storm-Runner & Forge Hotkey WAVs (265 WAV MILESTONE!!)
    save_wav("storm_forecast_scan.wav", gen_storm_forecast_scan(0.72, BGM_SR), sr=BGM_SR)
    save_wav("player_shield_crack.wav", gen_player_shield_crack(0.42, BGM_SR), sr=BGM_SR)
    save_wav("storm_runner_surge.wav", gen_storm_runner_surge(0.44, BGM_SR), sr=BGM_SR)
    save_wav("forge_quick_hotkey.wav", gen_forge_quick_hotkey(0.26, BGM_SR), sr=BGM_SR)
    save_wav("forecast_zone_lock.wav", gen_forecast_zone_lock(0.48, BGM_SR), sr=BGM_SR)
    # Round 73: 5 Studio Ghibli 44.1 kHz AAA 2-Story House Overhaul WAVs (270 WAV MILESTONE!!)
    save_wav("balcony_wind_leap.wav", gen_balcony_wind_leap(0.68, BGM_SR), sr=BGM_SR)
    save_wav("upper_chest_jackpot.wav", gen_upper_chest_jackpot(0.84, BGM_SR), sr=BGM_SR)
    save_wav("high_ground_overwatch_lock.wav", gen_high_ground_overwatch_lock(0.34, BGM_SR), sr=BGM_SR)
    save_wav("exterior_stair_ascend.wav", gen_exterior_stair_ascend(0.30, BGM_SR), sr=BGM_SR)
    save_wav("townhouse_plaza_bell.wav", gen_townhouse_plaza_bell(0.52, BGM_SR), sr=BGM_SR)
    # Round 74: 5 Studio Ghibli 44.1 kHz P0 Hotfix, Cozy Tour, Chicken Clutch & Final Collapse WAVs (275 WAV MILESTONE!!)
    save_wav("chicken_clutch_shave_chime.wav", gen_chicken_clutch_shave_chime(0.42, BGM_SR), sr=BGM_SR)
    save_wav("weapon_inspect_flourish.wav", gen_weapon_inspect_flourish(0.48, BGM_SR), sr=BGM_SR)
    save_wav("sandbox_tool_click.wav", gen_sandbox_tool_click(0.28, BGM_SR), sr=BGM_SR)
    save_wav("ally_forge_stoke_sync.wav", gen_ally_forge_stoke_sync(0.56, BGM_SR), sr=BGM_SR)
    save_wav("blitz_final_collapse_horn.wav", gen_blitz_final_collapse_horn(0.88, BGM_SR), sr=BGM_SR)
    # Round 75: 5 Studio Ghibli 44.1 kHz Combat Balance 3.0, Crouch Cover & Mount Absorb WAVs (280 WAV MILESTONE!!)
    save_wav("crouch_cloth_rustle.wav", gen_crouch_cloth_rustle(0.26, BGM_SR), sr=BGM_SR)
    save_wav("empowered_strike_ready.wav", gen_empowered_strike_ready(0.40, BGM_SR), sr=BGM_SR)
    save_wav("empowered_strike_impact.wav", gen_empowered_strike_impact(0.46, BGM_SR), sr=BGM_SR)
    save_wav("mount_armor_shrug.wav", gen_mount_armor_shrug(0.38, BGM_SR), sr=BGM_SR)
    save_wav("balcony_leap_charge_hum.wav", gen_balcony_leap_charge_hum(0.52, BGM_SR), sr=BGM_SR)
    # Round 76: Single-Tray HUD, Smart Ping Wheel, 2-Tab Forge, 3-Preset Map & 5-Step Onboarding (+5 WAVs -> 285/285!)
    save_wav("onboarding_step_complete.wav", gen_onboarding_step_complete(0.56, BGM_SR), sr=BGM_SR)
    save_wav("ping_wheel_slice_tick.wav", gen_ping_wheel_slice_tick(0.18, BGM_SR), sr=BGM_SR)
    save_wav("ping_need_heal_chime.wav", gen_ping_need_heal_chime(0.48, BGM_SR), sr=BGM_SR)
    save_wav("forge_tab_flip.wav", gen_forge_tab_flip(0.24, BGM_SR), sr=BGM_SR)
    save_wav("map_preset_switch.wav", gen_map_preset_switch(0.28, BGM_SR), sr=BGM_SR)
    # Round 77: LAN 2P Parity, Competitive 1v1 Duel Bo3 & Behavioral Bot AI (+5 WAVs -> 290/290!)
    save_wav("duel_round_countdown_beep.wav", gen_duel_round_countdown_beep(0.28, BGM_SR), sr=BGM_SR)
    save_wav("duel_round_go_gong.wav", gen_duel_round_go_gong(0.95, BGM_SR), sr=BGM_SR)
    save_wav("lan_peer_ready_chime.wav", gen_lan_peer_ready_chime(0.42, BGM_SR), sr=BGM_SR)
    save_wav("bot_smoke_veil_vanish.wav", gen_bot_smoke_veil_vanish(0.52, BGM_SR), sr=BGM_SR)
    save_wav("spectator_ping_whisper.wav", gen_spectator_ping_whisper(0.36, BGM_SR), sr=BGM_SR)
    # Round 78: Living 6-Biome Soundscape & Spatial Loops (295/295 WAV Milestone!)
    bl_tf, br_tf = spatialize_orchestral_stereo(gen_bgm_ghibli_twilight_forest(), sr=BGM_SR, spread_ms=12.5, hall_ms=32.0, width=0.58)
    save_wav_stereo("bgm_ghibli_twilight_forest.wav", bl_tf, br_tf, sr=BGM_SR)
    bl_da, br_da = spatialize_orchestral_stereo(gen_bgm_ghibli_desert_autumn(), sr=BGM_SR, spread_ms=11.5, hall_ms=28.0, width=0.54)
    save_wav_stereo("bgm_ghibli_desert_autumn.wav", bl_da, br_da, sr=BGM_SR)
    save_wav("ambient_autumn_rustle.wav", gen_ambient_autumn_rustle(3.5, BGM_SR), sr=BGM_SR)
    save_wav("glider_wind_loop.wav", gen_glider_wind_loop(3.2, BGM_SR), sr=BGM_SR)
    save_wav("zipline_pulley_loop.wav", gen_zipline_pulley_loop(2.4, BGM_SR), sr=BGM_SR)
    # Round 79: Match Pacing, Phase Event Director, Shard Sinks & World Boss PvPvE (300 / 300 WAV Studio Milestone!)
    save_wav("boss_core_weakpoint_crit.wav", gen_boss_core_weakpoint_crit(0.48, BGM_SR), sr=BGM_SR)
    save_wav("crystal_quake_telegraph_charge.wav", gen_crystal_quake_telegraph_charge(0.98, BGM_SR), sr=BGM_SR)
    save_wav("field_anvil_deploy_clang.wav", gen_field_anvil_deploy_clang(0.58, BGM_SR), sr=BGM_SR)
    save_wav("storm_ward_elixir_shimmer.wav", gen_storm_ward_elixir_shimmer(0.62, BGM_SR), sr=BGM_SR)
    save_wav("event_director_phase_fanfare.wav", gen_event_director_phase_fanfare(0.92, BGM_SR), sr=BGM_SR)
    # Round 80: Long-Term Meta Retention 2.0 & Full Accessibility Suite (+5 WAVs -> 305 / 305 WAV Milestone!)
    save_wav("pantheon_title_fanfare.wav", gen_pantheon_title_fanfare(1.45, BGM_SR), sr=BGM_SR)
    save_wav("mastery_tier_ascend.wav", gen_mastery_tier_ascend(1.05, BGM_SR), sr=BGM_SR)
    save_wav("contract_slot_complete.wav", gen_contract_slot_complete(0.72, BGM_SR), sr=BGM_SR)
    save_wav("keybind_rebind_confirm.wav", gen_keybind_rebind_confirm(0.32, BGM_SR), sr=BGM_SR)
    save_wav("accessibility_palette_chime.wav", gen_accessibility_palette_chime(0.46, BGM_SR), sr=BGM_SR)
    # Round 81: P0 Combat, BossCore & Endgame Sinks (+5 WAVs -> 310 / 310 WAV Milestone!)
    save_wav("boss_core_shatter_burst.wav", gen_boss_core_shatter_burst(0.68, BGM_SR), sr=BGM_SR)
    save_wav("crouch_cover_ricochet.wav", gen_crouch_cover_ricochet(0.30, BGM_SR), sr=BGM_SR)
    save_wav("scroll_ascension_empower.wav", gen_scroll_ascension_empower(0.88, BGM_SR), sr=BGM_SR)
    save_wav("rune_overclock_hum.wav", gen_rune_overclock_hum(0.76, BGM_SR), sr=BGM_SR)
    save_wav("mount_shield_absorb.wav", gen_mount_shield_absorb(0.42, BGM_SR), sr=BGM_SR)
    # Round 82: LAN 2P Authority Parity, Duel Mouse Unlock & Enemy Duo Sync (+5 WAVs -> 315 / 315 WAV Milestone!)
    save_wav("lan_anvil_sync_ring.wav", gen_lan_anvil_sync_ring(0.56, BGM_SR), sr=BGM_SR)
    save_wav("duel_loadout_swap_click.wav", gen_duel_loadout_swap_click(0.32, BGM_SR), sr=BGM_SR)
    save_wav("duel_round_reset_gong.wav", gen_duel_round_reset_gong(1.10, BGM_SR), sr=BGM_SR)
    save_wav("duo_squad_regroup_horn.wav", gen_duo_squad_regroup_horn(0.86, BGM_SR), sr=BGM_SR)
    save_wav("storm_ward_cap_pulse.wav", gen_storm_ward_cap_pulse(0.62, BGM_SR), sr=BGM_SR)
    run_core_foley_upgrades()
    print(f"Generated 315 SFX, Ambient & 44.1kHz Ghibli BGM WAV files in {OUT_DIR}")


# ---------------------------------------------------------------------------
# ROUND 53 44.1 kHz VOLCANIC CALDERA & DYNAMIC WEATHER SYNTHESIZERS
# ---------------------------------------------------------------------------
def _one_pole_lp(sig, alpha):
    """Fast deterministic 1-pole low-pass filter on a 1D numpy float64 array."""
    out = np.empty_like(sig)
    y = 0.0
    a = float(alpha)
    for i in range(sig.shape[0]):
        y += a * (float(sig[i]) - y)
        out[i] = y
    return out


def gen_volcanic_rumble_ambience(dur=4.0, sr=BGM_SR):
    """4.0s seamless 44.1 kHz loop: warm deep geothermal caldera rumble + distant ember crackles."""
    n = int(round(dur * sr))
    ov = int(round(0.45 * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Exact integer-cycle geothermal drone & warm harmonic resonance (phase-locked at t=0 and t=dur!)
    swell = (
        0.62
        + 0.24 * np.sin(math.tau * 1.0 * t / dur)
        + 0.14 * np.sin(math.tau * 2.0 * t / dur + 1.1)
    )
    drone = (
        0.44 * np.sin(math.tau * 42.0 * t)
        + 0.30 * np.sin(math.tau * 63.0 * t + 0.4)
        + 0.20 * np.sin(math.tau * 84.0 * t + 1.2)
        + 0.10 * np.sin(math.tau * 126.0 * t + 2.1)
    ) * swell

    # Deep geothermal steam/rumble filtered noise with crossfade overlap for zero loop seam
    rng = np.random.default_rng(20265301)
    white = rng.uniform(-1.0, 1.0, n + ov)
    lp1 = _one_pole_lp(white, 0.018)
    lp2 = _one_pole_lp(lp1, 0.014)
    rumble = lp2[:n].copy()
    fade = np.linspace(0.0, 1.0, ov, dtype=np.float64)
    rumble[:ov] = rumble[:ov] * fade + lp2[n:n + ov] * (1.0 - fade)
    rumble *= (1.35 + 0.45 * swell) * 3.8

    # Distant warm ember crackles & soft geothermal sparks cleanly inside loop interior
    crackles = np.zeros(n, dtype=np.float64)
    pop_times = [0.28, 0.61, 0.94, 1.38, 1.72, 2.05, 2.49, 2.86, 3.19, 3.58]
    for idx, pt in enumerate(pop_times):
        p0 = int(round(pt * sr))
        plen = int(round(0.042 * sr))
        if p0 + plen >= n:
            continue
        tp = np.arange(plen, dtype=np.float64) / float(sr)
        p_noise = rng.uniform(-1.0, 1.0, plen)
        p_hp = p_noise - _one_pole_lp(p_noise, 0.18)
        spark_f = 1950.0 + (idx % 4) * 380.0
        pop_env = np.minimum(1.0, tp / 0.0015) * np.exp(-95.0 * tp)
        amp = 0.22 if (idx % 3 == 0) else 0.14
        crackles[p0:p0 + plen] += (p_hp * 0.72 + 0.28 * np.sin(math.tau * spark_f * tp)) * pop_env * amp

    out = drone * 0.56 + rumble * 0.52 + crackles
    out -= float(np.mean(out))
    return out


def gen_geyser_thermal_launch(dur=1.15, sr=BGM_SR):
    """44.1 kHz whooshing steam geyser jet + rising golden wind chime."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)

    # Punchy geothermal pressure thump + rising steam jet sweep
    thump_phase = math.tau * (155.0 * t - 46.0 * (t * t) / max(0.01, dur))
    thump = np.sin(thump_phase) * np.minimum(1.0, t / 0.008) * np.exp(-6.5 * t) * 0.52

    rng = np.random.default_rng(20265302)
    white = rng.uniform(-1.0, 1.0, n)
    low_steam = _one_pole_lp(white, 0.055)
    high_steam = white - _one_pole_lp(white, 0.16)
    jet_env = np.minimum(1.0, t / 0.045) * np.exp(-2.8 * np.maximum(0.0, t - 0.08))
    whoosh = (low_steam * (1.25 - 0.55 * p) * 2.2 + high_steam * (0.20 + 0.65 * p) * 0.55) * jet_env

    # Rising resonant updraft whistle
    up_phase = math.tau * (240.0 * t + 560.0 * (t * t) / max(0.01, dur))
    up_whistle = np.sin(up_phase) * np.minimum(1.0, t / 0.05) * np.exp(-3.4 * t) * 0.26

    # Rising golden wind chime arpeggio
    chime = np.zeros(n, dtype=np.float64)
    chime_notes = [587.33, 783.99, 987.77, 1174.66, 1567.98, 2093.00]
    for idx, freq in enumerate(chime_notes):
        s0 = int(round((0.06 + idx * 0.075) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.006) * np.exp(-5.4 * tc)
        bell = (
            0.70 * np.sin(math.tau * freq * tc)
            + 0.22 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-6.5 * tc)
            + 0.08 * np.sin(math.tau * freq * 2.756 * tc) * np.exp(-10.0 * tc)
        )
        chime[s0:] += bell * env * (0.22 + 0.02 * idx)

    out = thump + whoosh * 0.65 + up_whistle + chime * 0.72
    out -= float(np.mean(out))
    return out


def gen_magma_boss_slam(dur=1.10, sr=BGM_SR):
    """44.1 kHz heavy resonant basalt impact + molten crackle boom."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Massive sub-bass basalt slam drop (138 Hz -> 34 Hz)
    drop_phase = math.tau * (34.0 * t + (104.0 / 9.0) * (1.0 - np.exp(-9.0 * t)))
    sub_boom = np.sin(drop_phase) * np.minimum(1.0, t / 0.005) * np.exp(-3.1 * t) * 0.85

    # Heavy resonant stone/basalt body chord
    stone_chord = (
        0.46 * np.sin(math.tau * 65.41 * t)
        + 0.34 * np.sin(math.tau * 98.00 * t)
        + 0.22 * np.sin(math.tau * 130.81 * t)
        + 0.14 * np.sin(math.tau * 185.00 * t) * np.exp(-6.5 * t)
    ) * np.minimum(1.0, t / 0.006) * np.exp(-3.8 * t) * 0.56

    # Basalt fracture crunch + molten lava sizzle boom
    rng = np.random.default_rng(20265303)
    white = rng.uniform(-1.0, 1.0, n)
    crunch_lp = _one_pole_lp(white, 0.14) - _one_pole_lp(white, 0.022)
    crunch = crunch_lp * np.minimum(1.0, t / 0.004) * np.exp(-7.5 * t) * 2.4

    sizzle_hp = white - _one_pole_lp(white, 0.22)
    molten_tail = sizzle_hp * np.minimum(1.0, np.maximum(0.0, t - 0.04) / 0.05) * np.exp(-3.4 * t) * 0.28

    # Molten ember crackle bursts in decay tail
    pops = np.zeros(n, dtype=np.float64)
    for idx, pt in enumerate([0.09, 0.17, 0.26, 0.37, 0.51, 0.68, 0.84]):
        p0 = int(round(pt * sr))
        plen = int(round(0.036 * sr))
        if p0 + plen >= n:
            continue
        tp = np.arange(plen, dtype=np.float64) / float(sr)
        pn = rng.uniform(-1.0, 1.0, plen)
        pops[p0:p0 + plen] += (pn - _one_pole_lp(pn, 0.20)) * np.exp(-88.0 * tp) * (0.34 * math.exp(-1.5 * pt))

    out = np.tanh((sub_boom + stone_chord + crunch + molten_tail + pops) * 1.25)
    out -= float(np.mean(out))
    return out


def gen_weather_wind_shift(dur=1.45, sr=BGM_SR):
    """44.1 kHz sweeping ethereal Ghibli wind-chime breeze transition."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Smooth sweeping Ghibli breeze swell
    rng = np.random.default_rng(20265304)
    white = rng.uniform(-1.0, 1.0, n)
    breeze_lp = _one_pole_lp(_one_pole_lp(white, 0.055), 0.042)
    breeze_air = _one_pole_lp(white, 0.16) - breeze_lp
    breeze_env = np.sin(math.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.35
    breeze = (breeze_lp * 2.6 + breeze_air * 0.72) * breeze_env

    # Soft ethereal flute-like wind harmonic sweep
    wind_tone_f = 329.63 + 110.0 * np.sin(math.pi * np.clip(t / dur, 0.0, 1.0))
    wind_phase = np.cumsum(math.tau * wind_tone_f / float(sr))
    wind_tone = (0.65 * np.sin(wind_phase) + 0.35 * np.sin(1.5 * wind_phase)) * breeze_env * 0.14

    # Delicate Studio Ghibli furin wind-chime / celesta cascade
    chimes = np.zeros(n, dtype=np.float64)
    notes = [659.25, 783.99, 987.77, 1318.51, 1567.98, 1975.53]
    for idx, freq in enumerate(notes):
        s0 = int(round((0.10 + idx * 0.115) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.008) * np.exp(-3.6 * tc)
        note_sig = (
            0.55 * np.sin(math.tau * freq * tc)
            + 0.45 * np.sin(math.tau * (freq * 1.0022) * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-5.5 * tc)
            + 0.09 * np.sin(math.tau * freq * 3.0 * tc) * np.exp(-9.0 * tc)
        )
        chimes[s0:] += note_sig * env * 0.20

    # Gentle dreamy tail echo
    echo = np.zeros_like(chimes)
    d1 = int(round(0.14 * sr))
    if d1 < n:
        echo[d1:] += chimes[:-d1] * 0.28

    out = breeze * 0.54 + wind_tone + (chimes + echo) * 0.75
    fade_out = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_caldera_shrine_chime(dur=1.40, sr=BGM_SR):
    """44.1 kHz warm brass hearth-bell harmonic chord (Regional Shrine #5 Caldera Ember)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Warm D-major brass hearth-bell harmonic chord with authentic metallic partials
    chord_freqs = [(293.66, 0.30), (440.00, 0.26), (587.33, 0.24), (739.99, 0.18), (880.00, 0.15)]
    bell = np.zeros(n, dtype=np.float64)
    for freq, amp in chord_freqs:
        att = np.minimum(1.0, t / 0.010)
        sig = (
            0.64 * np.sin(math.tau * freq * t) * np.exp(-2.3 * t)
            + 0.36 * np.sin(math.tau * (freq * 1.0014) * t) * np.exp(-2.4 * t)
            + 0.26 * np.sin(math.tau * freq * 2.0 * t) * np.exp(-4.6 * t)
            + 0.12 * np.sin(math.tau * freq * 2.756 * t) * np.exp(-7.8 * t)
        )
        bell += sig * att * amp

    # Warm ascending Calcifer hearth chime flourish
    arp = np.zeros(n, dtype=np.float64)
    for idx, freq in enumerate([587.33, 739.99, 880.00, 1174.66, 1479.98]):
        s0 = int(round((0.05 + idx * 0.085) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.006) * np.exp(-3.8 * tc)
        arp[s0:] += (0.76 * np.sin(math.tau * freq * tc) + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-5.5 * tc)) * env * 0.18

    # Subtle warm hearth glow breath underneath
    rng = np.random.default_rng(20265305)
    glow = _one_pole_lp(rng.uniform(-1.0, 1.0, n), 0.032) * np.minimum(1.0, t / 0.08) * np.exp(-2.6 * t) * 0.42

    out = bell * 0.78 + arp * 0.65 + glow
    fade_out = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 54 44.1 kHz LAPUTA SKY CITADEL, BARRELS & TRAINING DUMMY SYNTHESIZERS
# ---------------------------------------------------------------------------
def gen_laputa_sky_chime(dur=1.65, sr=BGM_SR):
    """44.1 kHz ethereal Studio Ghibli celesta & harp floating-castle shimmer chord."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Ethereal C-Lydian / Maj9 harp glissando shimmer
    harp = np.zeros(n, dtype=np.float64)
    harp_notes = [523.25, 659.25, 783.99, 987.77, 1174.66, 1479.98, 1567.98, 1975.53]
    for idx, freq in enumerate(harp_notes):
        s0 = int(round((0.02 + idx * 0.068) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.005) * np.exp(-2.8 * tc)
        pluck = (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-5.0 * tc)
            + 0.10 * np.sin(math.tau * freq * 3.0 * tc) * np.exp(-9.0 * tc)
        )
        harp[s0:] += pluck * env * (0.20 if idx < 5 else 0.16)

    # Warm floating-castle celesta shimmer chord with gentle unison detune
    celesta = np.zeros(n, dtype=np.float64)
    pad_freqs = [(523.25, 0.24), (783.99, 0.22), (987.77, 0.20), (1318.51, 0.16), (1567.98, 0.12)]
    for freq, amp in pad_freqs:
        att = np.minimum(1.0, t / 0.065)
        sig = (
            0.55 * np.sin(math.tau * freq * t) * np.exp(-1.75 * t)
            + 0.45 * np.sin(math.tau * (freq * 1.0018) * t) * np.exp(-1.85 * t)
            + 0.16 * np.sin(math.tau * freq * 2.756 * t) * np.exp(-6.5 * t)
        )
        celesta += sig * att * amp

    # Soft high-altitude wind shimmer + dreamy echo
    rng = np.random.default_rng(20265401)
    white = rng.uniform(-1.0, 1.0, n)
    sky_air = (_one_pole_lp(white, 0.14) - _one_pole_lp(white, 0.032)) * np.sin(math.pi * np.clip(t / dur, 0.0, 1.0)) * 0.26
    echo = np.zeros(n, dtype=np.float64)
    d1 = int(round(0.16 * sr))
    if d1 < n:
        echo[d1:] += harp[:-d1] * 0.30

    out = (harp + echo) * 0.72 + celesta * 0.68 + sky_air
    fade_out = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_sky_lift_launch(dur=1.25, sr=BGM_SR):
    """44.1 kHz ascending golden wind-elevator whoosh + harmonic chime."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)

    # Buoyant wind-elevator lift impulse (145 Hz -> 56 Hz)
    kick_phase = math.tau * (56.0 * t + (89.0 / 8.5) * (1.0 - np.exp(-8.5 * t)))
    kick = np.sin(kick_phase) * np.minimum(1.0, t / 0.006) * np.exp(-5.8 * t) * 0.56

    # Ascending filtered wind-column whoosh sweeping brighter upward
    rng = np.random.default_rng(20265402)
    white = rng.uniform(-1.0, 1.0, n)
    low_air = _one_pole_lp(white, 0.060)
    bright_air = _one_pole_lp(white, 0.26) - _one_pole_lp(white, 0.065)
    whoosh_env = np.minimum(1.0, t / 0.045) * np.exp(-2.35 * np.maximum(0.0, t - 0.10))
    whoosh = (low_air * (1.15 - 0.55 * p) * 2.1 + bright_air * (0.35 + 1.05 * p) * 1.15) * whoosh_env

    # Rising harmonic wind-elevator glide tone
    glide_f = 260.0 + 780.0 * (p ** 1.18)
    glide_ph = np.cumsum(math.tau * glide_f / float(sr))
    glide = (0.70 * np.sin(glide_ph) + 0.30 * np.sin(1.5 * glide_ph)) * np.minimum(1.0, t / 0.04) * np.exp(-2.9 * t) * 0.26

    # Sparkling golden ascending harmonic chime cascade
    chime = np.zeros(n, dtype=np.float64)
    chime_notes = [523.25, 659.25, 783.99, 1046.50, 1318.51, 1567.98, 2093.00]
    for idx, freq in enumerate(chime_notes):
        s0 = int(round((0.04 + idx * 0.065) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.005) * np.exp(-4.6 * tc)
        bell = (
            0.68 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-6.2 * tc)
            + 0.08 * np.sin(math.tau * freq * 2.756 * tc) * np.exp(-10.5 * tc)
        )
        chime[s0:] += bell * env * (0.20 + 0.015 * idx)

    out = kick + whoosh * 0.64 + glide + chime * 0.78
    fade_out = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_frost_barrel_shatter(dur=1.05, sr=BGM_SR):
    """44.1 kHz sparkling crystalline ice explosion & crackle."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Crisp barrel rupture sub-pop (168 Hz -> 52 Hz)
    pop_ph = math.tau * (52.0 * t + (116.0 / 12.0) * (1.0 - np.exp(-12.0 * t)))
    sub_pop = np.sin(pop_ph) * np.minimum(1.0, t / 0.003) * np.exp(-6.8 * t) * 0.58

    # High crystalline ice-shatter burst + frosty mist hiss
    rng = np.random.default_rng(20265403)
    white = rng.uniform(-1.0, 1.0, n)
    ice_hp = white - _one_pole_lp(white, 0.24)
    ice_mid = _one_pole_lp(white, 0.22) - _one_pole_lp(white, 0.045)
    shatter_burst = (ice_hp * 0.75 + ice_mid * 1.15) * np.minimum(1.0, t / 0.0025) * np.exp(-8.2 * t)
    frost_mist = ice_hp * np.minimum(1.0, np.maximum(0.0, t - 0.025) / 0.035) * np.exp(-3.4 * t) * 0.34

    # Sparkling crystalline ice shards & tinkle crackles
    shards = np.zeros(n, dtype=np.float64)
    shard_specs = [
        (0.006, 2093.0, 0.24), (0.018, 2637.0, 0.22), (0.034, 3136.0, 0.20),
        (0.058, 1760.0, 0.22), (0.088, 3520.0, 0.18), (0.125, 2349.3, 0.17),
        (0.168, 2960.0, 0.15), (0.215, 3951.1, 0.14), (0.275, 2489.0, 0.12),
        (0.345, 3322.4, 0.10), (0.430, 2793.8, 0.08),
    ]
    for pt, freq, amp in shard_specs:
        s0 = int(round(pt * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0018) * np.exp(-13.5 * tc)
        crystal = (
            0.56 * np.sin(math.tau * freq * tc)
            + 0.28 * np.sin(math.tau * (freq * 1.414) * tc) * np.exp(-8.0 * tc)
            + 0.16 * np.sin(math.tau * (freq * 2.18) * tc) * np.exp(-15.0 * tc)
        )
        shards[s0:] += crystal * env * amp

    # Sharp frost crackle snaps
    for idx, ct in enumerate([0.04, 0.095, 0.15, 0.23, 0.31, 0.42, 0.56]):
        p0 = int(round(ct * sr))
        plen = int(round(0.022 * sr))
        if p0 + plen >= n:
            continue
        tp = np.arange(plen, dtype=np.float64) / float(sr)
        pn = rng.uniform(-1.0, 1.0, plen)
        shards[p0:p0 + plen] += (pn - _one_pole_lp(pn, 0.28)) * np.exp(-115.0 * tp) * (0.30 * math.exp(-1.6 * ct))

    out = np.tanh((sub_pop + shatter_burst + frost_mist + shards) * 1.15)
    fade_out = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_ember_barrel_blast(dur=1.12, sr=BGM_SR):
    """44.1 kHz punchy Calcifer volcanic barrel blast + ember sizzle."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Punchy volcanic detonation drop (172 Hz -> 36 Hz)
    blast_ph = math.tau * (36.0 * t + (136.0 / 10.5) * (1.0 - np.exp(-10.5 * t)))
    sub_boom = np.sin(blast_ph) * np.minimum(1.0, t / 0.0035) * np.exp(-3.6 * t) * 0.88

    # Resonant iron-hoop & volcanic cask rupture punch
    body_punch = (
        0.52 * np.sin(math.tau * 82.41 * t)
        + 0.32 * np.sin(math.tau * 123.47 * t)
        + 0.16 * np.sin(math.tau * 246.94 * t) * np.exp(-9.0 * t)
    ) * np.minimum(1.0, t / 0.004) * np.exp(-5.2 * t) * 0.52

    # Fiery blast roar + Calcifer ember sizzle tail
    rng = np.random.default_rng(20265404)
    white = rng.uniform(-1.0, 1.0, n)
    roar = _one_pole_lp(white, 0.11) * np.minimum(1.0, t / 0.005) * np.exp(-4.6 * t) * 2.5
    sizzle_hp = white - _one_pole_lp(white, 0.22)
    sizzle = sizzle_hp * np.minimum(1.0, np.maximum(0.0, t - 0.03) / 0.04) * np.exp(-3.1 * t) * 0.38

    # Sparkling Calcifer ember crackles & sizzling pops
    embers = np.zeros(n, dtype=np.float64)
    for idx, pt in enumerate([0.06, 0.12, 0.19, 0.27, 0.36, 0.48, 0.62, 0.78]):
        p0 = int(round(pt * sr))
        plen = int(round(0.032 * sr))
        if p0 + plen >= n:
            continue
        tp = np.arange(plen, dtype=np.float64) / float(sr)
        pn = rng.uniform(-1.0, 1.0, plen)
        spark_f = 1850.0 + (idx % 4) * 420.0
        embers[p0:p0 + plen] += (
            (pn - _one_pole_lp(pn, 0.22)) * 0.70
            + 0.30 * np.sin(math.tau * spark_f * tp)
        ) * np.exp(-95.0 * tp) * (0.36 * math.exp(-1.5 * pt))

    out = np.tanh((sub_boom + body_punch + roar + sizzle + embers) * 1.28)
    fade_out = np.where(t > dur - 0.09, np.clip((dur - t) / 0.09, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_dummy_wood_thwack(dur=0.48, sr=BGM_SR):
    """44.1 kHz crisp wooden scarecrow thwack + subtle bell ding."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Crisp hollow wooden scarecrow post thwack
    wood_ph1 = math.tau * (220.0 * t + (95.0 / 32.0) * (1.0 - np.exp(-32.0 * t)))
    wood_body = (
        0.58 * np.sin(wood_ph1) * np.exp(-26.0 * t)
        + 0.34 * np.sin(math.tau * 435.0 * t) * np.exp(-34.0 * t)
        + 0.22 * np.sin(math.tau * 760.0 * t) * np.exp(-46.0 * t)
    ) * np.minimum(1.0, t / 0.0018) * 0.85

    # Short woody/straw impact slap transient
    rng = np.random.default_rng(20265405)
    white = rng.uniform(-1.0, 1.0, n)
    slap = (_one_pole_lp(white, 0.32) - _one_pole_lp(white, 0.055)) * np.minimum(1.0, t / 0.0015) * np.exp(-52.0 * t) * 1.65

    # Charming subtle training-range brass bell ding
    ding = np.zeros(n, dtype=np.float64)
    s0 = int(round(0.014 * sr))
    if s0 < n:
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        d_env = np.minimum(1.0, tc / 0.003) * np.exp(-8.2 * tc)
        ding[s0:] = (
            0.70 * np.sin(math.tau * 1318.51 * tc)
            + 0.22 * np.sin(math.tau * 2637.02 * tc) * np.exp(-11.0 * tc)
            + 0.08 * np.sin(math.tau * 3633.80 * tc) * np.exp(-16.0 * tc)
        ) * d_env * 0.34

    out = wood_body + slap + ding
    fade_out = np.where(t > dur - 0.05, np.clip((dur - t) / 0.05, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 55 44.1 kHz ROYAL AIRSHIP, PARACHUTE CRATE, BOUNTY & TACTICAL [F] SYNTHS
# ---------------------------------------------------------------------------
def _brass_horn_tone(tc, freq, dur_note, bright=1.0):
    """Rich resonant Ghibli brass horn voice with warm fifth harmonic & air bloom."""
    att = np.minimum(1.0, tc / 0.065)
    rel = np.where(tc < dur_note, 1.0, np.exp(-5.8 * np.maximum(0.0, tc - dur_note)))
    # Slight horn pitch settle at attack
    ph = math.tau * freq * (tc - 0.012 * (1.0 - np.exp(-tc / 0.045)) * 0.045)
    sig = (
        0.54 * np.sin(ph)
        + 0.34 * np.sin(ph * 1.0022)
        + 0.36 * bright * np.sin(2.0 * ph) * np.minimum(1.0, tc / 0.09)
        + 0.22 * bright * np.sin(3.0 * ph) * np.minimum(1.0, tc / 0.12)
        + 0.12 * bright * np.sin(4.0 * ph) * np.exp(-2.2 * tc)
        + 0.06 * bright * np.sin(5.0 * ph) * np.exp(-3.4 * tc)
    )
    return sig * att * rel


def gen_airship_horn_drop(dur=1.95, sr=BGM_SR):
    """44.1 kHz deep resonant brass airship foghorn + golden supply chime."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Deep majestic brass airship foghorn chord (D2 + A2 + D3 resonant low brass swell)
    horn = (
        0.46 * _brass_horn_tone(t, 73.42, 1.12, 0.85)
        + 0.34 * _brass_horn_tone(t, 110.00, 1.08, 0.92)
        + 0.28 * _brass_horn_tone(t, 146.83, 1.04, 1.00)
        + 0.16 * _brass_horn_tone(t, 220.00, 0.96, 0.80)
    )
    # Warm steam-valve breath beneath horn
    rng = np.random.default_rng(20265501)
    white = rng.uniform(-1.0, 1.0, n)
    steam = (_one_pole_lp(white, 0.065) - _one_pole_lp(white, 0.015)) * np.minimum(1.0, t / 0.08) * np.exp(-1.9 * t) * 1.35

    # Golden supply drop chime bloom entering as crate releases (t=0.45s+)
    chime = np.zeros(n, dtype=np.float64)
    chime_notes = [587.33, 739.99, 880.00, 1174.66, 1479.98, 1760.00]
    for idx, freq in enumerate(chime_notes):
        s0 = int(round((0.46 + idx * 0.095) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.007) * np.exp(-3.1 * tc)
        bell = (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-5.4 * tc)
            + 0.10 * np.sin(math.tau * freq * 2.756 * tc) * np.exp(-8.8 * tc)
        )
        chime[s0:] += bell * env * 0.24

    # Atmospheric sky echo
    echo = np.zeros(n, dtype=np.float64)
    d1 = int(round(0.19 * sr))
    if d1 < n:
        echo[d1:] += (horn[:-d1] * 0.22 + chime[:-d1] * 0.28)

    out = np.tanh((horn * 0.72 + steam * 0.35 + chime * 0.85 + echo) * 1.08)
    fade_out = np.where(t > dur - 0.15, np.clip((dur - t) / 0.15, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_parachute_crate_land(dur=1.15, sr=BGM_SR):
    """44.1 kHz crisp wooden cargo touchdown + shimmering loot chord."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Crisp heavy ground touchdown thud (132 Hz -> 42 Hz)
    thud_ph = math.tau * (42.0 * t + (90.0 / 15.0) * (1.0 - np.exp(-15.0 * t)))
    thud = np.sin(thud_ph) * np.minimum(1.0, t / 0.003) * np.exp(-8.2 * t) * 0.72

    # Hollow hardwood cargo crate clunk + brass latch click
    wood = (
        0.54 * np.sin(math.tau * 185.0 * t) * np.exp(-22.0 * t)
        + 0.34 * np.sin(math.tau * 372.0 * t) * np.exp(-29.0 * t)
        + 0.20 * np.sin(math.tau * 695.0 * t) * np.exp(-42.0 * t)
    ) * np.minimum(1.0, t / 0.002) * 0.62

    rng = np.random.default_rng(20265502)
    white = rng.uniform(-1.0, 1.0, n)
    impact_snap = (_one_pole_lp(white, 0.28) - _one_pole_lp(white, 0.045)) * np.minimum(1.0, t / 0.002) * np.exp(-38.0 * t) * 1.45
    silk_rustle = (white - _one_pole_lp(white, 0.18)) * np.minimum(1.0, np.maximum(0.0, t - 0.02) / 0.04) * np.exp(-6.5 * t) * 0.22

    # Shimmering golden loot chord bloom right after touchdown
    loot = np.zeros(n, dtype=np.float64)
    loot_notes = [523.25, 659.25, 783.99, 987.77, 1318.51, 1567.98]
    for idx, freq in enumerate(loot_notes):
        s0 = int(round((0.065 + idx * 0.052) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.005) * np.exp(-3.6 * tc)
        spark = (
            0.64 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-5.8 * tc)
            + 0.12 * np.sin(math.tau * freq * 3.0 * tc) * np.exp(-9.5 * tc)
        )
        loot[s0:] += spark * env * 0.22

    out = np.tanh((thud + wood + impact_snap + silk_rustle + loot * 0.92) * 1.12)
    fade_out = np.where(t > dur - 0.09, np.clip((dur - t) / 0.09, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_bounty_accept_horn(dur=1.35, sr=BGM_SR):
    """44.1 kHz heroic guild brass horn call (D4 -> A4 -> D5 hunting motif)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    sig = np.zeros(n, dtype=np.float64)

    # Classic noble 3-step guild horn call
    motif = [
        (0.02, 0.20, 293.66, 0.42),   # D4
        (0.20, 0.22, 440.00, 0.46),   # A4
        (0.42, 0.54, 587.33, 0.56),   # D5 heroic hold
    ]
    for start_s, ndur, freq, amp in motif:
        s0 = int(round(start_s * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        voice = _brass_horn_tone(tc, freq, ndur, 1.05) + 0.38 * _brass_horn_tone(tc, freq * 0.5, ndur, 0.72)
        sig[s0:] += voice * amp

    # Subtle guild parchment/bell accent on final note
    s_bell = int(round(0.42 * sr))
    if s_bell < n:
        tc = np.arange(n - s_bell, dtype=np.float64) / float(sr)
        sig[s_bell:] += np.sin(math.tau * 1174.66 * tc) * np.minimum(1.0, tc / 0.006) * np.exp(-4.2 * tc) * 0.16

    # Warm courtyard hall reverb tap
    out = sig.copy()
    for d_s, g in [(0.11, 0.22), (0.23, 0.12)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += sig[:-d] * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_bounty_complete_fanfare(dur=1.75, sr=BGM_SR):
    """44.1 kHz celebratory 3-note golden fanfare + radiant celesta shimmer."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    sig = np.zeros(n, dtype=np.float64)

    # Triumphant 3-note golden brass fanfare (G4 -> B4 -> D5 -> radiant G5 resolve)
    notes = [
        (0.02, 0.18, 392.00, 0.40),   # G4
        (0.21, 0.18, 493.88, 0.44),   # B4
        (0.40, 0.85, 587.33, 0.46),   # D5 + G5 chord resolve
    ]
    for start_s, ndur, freq, amp in notes:
        s0 = int(round(start_s * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        sig[s0:] += (_brass_horn_tone(tc, freq, ndur, 1.08) + 0.34 * _brass_horn_tone(tc, freq * 0.5, ndur, 0.72)) * amp

    # Golden fanfare crown chord + celesta sparkle cascade at climax (t=0.40s)
    s_fin = int(round(0.40 * sr))
    if s_fin < n:
        tc = np.arange(n - s_fin, dtype=np.float64) / float(sr)
        sig[s_fin:] += _brass_horn_tone(tc, 783.99, 0.88, 1.00) * 0.36
    sparkle_notes = [783.99, 987.77, 1174.66, 1567.98, 1975.53, 2349.32]
    for idx, freq in enumerate(sparkle_notes):
        s0 = int(round((0.44 + idx * 0.068) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.005) * np.exp(-3.2 * tc)
        ch = 0.68 * np.sin(math.tau * freq * tc) + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-5.5 * tc)
        sig[s0:] += ch * env * 0.22

    # Warm celebratory hall tail
    out = sig.copy()
    for d_s, g in [(0.12, 0.20), (0.25, 0.12)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += sig[:-d] * g

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_class_tactical_f(dur=0.62, sr=BGM_SR):
    """44.1 kHz snappy magical tactical activation chime."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)

    # Crisp arcane activation snap + rising harmonic swoosh
    snap_ph = math.tau * (210.0 * t + 440.0 * (t * t) / max(0.01, dur))
    snap = np.sin(snap_ph) * np.minimum(1.0, t / 0.003) * np.exp(-11.5 * t) * 0.44

    rng = np.random.default_rng(20265505)
    white = rng.uniform(-1.0, 1.0, n)
    shimmer_air = (_one_pole_lp(white, 0.30) - _one_pole_lp(white, 0.07)) * np.minimum(1.0, t / 0.008) * np.exp(-9.2 * t) * (0.45 + 0.55 * p)

    # Bright snappy 3-note magical tactical crystal chime (A4 -> E5 -> A5 -> C#6)
    chime = np.zeros(n, dtype=np.float64)
    for idx, (st, freq, amp) in enumerate([
        (0.00, 440.00, 0.26),
        (0.032, 659.25, 0.30),
        (0.068, 880.00, 0.34),
        (0.105, 1108.73, 0.26),
        (0.145, 1318.51, 0.20),
    ]):
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0035) * np.exp(-6.8 * tc)
        bell = (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-9.0 * tc)
            + 0.10 * np.sin(math.tau * freq * 3.0 * tc) * np.exp(-14.0 * tc)
        )
        chime[s0:] += bell * env * amp

    out = snap + shimmer_air * 0.55 + chime * 0.92
    fade_out = np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 56 44.1 kHz ACTIVE CHICKEN COUNTERPLAY & PONY MOUNT TRAVERSAL SYNTHS
# ---------------------------------------------------------------------------
def gen_chicken_peck(dur=0.34, sr=BGM_SR):
    """44.1 kHz crisp comedic beak-bonk + upbeat mini cluck chirp."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Crisp comedic beak-bonk (snappy hollow pitch-drop 540 Hz -> 210 Hz + woody click)
    bonk_ph = math.tau * (210.0 * t + (330.0 / 38.0) * (1.0 - np.exp(-38.0 * t)))
    bonk = (
        0.72 * np.sin(bonk_ph) * np.exp(-30.0 * t)
        + 0.28 * np.sin(math.tau * 880.0 * t) * np.exp(-48.0 * t)
        + 0.16 * np.sin(math.tau * 1420.0 * t) * np.exp(-62.0 * t)
    ) * np.minimum(1.0, t / 0.0015)

    rng = np.random.default_rng(20265601)
    white = rng.uniform(-1.0, 1.0, n)
    beak_snap = (_one_pole_lp(white, 0.34) - _one_pole_lp(white, 0.08)) * np.minimum(1.0, t / 0.0012) * np.exp(-68.0 * t) * 1.45

    # Upbeat mini nasal cluck chirp entering right after the beak-bonk (t=0.052s)
    chirp = np.zeros(n, dtype=np.float64)
    c0 = int(round(0.052 * sr))
    clen = min(n - c0, int(round(0.21 * sr)))
    if clen > 4:
        tc = np.arange(clen, dtype=np.float64) / float(sr)
        pc = tc / max(0.01, clen / float(sr))
        # Cute rising-then-bouncing cluck contour: 660 -> 1120 -> 790 Hz with playful warble
        cf = 660.0 + 460.0 * np.sin(math.pi * np.clip(pc * 1.12, 0.0, 1.0)) + 42.0 * np.sin(math.tau * 26.0 * tc)
        cph = np.cumsum(math.tau * cf / float(sr))
        c_env = np.minimum(1.0, tc / 0.008) * np.exp(-9.5 * tc)
        chirp[c0:c0 + clen] = (
            0.58 * np.sin(cph)
            + 0.26 * np.sin(2.0 * cph)
            + 0.14 * np.sin(3.0 * cph) * np.exp(-12.0 * tc)
        ) * c_env * 0.72

    out = np.tanh((bonk * 0.90 + beak_snap + chirp) * 1.10)
    fade_out = np.where(t > dur - 0.035, np.clip((dur - t) / 0.035, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_chicken_egg_lay(dur=0.52, sr=BGM_SR):
    """44.1 kHz cheerful rubbery Ghibli pop-plop + ascending bell sparkle."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Cheerful rubbery pop-plop (elastic upward bubble sweep 195 Hz -> 690 Hz)
    pop_len = min(n, int(round(0.145 * sr)))
    tp = np.arange(pop_len, dtype=np.float64) / float(sr)
    pp = tp / max(0.01, pop_len / float(sr))
    pf = 195.0 + 495.0 * (pp ** 0.72) + 35.0 * np.sin(math.tau * 18.0 * tp)
    pph = np.cumsum(math.tau * pf / float(sr))
    p_env = np.minimum(1.0, tp / 0.005) * np.exp(-15.5 * tp)
    plop = np.zeros(n, dtype=np.float64)
    plop[:pop_len] = (0.76 * np.sin(pph) + 0.24 * np.sin(2.0 * pph) * np.exp(-18.0 * tp)) * p_env * 0.92

    # Tiny secondary cheeky cork-pop blip at t=0.068s
    b0 = int(round(0.068 * sr))
    blen = min(n - b0, int(round(0.075 * sr)))
    if blen > 4:
        tb = np.arange(blen, dtype=np.float64) / float(sr)
        bph = np.cumsum(math.tau * (440.0 + 520.0 * (tb / 0.075)) / float(sr))
        plop[b0:b0 + blen] += np.sin(bph) * np.minimum(1.0, tb / 0.003) * np.exp(-26.0 * tb) * 0.42

    # Soft airy feather puff
    rng = np.random.default_rng(20265602)
    white = rng.uniform(-1.0, 1.0, n)
    puff = (_one_pole_lp(white, 0.18) - _one_pole_lp(white, 0.04)) * np.minimum(1.0, t / 0.008) * np.exp(-16.0 * t) * 0.65

    # Ascending Studio Ghibli celesta/bell sparkle arpeggio (C6 -> E6 -> G6 -> C7)
    sparkle = np.zeros(n, dtype=np.float64)
    for idx, (st, freq, amp) in enumerate([
        (0.085, 1046.50, 0.26),
        (0.140, 1318.51, 0.28),
        (0.195, 1567.98, 0.30),
        (0.255, 2093.00, 0.26),
    ]):
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0035) * np.exp(-8.5 * tc)
        bell = (
            0.68 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-12.0 * tc)
            + 0.08 * np.sin(math.tau * freq * 2.756 * tc) * np.exp(-16.0 * tc)
        )
        sparkle[s0:] += bell * env * amp

    out = plop + puff + sparkle * 0.95
    fade_out = np.where(t > dur - 0.045, np.clip((dur - t) / 0.045, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_chicken_egg_burst(dur=0.78, sr=BGM_SR):
    """44.1 kHz playful starburst pop + airy feather-flutter whoosh."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Playful punchy starburst pop thump (245 Hz -> 62 Hz)
    pop_ph = math.tau * (62.0 * t + (183.0 / 16.0) * (1.0 - np.exp(-16.0 * t)))
    pop = np.sin(pop_ph) * np.minimum(1.0, t / 0.0025) * np.exp(-8.8 * t) * 0.80

    # Crisp comedic eggshell-pop crackle + airy feather-flutter whoosh
    rng = np.random.default_rng(20265603)
    white = rng.uniform(-1.0, 1.0, n)
    crack = (_one_pole_lp(white, 0.36) - _one_pole_lp(white, 0.08)) * np.minimum(1.0, t / 0.002) * np.exp(-24.0 * t) * 1.55
    flutter_mod = 0.62 + 0.38 * np.sin(math.tau * 15.0 * t)
    feather_air = (_one_pole_lp(white, 0.22) - _one_pole_lp(white, 0.035)) * np.minimum(1.0, t / 0.025) * np.exp(-4.0 * t) * flutter_mod * 1.15

    # Sparkling Ghibli pastel starburst chime scatter (G5 -> B5 -> D6 -> F#6 -> G6 -> B6)
    stars = np.zeros(n, dtype=np.float64)
    for idx, (st, freq, amp) in enumerate([
        (0.015, 783.99, 0.26),
        (0.048, 987.77, 0.26),
        (0.082, 1174.66, 0.28),
        (0.118, 1479.98, 0.25),
        (0.156, 1567.98, 0.26),
        (0.205, 1975.53, 0.22),
    ]):
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.003) * np.exp(-6.8 * tc)
        ch = (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-10.0 * tc)
            + 0.10 * np.sin(math.tau * freq * 3.0 * tc) * np.exp(-14.0 * tc)
        )
        stars[s0:] += ch * env * amp

    out = np.tanh((pop + crack + feather_air + stars * 0.92) * 1.10)
    fade_out = np.where(t > dur - 0.065, np.clip((dur - t) / 0.065, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_mount_gallop_spur(dur=0.82, sr=BGM_SR):
    """44.1 kHz spirited pony whinny-chirp + rapid hoof-spark wind burst."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)

    # Spirited cute dwarf-pony whinny-chirp (0.00s..0.42s expressive equine trill!)
    wlen = min(n, int(round(0.42 * sr)))
    tw = np.arange(wlen, dtype=np.float64) / float(sr)
    pw = tw / max(0.01, wlen / float(sr))
    # Arching whinny pitch: 690 -> 1140 -> 760 Hz modulated by lively 24 Hz vibrato trill
    wf = 690.0 + 450.0 * np.sin(math.pi * (pw ** 0.78)) - 110.0 * (pw ** 1.6) + 58.0 * np.sin(math.tau * 24.0 * tw) * np.minimum(1.0, tw / 0.04)
    wph = np.cumsum(math.tau * wf / float(sr))
    w_env = np.minimum(1.0, tw / 0.022) * np.exp(-3.8 * np.maximum(0.0, tw - 0.06))
    whinny = np.zeros(n, dtype=np.float64)
    whinny[:wlen] = (
        0.52 * np.sin(wph)
        + 0.30 * np.sin(2.0 * wph)
        + 0.14 * np.sin(3.0 * wph) * np.exp(-4.5 * tw)
        + 0.06 * np.sin(4.0 * wph) * np.exp(-7.0 * tw)
    ) * w_env * 0.62

    # Rapid triple hoof-spark gallop beats + golden spark tings
    rng = np.random.default_rng(20265604)
    hooves = np.zeros(n, dtype=np.float64)
    for idx, (ht, spark_f) in enumerate([(0.05, 2217.5), (0.16, 2637.0), (0.27, 2960.0), (0.38, 3136.0)]):
        h0 = int(round(ht * sr))
        hlen = min(n - h0, int(round(0.11 * sr)))
        if hlen <= 4:
            continue
        th = np.arange(hlen, dtype=np.float64) / float(sr)
        hph = math.tau * (95.0 * th + (155.0 / 32.0) * (1.0 - np.exp(-32.0 * th)))
        clop = np.sin(hph) * np.minimum(1.0, th / 0.002) * np.exp(-34.0 * th) * 0.60
        hn = rng.uniform(-1.0, 1.0, hlen)
        gravel = (_one_pole_lp(hn, 0.30) - _one_pole_lp(hn, 0.06)) * np.exp(-42.0 * th) * 1.10
        spark = np.sin(math.tau * spark_f * th) * np.minimum(1.0, th / 0.002) * np.exp(-18.0 * th) * 0.24
        hooves[h0:h0 + hlen] += clop + gravel + spark

    # Rising gust of meadow gallop wind
    white = rng.uniform(-1.0, 1.0, n)
    low_w = _one_pole_lp(white, 0.07)
    hi_w = _one_pole_lp(white, 0.26) - low_w
    wind_env = np.minimum(1.0, t / 0.05) * np.exp(-2.8 * np.maximum(0.0, t - 0.14))
    wind = (low_w * 1.65 + hi_w * (0.45 + 0.95 * p)) * wind_env * 0.70

    out = np.tanh((whinny + hooves + wind) * 1.08)
    fade_out = np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_mount_saddle_vault(dur=0.72, sr=BGM_SR):
    """44.1 kHz springy leather saddle vault + breezy upward launch whoosh."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)

    # Springy saddle launch impulse (buoyant upward boing-kick 140 Hz -> 420 Hz)
    spr_len = min(n, int(round(0.22 * sr)))
    ts = np.arange(spr_len, dtype=np.float64) / float(sr)
    ps = ts / max(0.01, spr_len / float(sr))
    sf = 140.0 + 280.0 * (ps ** 0.85)
    sph = np.cumsum(math.tau * sf / float(sr))
    spring = np.zeros(n, dtype=np.float64)
    spring[:spr_len] = (0.74 * np.sin(sph) + 0.26 * np.sin(2.0 * sph)) * np.minimum(1.0, ts / 0.004) * np.exp(-11.0 * ts) * 0.72

    # Crisp leather saddle creak & stirrup snap + breezy upward launch whoosh
    rng = np.random.default_rng(20265605)
    white = rng.uniform(-1.0, 1.0, n)
    leather_snap = (_one_pole_lp(white, 0.24) - _one_pole_lp(white, 0.05)) * np.minimum(1.0, t / 0.003) * np.exp(-26.0 * t) * 1.35
    low_air = _one_pole_lp(white, 0.065)
    bright_air = _one_pole_lp(white, 0.28) - low_air
    whoosh_env = np.minimum(1.0, t / 0.035) * np.exp(-3.4 * np.maximum(0.0, t - 0.08))
    whoosh = (low_air * (1.2 - 0.4 * p) * 1.6 + bright_air * (0.35 + 1.05 * p) * 1.05) * whoosh_env * 0.68

    # Bright airy Ghibli skyward lift chime (D5 -> A5 -> D6 -> F#6)
    chime = np.zeros(n, dtype=np.float64)
    for idx, (st, freq, amp) in enumerate([
        (0.045, 587.33, 0.24),
        (0.095, 880.00, 0.26),
        (0.148, 1174.66, 0.28),
        (0.205, 1479.98, 0.24),
    ]):
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.004) * np.exp(-6.2 * tc)
        ch = 0.68 * np.sin(math.tau * freq * tc) + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-9.0 * tc)
        chime[s0:] += ch * env * amp

    out = np.tanh((spring + leather_snap + whoosh + chime * 0.90) * 1.08)
    fade_out = np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 57 44.1 kHz SKY-CABLE ZIPLINE & ANCIENT SPIRIT VAULT SYNTHS
# ---------------------------------------------------------------------------
def gen_zipline_latch(dur=0.54, sr=BGM_SR):
    """44.1 kHz crisp brass pulley clink + cheerful spring lock."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Crisp initial brass trolley hook-on clink (metallic bell partials)
    clink = (
        0.52 * np.sin(math.tau * 1567.98 * t) * np.exp(-15.0 * t)
        + 0.34 * np.sin(math.tau * 2637.02 * t) * np.exp(-20.0 * t)
        + 0.22 * np.sin(math.tau * 4186.01 * t) * np.exp(-28.0 * t)
        + 0.16 * np.sin(math.tau * 783.99 * t) * np.exp(-18.0 * t)
    ) * np.minimum(1.0, t / 0.0012) * 0.82

    rng = np.random.default_rng(20265701)
    white = rng.uniform(-1.0, 1.0, n)
    metal_snap = (_one_pole_lp(white, 0.42) - _one_pole_lp(white, 0.12)) * np.minimum(1.0, t / 0.001) * np.exp(-62.0 * t) * 1.35

    # Cheerful spring-clasp lock snap at t=0.052s (bouncy upward spring + second brass click)
    spring = np.zeros(n, dtype=np.float64)
    s0 = int(round(0.052 * sr))
    slen = min(n - s0, int(round(0.24 * sr)))
    if slen > 4:
        ts = np.arange(slen, dtype=np.float64) / float(sr)
        ps = ts / max(0.01, slen / float(sr))
        sf = 390.0 + 540.0 * (1.0 - np.exp(-16.0 * ts)) + 28.0 * np.sin(math.tau * 34.0 * ts) * np.exp(-10.0 * ts)
        sph = np.cumsum(math.tau * sf / float(sr))
        s_env = np.minimum(1.0, ts / 0.0025) * np.exp(-14.0 * ts)
        spring[s0:s0 + slen] = (
            0.56 * np.sin(sph)
            + 0.28 * np.sin(2.0 * sph) * np.exp(-16.0 * ts)
            + 0.22 * np.sin(math.tau * 2093.0 * ts) * np.exp(-22.0 * ts)
        ) * s_env * 0.72
        sn = rng.uniform(-1.0, 1.0, slen)
        spring[s0:s0 + slen] += (_one_pole_lp(sn, 0.46) - _one_pole_lp(sn, 0.14)) * np.exp(-78.0 * ts) * 0.95

    # Bright cheerful Ghibli two-note brass confirmation sparkle (A5 -> E6)
    chime = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.068, 880.00, 0.24), (0.125, 1318.51, 0.28)]:
        c0 = int(round(st * sr))
        if c0 >= n:
            continue
        tc = np.arange(n - c0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.003) * np.exp(-8.2 * tc)
        chime[c0:] += (0.72 * np.sin(math.tau * freq * tc) + 0.28 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-12.0 * tc)) * env * amp

    out = np.tanh((clink + metal_snap + spring + chime) * 1.08)
    fade_out = np.where(t > dur - 0.045, np.clip((dur - t) / 0.045, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_zipline_hum_ride(dur=1.25, sr=BGM_SR):
    """44.1 kHz airy whistling mountain wind + warm brass cable-wheel hum."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Smooth macro envelope so rapid retriggers or solo plays have zero click
    env = np.minimum(1.0, t / 0.055) * np.where(t > dur - 0.095, np.clip((dur - t) / 0.095, 0.0, 1.0), 1.0)

    # Warm spinning brass cable-wheel hum (harmonic pulley purr + gentle rotational shimmer)
    wheel_mod = 0.82 + 0.18 * np.sin(math.tau * 9.5 * t)
    cable_vibrato = 1.0 + 0.008 * np.sin(math.tau * 3.2 * t)
    ph_wheel = np.cumsum(math.tau * (293.66 * cable_vibrato) / float(sr))
    brass_hum = (
        0.42 * np.sin(ph_wheel)
        + 0.28 * np.sin(2.0 * ph_wheel + 0.3)
        + 0.16 * np.sin(3.0 * ph_wheel + 0.7)
        + 0.09 * np.sin(4.0 * ph_wheel)
        + 0.14 * np.sin(0.5 * ph_wheel)
    ) * wheel_mod * 0.44

    # Airy whistling alpine mountain wind sweeping around the high sky-cable
    rng = np.random.default_rng(20265702)
    white = rng.uniform(-1.0, 1.0, n)
    low_breeze = _one_pole_lp(_one_pole_lp(white, 0.048), 0.036)
    mid_air = _one_pole_lp(white, 0.18) - low_breeze
    high_rush = _one_pole_lp(white, 0.34) - _one_pole_lp(white, 0.15)
    gust = 0.72 + 0.28 * np.sin(math.tau * 1.6 * t + 0.4)
    wind = (low_breeze * 2.1 + mid_air * 1.15 + high_rush * 0.52) * gust * 0.58

    # Gentle musical mountain-wind whistle overtone
    w_freq = 659.25 + 62.0 * np.sin(math.tau * 0.8 * t) + 18.0 * np.sin(math.tau * 2.4 * t)
    w_ph = np.cumsum(math.tau * w_freq / float(sr))
    whistle = (0.72 * np.sin(w_ph) + 0.28 * np.sin(1.5 * w_ph)) * (0.65 + 0.35 * np.sin(math.tau * 1.2 * t)) * 0.15

    out = np.tanh((brass_hum + wind + whistle) * env * 1.10)
    out -= float(np.mean(out))
    return out


def gen_zipline_dismount(dur=0.66, sr=BGM_SR):
    """44.1 kHz springy release click + upward breeze whoosh."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)

    # Springy brass release click + recoil pop (260 Hz -> 720 Hz)
    rel_len = min(n, int(round(0.16 * sr)))
    tr = np.arange(rel_len, dtype=np.float64) / float(sr)
    rf = 260.0 + 460.0 * (1.0 - np.exp(-22.0 * tr))
    rph = np.cumsum(math.tau * rf / float(sr))
    release = np.zeros(n, dtype=np.float64)
    release[:rel_len] = (
        0.64 * np.sin(rph)
        + 0.24 * np.sin(2.0 * rph) * np.exp(-18.0 * tr)
        + 0.22 * np.sin(math.tau * 2489.02 * tr) * np.exp(-36.0 * tr)
    ) * np.minimum(1.0, tr / 0.0018) * np.exp(-15.0 * tr) * 0.82

    rng = np.random.default_rng(20265703)
    white = rng.uniform(-1.0, 1.0, n)
    click_snap = (_one_pole_lp(white, 0.44) - _one_pole_lp(white, 0.12)) * np.minimum(1.0, t / 0.0015) * np.exp(-64.0 * t) * 1.25

    # Buoyant upward mountain-breeze launch whoosh into Sky-Glider
    low_air = _one_pole_lp(white, 0.062)
    bright_air = _one_pole_lp(white, 0.29) - low_air
    whoosh_env = np.minimum(1.0, t / 0.032) * np.exp(-3.6 * np.maximum(0.0, t - 0.07))
    whoosh = (low_air * (1.25 - 0.55 * p) * 1.85 + bright_air * (0.35 + 1.15 * p) * 1.15) * whoosh_env * 0.72

    # Upward airy wind-lift sparkle (E5 -> B5 -> E6)
    chime = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.035, 659.25, 0.22), (0.085, 987.77, 0.26), (0.142, 1318.51, 0.28)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0035) * np.exp(-6.6 * tc)
        chime[s0:] += (0.70 * np.sin(math.tau * freq * tc) + 0.30 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-10.0 * tc)) * env * amp

    out = np.tanh((release + click_snap + whoosh + chime * 0.90) * 1.08)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_vault_key_pickup(dur=0.98, sr=BGM_SR):
    """44.1 kHz magical crystalline chime arpeggio + golden key jingle."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Delicate golden brass key jingle cluster (bright metallic rings!)
    jingle = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(20265704)
    for st, f1, f2, amp in [
        (0.000, 2637.0, 4186.0, 0.28),
        (0.048, 3136.0, 4978.0, 0.25),
        (0.102, 2960.0, 4698.6, 0.22),
        (0.165, 3520.0, 5274.0, 0.18),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0014) * np.exp(-22.0 * tc)
        ring = (
            0.52 * np.sin(math.tau * f1 * tc)
            + 0.32 * np.sin(math.tau * f2 * tc)
            + 0.16 * np.sin(math.tau * (f1 * 1.414) * tc) * np.exp(-14.0 * tc)
        )
        jingle[s0:] += ring * env * amp
        plen = min(n - s0, int(round(0.018 * sr)))
        if plen > 2:
            tn = np.arange(plen, dtype=np.float64) / float(sr)
            pn = rng.uniform(-1.0, 1.0, plen)
            jingle[s0:s0 + plen] += (pn - _one_pole_lp(pn, 0.35)) * np.exp(-130.0 * tn) * amp * 0.45

    # Magical Studio Ghibli crystalline celesta/harp arpeggio (D5 -> F#5 -> A5 -> C#6 -> D6 -> F#6 -> A6)
    chime = np.zeros(n, dtype=np.float64)
    arp_notes = [587.33, 739.99, 880.00, 1108.73, 1174.66, 1479.98, 1760.00]
    for idx, freq in enumerate(arp_notes):
        s0 = int(round((0.032 + idx * 0.062) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.004) * np.exp(-4.0 * tc)
        crystal = (
            0.64 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-6.5 * tc)
            + 0.12 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-11.0 * tc)
        )
        chime[s0:] += crystal * env * (0.24 if idx < 5 else 0.20)

    # Dreamy short crystalline tail echo
    echo = np.zeros(n, dtype=np.float64)
    d1 = int(round(0.115 * sr))
    if d1 < n:
        echo[d1:] += chime[:-d1] * 0.28

    out = np.tanh((jingle * 0.88 + chime + echo) * 1.06)
    fade_out = np.where(t > dur - 0.085, np.clip((dur - t) / 0.085, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_vault_unlock_chime(dur=1.95, sr=BGM_SR):
    """44.1 kHz grand Studio Ghibli ancient temple stone-seal unlock chord + deep resonant rumble."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Deep ancient temple stone-seal rumble & sliding stone doors (0.0s..1.45s)
    rng = np.random.default_rng(20265705)
    white = rng.uniform(-1.0, 1.0, n)
    stone_lp = _one_pole_lp(_one_pole_lp(white, 0.024), 0.018)
    stone_mid = _one_pole_lp(white, 0.095) - stone_lp
    rumble_env = np.minimum(1.0, t / 0.075) * np.exp(-1.55 * np.maximum(0.0, t - 0.22))
    stone_drone = (
        0.52 * np.sin(math.tau * 48.999 * t)
        + 0.34 * np.sin(math.tau * 73.416 * t)
        + 0.22 * np.sin(math.tau * 97.999 * t)
    ) * rumble_env * 0.42
    stone_grind = (stone_lp * 3.4 + stone_mid * 0.95) * rumble_env * 0.56

    # Heavy twin golden lock-bolt unlatch clunks at t=0.04s & t=0.19s
    bolts = np.zeros(n, dtype=np.float64)
    for bt, f_bolt in [(0.04, 146.83), (0.19, 196.00)]:
        b0 = int(round(bt * sr))
        if b0 >= n:
            continue
        tb = np.arange(n - b0, dtype=np.float64) / float(sr)
        bph = math.tau * (f_bolt * 0.65 * tb + (f_bolt * 0.65 / 22.0) * (1.0 - np.exp(-22.0 * tb)))
        bolts[b0:] += (
            np.sin(bph) * np.exp(-14.0 * tb) * 0.48
            + np.sin(math.tau * 1174.66 * tb) * np.exp(-24.0 * tb) * 0.20
        ) * np.minimum(1.0, tb / 0.002)

    # Grand Studio Ghibli ancient temple unlock brass & choir-like harmonic chord (D Major 9)
    chord = np.zeros(n, dtype=np.float64)
    s_ch = int(round(0.20 * sr))
    if s_ch < n:
        tc = np.arange(n - s_ch, dtype=np.float64) / float(sr)
        for freq, amp in [
            (146.83, 0.30),   # D3
            (220.00, 0.26),   # A3
            (293.66, 0.30),   # D4
            (369.99, 0.26),   # F#4
            (440.00, 0.24),   # A4
            (554.37, 0.18),   # C#5 (maj7 warmth!)
            (659.25, 0.16),   # E5 (add9 Ghibli lift!)
        ]:
            chord[s_ch:] += _brass_horn_tone(tc, freq, 1.10, 0.92) * amp

    # Shimmering Laputa temple celesta & harp unlock cascade
    gliss = np.zeros(n, dtype=np.float64)
    gliss_notes = [587.33, 739.99, 880.00, 1108.73, 1174.66, 1318.51, 1479.98, 1760.00, 2349.32]
    for idx, freq in enumerate(gliss_notes):
        s0 = int(round((0.26 + idx * 0.072) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.005) * np.exp(-2.6 * tc)
        bell = (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-5.0 * tc)
            + 0.10 * np.sin(math.tau * freq * 2.756 * tc) * np.exp(-9.0 * tc)
        )
        gliss[s0:] += bell * env * (0.20 if idx < 6 else 0.17)

    # Grand ancient stone hall reverb taps
    core = stone_drone + stone_grind + bolts + chord * 0.68 + gliss * 0.85
    out = core.copy()
    for d_s, g in [(0.13, 0.22), (0.27, 0.13)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 58 44.1 kHz HIGH-GROUND COMBAT, INDOOR TAVERN & BALCONY SYNTHS
# ---------------------------------------------------------------------------
def gen_high_ground_crit(dur=0.68, sr=BGM_SR):
    """44.1 kHz triumphant elevated bell-chime + crisp critical impact shimmer."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Crisp tactical critical-hit punch transient (punchy impact drop + high air crack)
    punch_ph = math.tau * (175.0 * t + (265.0 / 34.0) * (1.0 - np.exp(-34.0 * t)))
    punch = np.sin(punch_ph) * np.minimum(1.0, t / 0.0014) * np.exp(-24.0 * t) * 0.72

    rng = np.random.default_rng(20265801)
    white = rng.uniform(-1.0, 1.0, n)
    crit_snap = (_one_pole_lp(white, 0.48) - _one_pole_lp(white, 0.14)) * np.minimum(1.0, t / 0.0012) * np.exp(-46.0 * t) * 1.35

    # Triumphant elevated golden bell-chime rising triad (G5 -> B5 -> D6 -> G6)
    bells = np.zeros(n, dtype=np.float64)
    bell_specs = [
        (0.000, 783.99, 0.30, 8.5),
        (0.024, 987.77, 0.28, 7.8),
        (0.052, 1174.66, 0.32, 6.8),
        (0.084, 1567.98, 0.36, 5.2),
        (0.118, 2349.32, 0.22, 6.2),
    ]
    for st, freq, amp, dec in bell_specs:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0022) * np.exp(-dec * tc)
        ring = (
            0.58 * np.sin(math.tau * freq * tc)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-9.5 * tc)
            + 0.16 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-13.5 * tc)
        )
        bells[s0:] += ring * env * amp

    # Shimmering crystalline critical overtone halo (G7 + D7 airy glint)
    shimmer = (
        0.55 * np.sin(math.tau * 3135.96 * t)
        + 0.45 * np.sin(math.tau * 2349.32 * t)
    ) * np.minimum(1.0, t / 0.008) * np.exp(-7.2 * t) * 0.18

    # Subtle lofty balcony echo tap
    core = punch + crit_snap + bells * 0.96 + shimmer
    out = core.copy()
    d1 = int(round(0.095 * sr))
    if d1 < n:
        out[d1:] += bells[:-d1] * 0.24

    out = np.tanh(out * 1.10)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_indoor_wood_step(dur=0.24, sr=BGM_SR):
    """44.1 kHz cozy hollow wooden floorboard footstep thump."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Hollow oak floorboard cavity thump (warm low resonance dropping 148 -> 94 Hz)
    cav_ph = math.tau * (94.0 * t + (54.0 / 32.0) * (1.0 - np.exp(-32.0 * t)))
    cavity = np.sin(cav_ph) * np.minimum(1.0, t / 0.0025) * np.exp(-24.0 * t) * 0.85

    # Woody plank body modes (warm hollow board knocks at 218 Hz, 395 Hz, 680 Hz)
    plank = (
        0.52 * np.sin(math.tau * 218.0 * t) * np.exp(-32.0 * t)
        + 0.30 * np.sin(math.tau * 395.0 * t) * np.exp(-44.0 * t)
        + 0.18 * np.sin(math.tau * 680.0 * t) * np.exp(-58.0 * t)
    ) * np.minimum(1.0, t / 0.0018) * 0.72

    # Soft boot-sole scuff & tiny cozy floorboard creak accent
    rng = np.random.default_rng(20265802)
    white = rng.uniform(-1.0, 1.0, n)
    sole = (_one_pole_lp(white, 0.24) - _one_pole_lp(white, 0.045)) * np.minimum(1.0, t / 0.002) * np.exp(-46.0 * t) * 1.30
    scuff = (_one_pole_lp(white, 0.38) - _one_pole_lp(white, 0.14)) * np.minimum(1.0, t / 0.004) * np.exp(-36.0 * t) * 0.36

    # Cozy warm indoor timber-room early reflection (16ms + 31ms)
    core = cavity + plank + sole + scuff
    out = core.copy()
    for d_s, g in [(0.016, 0.22), (0.031, 0.11)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.030, np.clip((dur - t) / 0.030, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_balcony_wind_chime(dur=1.45, sr=BGM_SR):
    """44.1 kHz breezy bamboo-brass balcony wind-chime flutter."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Airy sunlit balcony breeze bed sweeping smoothly across the chime
    rng = np.random.default_rng(20265803)
    white = rng.uniform(-1.0, 1.0, n)
    low_breeze = _one_pole_lp(_one_pole_lp(white, 0.048), 0.035)
    mid_breeze = _one_pole_lp(white, 0.17) - low_breeze
    breeze_env = np.sin(math.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.25
    breeze = (low_breeze * 2.3 + mid_breeze * 0.72) * breeze_env * 0.42

    # Hollow bamboo clapper knocks gently tapping the brass chimes
    bamboo = np.zeros(n, dtype=np.float64)
    for bt, bf, bamp in [(0.06, 485.0, 0.24), (0.21, 560.0, 0.20), (0.43, 515.0, 0.18), (0.69, 595.0, 0.14)]:
        b0 = int(round(bt * sr))
        if b0 >= n:
            continue
        tb = np.arange(n - b0, dtype=np.float64) / float(sr)
        b_env = np.minimum(1.0, tb / 0.002) * np.exp(-34.0 * tb)
        knock = (
            0.66 * np.sin(math.tau * bf * tb)
            + 0.24 * np.sin(math.tau * (bf * 1.62) * tb) * np.exp(-20.0 * tb)
            + 0.10 * np.sin(math.tau * (bf * 2.85) * tb) * np.exp(-32.0 * tb)
        )
        bamboo[b0:] += knock * b_env * bamp

    # Delicate fluttering brass balcony wind-chime tubes (E-major pentatonic shimmer)
    chimes = np.zeros(n, dtype=np.float64)
    chime_hits = [
        (0.065, 1318.51, 0.24),   # E6
        (0.140, 1661.22, 0.22),   # G#6
        (0.215, 1975.53, 0.25),   # B6
        (0.320, 2217.46, 0.20),   # C#7
        (0.435, 2637.02, 0.22),   # E7
        (0.560, 1975.53, 0.18),   # B6 flutter return
        (0.695, 2959.96, 0.16),   # F#7 airy top glint
        (0.840, 2637.02, 0.14),   # E7 soft settle
    ]
    for st, freq, amp in chime_hits:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0035) * np.exp(-3.4 * tc)
        tube = (
            0.54 * np.sin(math.tau * freq * tc)
            + 0.46 * np.sin(math.tau * (freq * 1.0024) * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-5.8 * tc)
            + 0.12 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-10.5 * tc)
        )
        chimes[s0:] += tube * env * amp

    # Soft open-air courtyard reflection
    out = breeze + bamboo + chimes * 0.90
    d1 = int(round(0.135 * sr))
    if d1 < n:
        out[d1:] += chimes[:-d1] * 0.24

    out = np.tanh(out * 1.04)
    fade_out = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_upstairs_chest_sparkle(dur=1.35, sr=BGM_SR):
    """44.1 kHz sparkling Studio Ghibli harp flourish for upstairs Treasure Chests."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Cozy brass chest clasp flick at t=0.0s
    clasp = (
        0.55 * np.sin(math.tau * 1480.0 * t) * np.exp(-26.0 * t)
        + 0.35 * np.sin(math.tau * 2489.0 * t) * np.exp(-38.0 * t)
    ) * np.minimum(1.0, t / 0.0014) * 0.28

    # Lush ascending Studio Ghibli Fmaj9 concert harp glissando
    harp = np.zeros(n, dtype=np.float64)
    harp_notes = [
        349.23,   # F4 warm root anchor
        523.25,   # C5
        659.25,   # E5
        698.46,   # F5
        880.00,   # A5
        1046.50,  # C6
        1318.51,  # E6
        1567.98,  # G6 (maj9 sparkle!)
        1760.00,  # A6
        2093.00,  # C7
    ]
    for idx, freq in enumerate(harp_notes):
        s0 = int(round((0.022 + idx * 0.052) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0038) * np.exp(-(2.4 + 0.14 * idx) * tc)
        pluck = (
            0.62 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-5.0 * tc)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * tc) * np.exp(-8.5 * tc)
            + 0.04 * np.sin(math.tau * (freq * 4.0) * tc) * np.exp(-12.5 * tc)
        )
        amp = 0.22 if idx < 7 else 0.18
        harp[s0:] += pluck * env * amp

    # Golden celesta treasure crown bloom at crest (t=0.46s+)
    celesta = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.45, 1396.91, 0.20), (0.51, 1760.00, 0.22), (0.58, 2093.00, 0.22), (0.65, 2637.02, 0.18)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.004) * np.exp(-3.8 * tc)
        ch = 0.68 * np.sin(math.tau * freq * tc) + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-7.0 * tc)
        celesta[s0:] += ch * env * amp

    # Dreamy wooden-loft resonance reflection
    core = clasp + harp * 0.88 + celesta * 0.78
    out = core.copy()
    for d_s, g in [(0.115, 0.24), (0.235, 0.12)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += (harp[:-d] * 0.85 + celesta[:-d] * 0.70) * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.13, np.clip((dur - t) / 0.13, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_tavern_hearth_ambience(dur=4.0, sr=BGM_SR):
    """4.0s seamless 44.1 kHz loop: warm cozy tavern hearth flame glow & oak-log crackle bed."""
    n = int(round(dur * sr))
    ov = int(round(0.45 * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # Exact integer-cycle cozy brick-hearth breathing warmth (zero click at t=0 / t=dur!)
    flicker = (
        0.66
        + 0.18 * np.sin(math.tau * 1.0 * t / dur)
        + 0.10 * np.sin(math.tau * 2.0 * t / dur + 0.8)
        + 0.06 * np.sin(math.tau * 3.0 * t / dur + 2.1)
    )
    warmth = (
        0.46 * np.sin(math.tau * 55.0 * t)
        + 0.28 * np.sin(math.tau * 82.5 * t + 0.5)
        + 0.16 * np.sin(math.tau * 110.0 * t + 1.3)
        + 0.08 * np.sin(math.tau * 165.0 * t + 2.0)
    ) * flicker * 0.28

    # Soft filtered fireplace draft & gentle flickering flame bed (crossfaded for seamless wrap!)
    rng = np.random.default_rng(20265805)
    white = rng.uniform(-1.0, 1.0, n + ov)
    lp1 = _one_pole_lp(white, 0.032)
    lp2 = _one_pole_lp(lp1, 0.022)
    mid_flame = _one_pole_lp(white, 0.11) - lp1
    raw_fire = lp2 * 3.6 + mid_flame * 0.65
    fire_bed = raw_fire[:n].copy()
    fade = np.linspace(0.0, 1.0, ov, dtype=np.float64)
    fire_bed[:ov] = fire_bed[:ov] * fade + raw_fire[n:n + ov] * (1.0 - fade)
    fire_bed *= (0.78 + 0.36 * flicker) * 0.54

    # Cozy oak-log hearth crackles, tiny sap pops & delicate ember snaps cleanly inside loop interior
    crackles = np.zeros(n, dtype=np.float64)
    pop_specs = [
        (0.18, 0.26, 2150.0), (0.39, 0.16, 2850.0), (0.64, 0.30, 1880.0),
        (0.88, 0.18, 3220.0), (1.12, 0.24, 2420.0), (1.41, 0.32, 1980.0),
        (1.66, 0.15, 3450.0), (1.93, 0.28, 2280.0), (2.17, 0.20, 2760.0),
        (2.44, 0.34, 1820.0), (2.71, 0.17, 3120.0), (2.98, 0.26, 2360.0),
        (3.22, 0.22, 2680.0), (3.48, 0.29, 2050.0), (3.71, 0.16, 2940.0),
    ]
    for idx, (pt, amp, spark_f) in enumerate(pop_specs):
        p0 = int(round(pt * sr))
        plen = int(round(0.036 * sr))
        if p0 + plen >= n:
            continue
        tp = np.arange(plen, dtype=np.float64) / float(sr)
        pn = rng.uniform(-1.0, 1.0, plen)
        p_hp = pn - _one_pole_lp(pn, 0.22)
        pop_env = np.minimum(1.0, tp / 0.0012) * np.exp(-(92.0 + (idx % 3) * 18.0) * tp)
        crackles[p0:p0 + plen] += (p_hp * 0.74 + 0.26 * np.sin(math.tau * spark_f * tp)) * pop_env * amp
        # Occasional twin micro-spark 18ms after larger sap pop
        if idx % 3 == 0:
            p2 = p0 + int(round(0.018 * sr))
            if p2 + plen < n:
                pn2 = rng.uniform(-1.0, 1.0, plen)
                p_hp2 = pn2 - _one_pole_lp(pn2, 0.26)
                crackles[p2:p2 + plen] += p_hp2 * np.exp(-135.0 * tp) * (amp * 0.55)

    out = warmth + fire_bed + crackles
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 59 44.1 kHz FISHING PIERS, SOOT GOLD CARRIER & SPIRIT LANTERN SYNTHS (200 WAV MILESTONE!)
# ---------------------------------------------------------------------------
def gen_fishing_cast_splash(dur=0.92, sr=BGM_SR):
    """44.1 kHz bamboo fishing rod whip + bubbly water plop splash."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20265901)
    white = rng.uniform(-1.0, 1.0, n)

    # 1. Flexible bamboo rod whip swish & woody flex snap (0.00..0.26s)
    whip_mask = np.clip((0.26 - t) / 0.14, 0.0, 1.0)
    whip_env = np.minimum(1.0, t / 0.045) * np.exp(-9.5 * np.maximum(0.0, t - 0.055)) * whip_mask
    whip_band = _one_pole_lp(white, 0.30) - _one_pole_lp(white, 0.055)
    whip_ph = math.tau * (260.0 * t + 1450.0 * (t * t))
    rod_whip = (whip_band * 1.45 + 0.24 * np.sin(whip_ph)) * whip_env * 0.72
    bamboo_snap = (
        0.60 * np.sin(math.tau * 540.0 * t) * np.exp(-32.0 * t)
        + 0.30 * np.sin(math.tau * 980.0 * t) * np.exp(-44.0 * t)
    ) * np.minimum(1.0, t / 0.002) * 0.28

    # 2. Bobber water plop & splash spray (t=0.28s+)
    splash = np.zeros(n, dtype=np.float64)
    s_plop = int(round(0.275 * sr))
    if s_plop < n:
        tp = np.arange(n - s_plop, dtype=np.float64) / float(sr)
        # Classic resonant water-drop bubble chirp sweeping upward (240 -> 960 Hz)
        b_ph = math.tau * (240.0 * tp + 720.0 * (tp - (1.0 - np.exp(-26.0 * tp)) / 26.0))
        plop = (
            0.78 * np.sin(b_ph) * np.minimum(1.0, tp / 0.003) * np.exp(-15.5 * tp)
            + 0.28 * np.sin(math.tau * 155.0 * tp) * np.exp(-20.0 * tp)
        ) * 0.92
        sp_n = rng.uniform(-1.0, 1.0, n - s_plop)
        sp_mid = _one_pole_lp(sp_n, 0.34) - _one_pole_lp(sp_n, 0.065)
        sp_hi = sp_n - _one_pole_lp(sp_n, 0.38)
        sp_env = np.minimum(1.0, tp / 0.012) * np.exp(-5.4 * tp)
        spray = (sp_mid * 1.25 + sp_hi * 0.42) * sp_env * 0.62
        splash[s_plop:] += plop + spray

    # 3. Playful trailing water bubbles popping up from the bobber ring
    bubbles = np.zeros(n, dtype=np.float64)
    bubble_specs = [
        (0.355, 380.0, 1080.0, 0.34, 24.0),
        (0.425, 490.0, 1340.0, 0.28, 28.0),
        (0.505, 420.0, 1180.0, 0.24, 26.0),
        (0.595, 580.0, 1480.0, 0.20, 30.0),
        (0.695, 660.0, 1560.0, 0.14, 34.0),
    ]
    for bt, f0, f1, amp, dec in bubble_specs:
        b0 = int(round(bt * sr))
        if b0 >= n:
            continue
        tb = np.arange(n - b0, dtype=np.float64) / float(sr)
        df = f1 - f0
        ph = math.tau * (f0 * tb + df * (tb - (1.0 - np.exp(-32.0 * tb)) / 32.0))
        bubbles[b0:] += np.sin(ph) * np.minimum(1.0, tb / 0.0025) * np.exp(-dec * tb) * amp

    out = np.tanh((rod_whip + bamboo_snap + splash + bubbles) * 1.08)
    fade_out = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_fishing_catch_fanfare(dur=1.55, sr=BGM_SR):
    """44.1 kHz joyful marimba-harp Studio Ghibli catch jingle + water sparkle."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20265902)

    # 1. Cheerful fish leap splash pop at t=0.0s
    sp_n = rng.uniform(-1.0, 1.0, n)
    sp_band = _one_pole_lp(sp_n, 0.36) - _one_pole_lp(sp_n, 0.07)
    leap_splash = sp_band * np.minimum(1.0, t / 0.008) * np.exp(-11.5 * t) * 0.48
    leap_pop_ph = math.tau * (320.0 * t + 840.0 * (t - (1.0 - np.exp(-30.0 * t)) / 30.0))
    leap_pop = np.sin(leap_pop_ph) * np.minimum(1.0, t / 0.002) * np.exp(-22.0 * t) * 0.34

    # 2. Warm wooden Studio Ghibli marimba melody (G5 -> B5 -> D6 -> E6 -> G6!)
    marimba = np.zeros(n, dtype=np.float64)
    mar_notes = [
        (0.035, 783.99, 0.34),   # G5
        (0.125, 987.77, 0.34),   # B5
        (0.215, 1174.66, 0.36),  # D6
        (0.305, 1318.51, 0.34),  # E6
        (0.410, 1567.98, 0.42),  # G6 triumphant apex!
    ]
    for st, freq, amp in mar_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tm = np.arange(n - s0, dtype=np.float64) / float(sr)
        # Authentic rosewood marimba: warm fundamental + 4th harmonic bar overtone + soft mallet tap
        env = np.minimum(1.0, tm / 0.0025) * np.exp(-6.2 * tm)
        bar_sig = (
            0.76 * np.sin(math.tau * freq * tm)
            + 0.20 * np.sin(math.tau * (freq * 3.98) * tm) * np.exp(-24.0 * tm)
            + 0.08 * np.sin(math.tau * (freq * 2.0) * tm) * np.exp(-16.0 * tm)
        )
        marimba[s0:] += bar_sig * env * amp

    # 3. Joyful rising Gmaj9 concert harp glissando blooming right behind the marimba
    harp = np.zeros(n, dtype=np.float64)
    harp_notes = [
        392.00,   # G4
        587.33,   # D5
        783.99,   # G5
        987.77,   # B5
        1174.66,  # D6
        1479.98,  # F#6
        1760.00,  # A6 (Gmaj9 Ghibli joy!)
        1567.98,  # G6
        2349.32,  # D7
    ]
    for idx, freq in enumerate(harp_notes):
        s0 = int(round((0.36 + idx * 0.052) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0038) * np.exp(-(2.5 + 0.14 * idx) * tc)
        pluck = (
            0.64 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-5.4 * tc)
            + 0.12 * np.sin(math.tau * (freq * 3.0) * tc) * np.exp(-9.2 * tc)
        )
        harp[s0:] += pluck * env * (0.21 if idx < 7 else 0.17)

    # 4. Glistening water sparkle droplets at the crest
    sparkle = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.52, 2349.32, 0.14), (0.64, 2637.02, 0.15), (0.76, 3135.96, 0.14), (0.90, 3520.00, 0.10)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        sparkle[s0:] += np.sin(math.tau * freq * tc) * np.minimum(1.0, tc / 0.003) * np.exp(-6.0 * tc) * amp

    core = leap_splash + leap_pop + marimba * 0.92 + harp * 0.88 + sparkle
    out = core.copy()
    for d_s, g in [(0.11, 0.22), (0.23, 0.11)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += (marimba[:-d] * 0.65 + harp[:-d] * 0.85) * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_soot_goblin_giggle(dur=0.88, sr=BGM_SR):
    """44.1 kHz adorable playful high-pitched spirit giggle + jingling gold coins."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20265903)

    # 1. Playful bouncing Soot-Sprite giggles ("hee-hee-hee-hee!" cute high chirps)
    giggle = np.zeros(n, dtype=np.float64)
    syllables = [
        (0.025, 0.115, 980.0, 1420.0, 0.34),
        (0.148, 0.110, 1140.0, 1620.0, 0.36),
        (0.270, 0.115, 1260.0, 1780.0, 0.38),
        (0.398, 0.145, 1080.0, 1580.0, 0.34),
    ]
    for st, sdur, f_lo, f_hi, amp in syllables:
        s0 = int(round(st * sr))
        slen = min(n - s0, int(round(sdur * sr)))
        if slen <= 4:
            continue
        ts = np.arange(slen, dtype=np.float64) / float(sr)
        u = ts / max(0.01, sdur)
        # Cute arched giggle pitch contour with playful flutter vibrato
        inst_f = f_lo + (f_hi - f_lo) * np.sin(math.pi * np.clip(u, 0.0, 1.0)) + 48.0 * np.sin(math.tau * 24.0 * ts)
        phase = np.cumsum(math.tau * inst_f / float(sr))
        env = np.sin(math.pi * np.clip(u, 0.0, 1.0)) ** 0.72
        chirp = (
            0.66 * np.sin(phase)
            + 0.24 * np.sin(2.0 * phase)
            + 0.10 * np.sin(3.0 * phase) * np.exp(-8.0 * ts)
        )
        giggle[s0:s0 + slen] += chirp * env * amp

    # 2. Jingling gold coins bouncing inside its treasure backpack
    coins = np.zeros(n, dtype=np.float64)
    coin_hits = [
        (0.06, 3680.0, 0.20), (0.12, 4420.0, 0.18), (0.19, 3960.0, 0.22),
        (0.25, 5120.0, 0.19), (0.33, 4180.0, 0.22), (0.41, 4880.0, 0.20),
        (0.49, 3820.0, 0.18), (0.57, 5340.0, 0.16), (0.66, 4560.0, 0.13),
    ]
    for ct, cf, camp in coin_hits:
        c0 = int(round(ct * sr))
        if c0 >= n:
            continue
        tc = np.arange(n - c0, dtype=np.float64) / float(sr)
        cenv = np.minimum(1.0, tc / 0.0012) * np.exp(-21.0 * tc)
        ring = (
            0.52 * np.sin(math.tau * cf * tc)
            + 0.28 * np.sin(math.tau * (cf * 1.47) * tc) * np.exp(-10.0 * tc)
            + 0.20 * np.sin(math.tau * (cf * 2.12) * tc) * np.exp(-16.0 * tc)
        )
        coins[c0:] += ring * cenv * camp
        # Tiny crisp metallic clink click
        clen = min(n - c0, int(round(0.012 * sr)))
        if clen > 2:
            tn = np.arange(clen, dtype=np.float64) / float(sr)
            cn = rng.uniform(-1.0, 1.0, clen)
            coins[c0:c0 + clen] += (cn - _one_pole_lp(cn, 0.42)) * np.exp(-180.0 * tn) * camp * 0.45

    out = np.tanh((giggle * 0.96 + coins * 0.88) * 1.08)
    fade_out = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_soot_goblin_burst(dur=1.65, sr=BGM_SR):
    """44.1 kHz festive konpeito star-pop + cascade of tinkling gold coins."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20265904)

    # 1. Festive konpeito treasure-sack pop burst at t=0.0s
    pop_ph = math.tau * (145.0 * t + (360.0 / 26.0) * (1.0 - np.exp(-26.0 * t)))
    sack_pop = np.sin(pop_ph) * np.minimum(1.0, t / 0.0018) * np.exp(-18.0 * t) * 0.72
    w_burst = rng.uniform(-1.0, 1.0, n)
    air_pop = (_one_pole_lp(w_burst, 0.45) - _one_pole_lp(w_burst, 0.12)) * np.minimum(1.0, t / 0.002) * np.exp(-32.0 * t) * 0.95

    # 2. Sparkling Konpeito star-candy pops bursting upward (C6 -> E6 -> G6 -> B6 -> C7 -> E7)
    stars = np.zeros(n, dtype=np.float64)
    star_notes = [
        (0.020, 1046.50, 0.26),
        (0.058, 1318.51, 0.25),
        (0.098, 1567.98, 0.27),
        (0.142, 1975.53, 0.26),
        (0.188, 2093.00, 0.28),
        (0.240, 2637.02, 0.24),
        (0.295, 3135.96, 0.20),
    ]
    for st, freq, amp in star_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0022) * np.exp(-4.8 * tc)
        bell = (
            0.62 * np.sin(math.tau * freq * tc)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-8.0 * tc)
            + 0.12 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-13.0 * tc)
        )
        stars[s0:] += bell * env * amp

    # 3. Warm joyful celebratory Ghibli treasure chord bloom (C5 + G5 + B5 + E6)
    chord = np.zeros(n, dtype=np.float64)
    s_ch = int(round(0.10 * sr))
    if s_ch < n:
        tc = np.arange(n - s_ch, dtype=np.float64) / float(sr)
        cenv = np.minimum(1.0, tc / 0.015) * np.exp(-2.8 * tc)
        for cf, camp in [(523.25, 0.20), (783.99, 0.18), (987.77, 0.16), (1318.51, 0.16)]:
            chord[s_ch:] += (0.78 * np.sin(math.tau * cf * tc) + 0.22 * np.sin(math.tau * cf * 2.0 * tc) * np.exp(-5.0 * tc)) * cenv * camp

    # 4. Rich cascading shower of 14 tinkling gold coins settling across the ground
    coins = np.zeros(n, dtype=np.float64)
    coin_times = [0.09, 0.15, 0.21, 0.27, 0.34, 0.41, 0.49, 0.57, 0.66, 0.76, 0.87, 0.99, 1.12, 1.26]
    coin_freqs = [3520.0, 4180.0, 4880.0, 3840.0, 5240.0, 4460.0, 3960.0, 5620.0, 4680.0, 3720.0, 5080.0, 4320.0, 4920.0, 4080.0]
    for idx, (ct, cf) in enumerate(zip(coin_times, coin_freqs)):
        c0 = int(round(ct * sr))
        if c0 >= n:
            continue
        tc = np.arange(n - c0, dtype=np.float64) / float(sr)
        camp = 0.22 * (1.0 - 0.045 * idx)
        cenv = np.minimum(1.0, tc / 0.0010) * np.exp(-(16.0 + 0.8 * idx) * tc)
        ring = (
            0.50 * np.sin(math.tau * cf * tc)
            + 0.30 * np.sin(math.tau * (cf * 1.48) * tc) * np.exp(-9.0 * tc)
            + 0.20 * np.sin(math.tau * (cf * 2.13) * tc) * np.exp(-15.0 * tc)
        )
        coins[c0:] += ring * cenv * camp

    core = sack_pop + air_pop + stars * 0.92 + chord * 0.84 + coins * 0.90
    out = core.copy()
    d1 = int(round(0.125 * sr))
    if d1 < n:
        out[d1:] += (stars[:-d1] + coins[:-d1] * 0.65) * 0.22

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_rune_spirit_lantern(dur=1.55, sr=BGM_SR):
    """44.1 kHz serene warm temple bell harmonic + gentle healing shimmer."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # 1. Warm hand-cast Studio Ghibli shrine bronze temple bell (D4 = 293.66 Hz)
    s_bell = int(round(0.015 * sr))
    bell = np.zeros(n, dtype=np.float64)
    if s_bell < n:
        tb = np.arange(n - s_bell, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tb / 0.006)
        # Authentic serene bell partials with gentle warm bronze beating (0.8 Hz)
        bell[s_bell:] = (
            0.44 * np.sin(math.tau * 293.66 * tb) * np.exp(-1.75 * tb)
            + 0.32 * np.sin(math.tau * 294.46 * tb) * np.exp(-1.85 * tb)
            + 0.26 * np.sin(math.tau * 587.33 * tb) * np.exp(-2.65 * tb)
            + 0.18 * np.sin(math.tau * 440.00 * tb) * np.exp(-2.30 * tb)
            + 0.12 * np.sin(math.tau * 880.00 * tb) * np.exp(-4.20 * tb)
            + 0.08 * np.sin(math.tau * 1174.66 * tb) * np.exp(-6.50 * tb)
        ) * att * 0.82

    # 2. Gentle warm healing spirit-lantern chord pad (D4 + A4 + F#5 + A5)
    pad_env = np.minimum(1.0, t / 0.18) * np.exp(-1.65 * np.maximum(0.0, t - 0.18))
    heal_pad = (
        0.30 * np.sin(math.tau * 293.66 * t)
        + 0.28 * np.sin(math.tau * 440.00 * t)
        + 0.24 * np.sin(math.tau * 739.99 * t)
        + 0.18 * np.sin(math.tau * 880.00 * t)
    ) * pad_env * 0.32

    # 3. Serene ascending healing shimmer chimes (D5 -> F#5 -> A5 -> D6 -> E6 -> F#6 -> A6)
    shimmer = np.zeros(n, dtype=np.float64)
    shim_notes = [
        (0.09, 587.33, 0.20),
        (0.18, 739.99, 0.20),
        (0.27, 880.00, 0.22),
        (0.37, 1174.66, 0.24),
        (0.47, 1318.51, 0.20),
        (0.58, 1479.98, 0.22),
        (0.70, 1760.00, 0.18),
    ]
    for st, freq, amp in shim_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.008) * np.exp(-3.2 * tc)
        ch = (
            0.68 * np.sin(math.tau * freq * tc)
            + 0.22 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-5.8 * tc)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * tc) * np.exp(-9.5 * tc)
        )
        shimmer[s0:] += ch * env * amp

    # Warm temple courtyard echo tail
    core = bell + heal_pad + shimmer * 0.88
    out = core.copy()
    for d_s, g in [(0.14, 0.24), (0.29, 0.13)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.04)
    fade_out = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 60 44.1 kHz FROST WYRM, STARFORGED ASCENSION & CAMPFIRE STEW SYNTHS
# ---------------------------------------------------------------------------
def gen_frost_wyrm_roar(dur=1.85, sr=BGM_SR):
    """44.1 kHz ethereal alpine glacier dragon roar + crystalline wind chimes + mountain reverb."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6001)

    # 1. Resonant alpine spirit-dragon vocalization (gliding FM roar: 138 -> 208 -> 96 Hz)
    f_roar = 138.0 + 70.0 * np.exp(-((t - 0.30) / 0.24) ** 2) - 44.0 * np.clip((t - 0.45) / 1.25, 0.0, 1.0)
    vib = 1.0 + 0.028 * np.sin(math.tau * 7.2 * t)
    ph = np.cumsum(math.tau * (f_roar * vib) / float(sr))
    fm_mod = 0.85 * np.sin(ph * 1.505) + 0.42 * np.sin(ph * 3.01)
    roar_env = np.minimum(1.0, t / 0.09) * np.exp(-1.55 * np.maximum(0.0, t - 0.32))
    dragon_body = (
        0.48 * np.sin(ph + 0.55 * fm_mod)
        + 0.30 * np.sin(ph * 2.0 + 0.35 * fm_mod)
        + 0.18 * np.sin(ph * 3.0) * np.exp(-1.2 * t)
        + 0.24 * np.sin(ph * 0.5)
    ) * roar_env * 0.72

    # 2. Airy alpine mountain wind rush (band-shaped noise sweeping cleanly with roar)
    raw_n = rng.uniform(-1.0, 1.0, size=n)
    wind_lo = _one_pole_lp(raw_n, 0.10)
    wind_hi = _one_pole_lp(raw_n, 0.38) - _one_pole_lp(raw_n, 0.06)
    wind_env = np.minimum(1.0, t / 0.14) * np.exp(-1.35 * np.maximum(0.0, t - 0.25))
    mountain_air = (wind_lo * 0.45 + wind_hi * 0.55) * wind_env * 0.36

    # 3. Crystalline glacier wind chimes shimmering over the roar (E6, B6, D#7, F#7, A7)
    chimes = np.zeros(n, dtype=np.float64)
    chime_specs = [
        (0.06, 1318.51, 0.22),
        (0.16, 1975.53, 0.20),
        (0.28, 2489.02, 0.18),
        (0.42, 2959.96, 0.16),
        (0.58, 3520.00, 0.14),
        (0.76, 2637.02, 0.15),
    ]
    for st, freq, amp in chime_specs:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        c_env = np.minimum(1.0, tc / 0.005) * np.exp(-3.4 * tc)
        chimes[s0:] += (
            0.70 * np.sin(math.tau * freq * tc)
            + 0.22 * np.sin(math.tau * (freq * 2.003) * tc) * np.exp(-6.0 * tc)
            + 0.08 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-8.5 * tc)
        ) * c_env * amp

    # 4. Airy alpine mountain canyon multi-tap reverb
    core = dragon_body + mountain_air + chimes * 0.90
    out = core.copy()
    for d_s, g in [(0.11, 0.30), (0.23, 0.20), (0.39, 0.12), (0.58, 0.07)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.12)
    fade_out = np.where(t > dur - 0.18, np.clip((dur - t) / 0.18, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_frost_wyrm_blizzard(dur=1.60, sr=BGM_SR):
    """44.1 kHz crisp sweeping glacial frost-nova burst + sparkling ice-crystal crackles + aurora wind swell."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6002)

    # 1. Crisp glacial frost-nova sub-burst punch (120 Hz -> 42 Hz)
    f_sub = 42.0 + 78.0 * np.exp(-12.0 * t)
    ph_sub = np.cumsum(math.tau * f_sub / float(sr))
    sub_burst = np.sin(ph_sub) * np.minimum(1.0, t / 0.006) * np.exp(-5.8 * t) * 0.62

    # 2. Sweeping glacial blizzard gust (dual-stage resonant icy air)
    wn = rng.uniform(-1.0, 1.0, size=n)
    gust_mid = _one_pole_lp(wn, 0.24) - _one_pole_lp(wn, 0.035)
    gust_crisp = wn - _one_pole_lp(wn, 0.42)
    gust_env = np.minimum(1.0, t / 0.04) * (0.45 + 0.55 * np.exp(-2.1 * t)) * np.exp(-1.55 * np.maximum(0.0, t - 0.28))
    blizzard_sweep = (gust_mid * 0.72 + gust_crisp * 0.42) * gust_env * 0.78

    # 3. Sparkling ice-crystal fracture crackles (18 crisp shimmering glass-shard bursts)
    crackles = np.zeros(n, dtype=np.float64)
    for k in range(18):
        st = 0.02 + k * 0.058 + float(rng.uniform(-0.015, 0.018))
        s0 = int(round(max(0.0, st) * sr))
        if s0 >= n:
            continue
        seg_n = min(n - s0, int(round(0.24 * sr)))
        tc = np.arange(seg_n, dtype=np.float64) / float(sr)
        f_ice = float(rng.uniform(2100.0, 5600.0))
        amp = float(rng.uniform(0.14, 0.30)) * math.exp(-0.9 * st)
        ic_env = np.minimum(1.0, tc / 0.002) * np.exp(-22.0 * tc)
        crackles[s0:s0 + seg_n] += (
            0.64 * np.sin(math.tau * f_ice * tc)
            + 0.26 * np.sin(math.tau * (f_ice * 1.414) * tc)
            + 0.10 * np.sin(math.tau * (f_ice * 2.31) * tc)
        ) * ic_env * amp

    # 4. Luminous aurora wind harmonic swell (D5 + A5 + E6 + F#6)
    aur_env = np.minimum(1.0, t / 0.22) * np.exp(-2.0 * np.maximum(0.0, t - 0.24))
    aurora_swell = (
        0.30 * np.sin(math.tau * 587.33 * t)
        + 0.26 * np.sin(math.tau * 880.00 * t)
        + 0.24 * np.sin(math.tau * 1318.51 * t)
        + 0.20 * np.sin(math.tau * 1479.98 * t)
    ) * aur_env * 0.30

    core = sub_burst + blizzard_sweep + crackles + aurora_swell
    out = core.copy()
    for d_s, g in [(0.09, 0.25), (0.21, 0.14)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.10)
    fade_out = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_forge_mythic_ascend(dur=2.10, sr=BGM_SR):
    """44.1 kHz celestial Laputa starforge harmonic chord + warm golden anvil resonance + shimmering chimes."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # 1. Warm golden master-blacksmith anvil strike at t=0.015s (rich bronze/steel ringing partials)
    anvil = np.zeros(n, dtype=np.float64)
    s_anv = int(round(0.015 * sr))
    if s_anv < n:
        ta = np.arange(n - s_anv, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, ta / 0.0025)
        anvil[s_anv:] = (
            0.38 * np.sin(math.tau * 587.33 * ta) * np.exp(-2.6 * ta)
            + 0.30 * np.sin(math.tau * 1174.66 * ta) * np.exp(-3.8 * ta)
            + 0.24 * np.sin(math.tau * 1760.00 * ta) * np.exp(-5.4 * ta)
            + 0.18 * np.sin(math.tau * 2793.83 * ta) * np.exp(-7.8 * ta)
            + 0.14 * np.sin(math.tau * 4186.01 * ta) * np.exp(-12.5 * ta)
            + 0.28 * np.sin(math.tau * 146.83 * ta) * np.exp(-6.2 * ta)
        ) * att * 0.78

    # 2. Celestial Laputa starforge major-9th harmonic chord bloom (D4 + A4 + E5 + F#5 + A5 + C#6)
    chord_env = np.minimum(1.0, np.maximum(0.0, t - 0.05) / 0.26) * np.exp(-1.15 * np.maximum(0.0, t - 0.38))
    chord_freqs = [(293.66, 0.28), (440.00, 0.25), (659.25, 0.22), (739.99, 0.22), (880.00, 0.18), (1108.73, 0.14)]
    star_chord = np.zeros(n, dtype=np.float64)
    for freq, amp in chord_freqs:
        star_chord += amp * (
            0.74 * np.sin(math.tau * freq * t)
            + 0.26 * np.sin(math.tau * (freq * 1.0025) * t)
        )
    star_chord *= chord_env * 0.42

    # 3. Shimmering ascending celestial chimes (D5 -> F#5 -> A5 -> C#6 -> E6 -> F#6 -> A6 -> D7)
    chimes = np.zeros(n, dtype=np.float64)
    asc_notes = [
        (0.08, 587.33, 0.22),
        (0.18, 739.99, 0.22),
        (0.28, 880.00, 0.24),
        (0.38, 1108.73, 0.23),
        (0.49, 1318.51, 0.25),
        (0.60, 1479.98, 0.26),
        (0.72, 1760.00, 0.25),
        (0.86, 2349.32, 0.28),
    ]
    for st, freq, amp in asc_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.005) * np.exp(-2.8 * tc)
        chimes[s0:] += (
            0.68 * np.sin(math.tau * freq * tc)
            + 0.22 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-5.0 * tc)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * tc) * np.exp(-8.5 * tc)
        ) * env * amp

    # Spacious Laputa sky-sanctuary hall reverb
    core = anvil + star_chord + chimes * 0.92
    out = core.copy()
    for d_s, g in [(0.13, 0.28), (0.27, 0.18), (0.45, 0.10)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.22, np.clip((dur - t) / 0.22, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_campfire_stew_simmer(dur=2.20, sr=BGM_SR):
    """44.1 kHz loop-friendly 2.2s cozy wooden cauldron stew gently bubbling + soft warm hearth crackles."""
    n = int(round(dur * sr))
    ov = int(round(0.28 * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6004)

    # 1. Warm seamless hearth ember hum + gentle broth simmer bed (crossfaded circularly for 0-click loop!)
    raw_bed = rng.uniform(-1.0, 1.0, size=n + ov)
    warm_lo = _one_pole_lp(_one_pole_lp(raw_bed, 0.055), 0.045)
    steam_hi = (_one_pole_lp(raw_bed, 0.30) - _one_pole_lp(raw_bed, 0.09)) * 0.42
    bed_full = warm_lo * 1.35 + steam_hi
    bed = bed_full[:n].copy()
    xf = np.linspace(0.0, 1.0, ov, dtype=np.float64)
    bed[:ov] = bed[:ov] * xf + bed_full[n:n + ov] * (1.0 - xf)
    # Exact integer-cycle cozy fire warmth modulation (phase-locked at t=0 and t=dur!)
    hearth_mod = 0.78 + 0.14 * np.sin(math.tau * 1.0 * t / dur) + 0.08 * np.sin(math.tau * 2.0 * t / dur + 0.9)
    out = bed * hearth_mod * 0.56

    # 2. Gentle cozy wooden cauldron stew bubbles (rising liquid plops wrapped seamlessly!)
    bubble_specs = [
        (0.08, 210.0, 480.0, 0.085, 0.34),
        (0.26, 295.0, 620.0, 0.068, 0.26),
        (0.41, 185.0, 420.0, 0.095, 0.38),
        (0.62, 260.0, 580.0, 0.072, 0.28),
        (0.79, 230.0, 515.0, 0.080, 0.32),
        (0.96, 330.0, 690.0, 0.062, 0.24),
        (1.14, 195.0, 445.0, 0.092, 0.36),
        (1.33, 275.0, 605.0, 0.070, 0.29),
        (1.52, 220.0, 490.0, 0.084, 0.33),
        (1.69, 315.0, 660.0, 0.065, 0.25),
        (1.86, 190.0, 430.0, 0.090, 0.35),
        (2.04, 255.0, 560.0, 0.074, 0.28),
    ]
    for st, f0, f1, b_dur, amp in bubble_specs:
        bn = int(round(b_dur * sr))
        tb = np.arange(bn, dtype=np.float64) / float(sr)
        p = tb / max(1e-4, b_dur)
        freq = f0 + (f1 - f0) * (p ** 1.45)
        ph = np.cumsum(math.tau * freq / float(sr))
        b_env = np.sin(math.pi * p) ** 1.35 * np.exp(-2.2 * p)
        bub = (0.78 * np.sin(ph) + 0.22 * np.sin(ph * 2.0) * (1.0 - p)) * b_env * amp
        _mix_wrap(out, int(round(st * sr)), bub)

    # 3. Soft warm birch-wood campfire crackles wrapped cleanly inside the 2.2s loop
    for k in range(14):
        st = (k + 0.35) * (dur / 14.0) + float(rng.uniform(-0.04, 0.04))
        cn = int(round(0.022 * sr))
        tc = np.arange(cn, dtype=np.float64) / float(sr)
        cr_n = rng.uniform(-1.0, 1.0, size=cn)
        cr_hp = cr_n - _one_pole_lp(cr_n, 0.35)
        cr = cr_hp * np.exp(-150.0 * tc) * float(rng.uniform(0.14, 0.28))
        _mix_wrap(out, int(round((st % dur) * sr)), cr)

    out = np.tanh(out * 1.05)
    out -= float(np.mean(out))
    return out


def gen_feast_buff_chime(dur=1.45, sr=BGM_SR):
    """44.1 kHz joyful warm Ghibli wooden marimba + Celtic harp comfort arpeggio for Hearty Stew Feast."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # 1. Warm Ghibli rosewood marimba melody (G4 -> B4 -> D5 -> G5 -> A5 -> B5)
    marimba = np.zeros(n, dtype=np.float64)
    mar_notes = [
        (0.015, 392.00, 0.36),  # G4
        (0.105, 493.88, 0.34),  # B4
        (0.195, 587.33, 0.36),  # D5
        (0.285, 783.99, 0.40),  # G5
        (0.395, 880.00, 0.34),  # A5
        (0.505, 987.77, 0.42),  # B5
    ]
    for st, freq, amp in mar_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tm = np.arange(n - s0, dtype=np.float64) / float(sr)
        # Rosewood marimba signature: warm fundamental + 4th harmonic wood-bar click!
        m_sig = (
            0.78 * np.sin(math.tau * freq * tm) * np.exp(-6.8 * tm)
            + 0.18 * np.sin(math.tau * (freq * 3.98) * tm) * np.exp(-26.0 * tm)
            + 0.08 * np.sin(math.tau * (freq * 2.0) * tm) * np.exp(-16.0 * tm)
        ) * np.minimum(1.0, tm / 0.003)
        marimba[s0:] += m_sig * amp

    # 2. Joyful sunlit Ghibli harp comfort arpeggio (G4 -> B4 -> D5 -> F#5 -> G5 -> B5 -> D6)
    harp = np.zeros(n, dtype=np.float64)
    harp_notes = [
        (0.04, 392.00, 0.24),
        (0.12, 493.88, 0.24),
        (0.20, 587.33, 0.25),
        (0.28, 739.99, 0.24),
        (0.36, 783.99, 0.28),
        (0.46, 987.77, 0.28),
        (0.56, 1174.66, 0.32),
    ]
    for st, freq, amp in harp_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        h_sig = (
            0.66 * np.sin(math.tau * freq * th) * np.exp(-2.8 * th)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-5.4 * th)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-9.2 * th)
        ) * np.minimum(1.0, th / 0.004)
        harp[s0:] += h_sig * amp

    # 3. Cozy sunlit hearth glow pad (G4 + D5 + B5)
    pad_env = np.minimum(1.0, np.maximum(0.0, t - 0.12) / 0.20) * np.exp(-2.2 * np.maximum(0.0, t - 0.34))
    pad = (
        0.38 * np.sin(math.tau * 392.00 * t)
        + 0.34 * np.sin(math.tau * 587.33 * t)
        + 0.28 * np.sin(math.tau * 987.77 * t)
    ) * pad_env * 0.24

    core = marimba + harp * 0.90 + pad
    out = core.copy()
    for d_s, g in [(0.12, 0.22), (0.25, 0.11)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 61 44.1 kHz DUNE SPHINX, KONPEITO STARFALL & OASIS SUN-SAIL SYNTHS
# ---------------------------------------------------------------------------
def gen_sphinx_sand_roar(dur=1.95, sr=BGM_SR):
    """44.1 kHz majestic warm desert sphinx roar layered with resonant brass horn & desert wind chimes."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6101)

    # 1. Majestic warm lion-owl desert sphinx vocal roar (gliding warm FM growl: 118 -> 184 -> 82 Hz)
    f_roar = 118.0 + 66.0 * np.exp(-((t - 0.34) / 0.28) ** 2) - 36.0 * np.clip((t - 0.50) / 1.30, 0.0, 1.0)
    vib = 1.0 + 0.025 * np.sin(math.tau * 6.4 * t)
    ph = np.cumsum(math.tau * (f_roar * vib) / float(sr))
    fm = 0.78 * np.sin(ph * 1.498) + 0.38 * np.sin(ph * 2.996)
    roar_env = np.minimum(1.0, t / 0.10) * np.exp(-1.42 * np.maximum(0.0, t - 0.36))
    sphinx_roar = (
        0.46 * np.sin(ph + 0.50 * fm)
        + 0.30 * np.sin(ph * 2.0 + 0.32 * fm)
        + 0.16 * np.sin(ph * 3.0) * np.exp(-1.3 * t)
        + 0.24 * np.sin(ph * 0.5)
    ) * roar_env * 0.68

    # 2. Resonant ancient golden desert brass horn fifth chord (D3 + A3 + D4 + F#4)
    horn_env = np.minimum(1.0, np.maximum(0.0, t - 0.04) / 0.16) * np.exp(-1.45 * np.maximum(0.0, t - 0.38))
    horn_freqs = [(146.83, 0.32), (220.00, 0.28), (293.66, 0.24), (369.99, 0.16)]
    brass_horn = np.zeros(n, dtype=np.float64)
    for freq, amp in horn_freqs:
        w = math.tau * freq * t
        brass_horn += amp * (
            0.54 * np.sin(w)
            + 0.28 * np.sin(2.0 * w) * np.exp(-0.9 * t)
            + 0.14 * np.sin(3.0 * w) * np.exp(-1.8 * t)
            + 0.06 * np.sin(4.0 * w) * np.exp(-2.8 * t)
        )
    brass_horn *= horn_env * 0.54

    # 3. Warm sweeping sandstone desert wind rush
    raw_n = rng.uniform(-1.0, 1.0, size=n)
    sand_lo = _one_pole_lp(raw_n, 0.085)
    sand_hi = _one_pole_lp(raw_n, 0.30) - _one_pole_lp(raw_n, 0.055)
    wind_env = np.minimum(1.0, t / 0.16) * np.exp(-1.28 * np.maximum(0.0, t - 0.30))
    desert_wind = (sand_lo * 0.52 + sand_hi * 0.48) * wind_env * 0.34

    # 4. Exotic sunlit desert brass wind chimes (D-Hijaz golden shimmer: D6, Eb6, F#6, A6, D7)
    chimes = np.zeros(n, dtype=np.float64)
    chime_specs = [
        (0.08, 1174.66, 0.20),
        (0.19, 1244.51, 0.18),
        (0.31, 1479.98, 0.21),
        (0.45, 1760.00, 0.22),
        (0.62, 2349.32, 0.18),
        (0.80, 1760.00, 0.15),
    ]
    for st, freq, amp in chime_specs:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        c_env = np.minimum(1.0, tc / 0.005) * np.exp(-3.1 * tc)
        chimes[s0:] += (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.002) * tc) * np.exp(-5.6 * tc)
            + 0.10 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-8.8 * tc)
        ) * c_env * amp

    # Warm desert canyon multi-tap reverb
    core = sphinx_roar + brass_horn + desert_wind + chimes * 0.88
    out = core.copy()
    for d_s, g in [(0.115, 0.28), (0.245, 0.18), (0.410, 0.11), (0.600, 0.06)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.10)
    fade_out = np.where(t > dur - 0.18, np.clip((dur - t) / 0.18, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_sphinx_solar_flare(dur=1.70, sr=BGM_SR):
    """44.1 kHz radiant golden sunbeam charge & booming solar-flare shockwave chime."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6102)

    # 1. Radiant golden sunbeam charge sweep (0.00s -> 0.34s rising harmonic shimmer)
    charge_mask = np.clip((0.36 - t) / 0.04, 0.0, 1.0)
    charge_p = np.clip(t / 0.34, 0.0, 1.0)
    f_chg = 240.0 + 740.0 * (charge_p ** 1.55)
    ph_chg = np.cumsum(math.tau * f_chg / float(sr))
    charge_env = np.minimum(1.0, t / 0.04) * (0.28 + 0.72 * charge_p) * charge_mask
    sun_charge = (
        0.62 * np.sin(ph_chg)
        + 0.26 * np.sin(2.0 * ph_chg)
        + 0.12 * np.sin(3.0 * ph_chg)
    ) * charge_env * 0.42

    # 2. Booming solar-flare shockwave sub-impact at t=0.30s (154 Hz -> 38 Hz)
    boom = np.zeros(n, dtype=np.float64)
    s_boom = int(round(0.30 * sr))
    if s_boom < n:
        tb = np.arange(n - s_boom, dtype=np.float64) / float(sr)
        f_sub = 38.0 + 116.0 * np.exp(-11.5 * tb)
        ph_sub = np.cumsum(math.tau * f_sub / float(sr))
        boom[s_boom:] = (
            0.78 * np.sin(ph_sub) * np.exp(-3.8 * tb)
            + 0.32 * np.sin(math.tau * 73.42 * tb) * np.exp(-3.2 * tb)
            + 0.22 * np.sin(math.tau * 110.00 * tb) * np.exp(-4.2 * tb)
        ) * np.minimum(1.0, tb / 0.005) * 0.78

    # 3. Radiant solar-flare air shockwave burst + golden crackle shimmer
    wn = rng.uniform(-1.0, 1.0, size=n)
    flare_mid = _one_pole_lp(wn, 0.20) - _one_pole_lp(wn, 0.030)
    flare_hi = wn - _one_pole_lp(wn, 0.34)
    flare_t = np.maximum(0.0, t - 0.30)
    flare_gate = np.where(t >= 0.30, np.minimum(1.0, flare_t / 0.012) * np.exp(-2.8 * flare_t), 0.0)
    solar_whoosh = (flare_mid * 0.80 + flare_hi * 0.35) * flare_gate * 0.65

    # 4. Radiant golden shockwave chime chord bloom (D5 + A5 + C#6 + F#6 + A6 + D7)
    chime = np.zeros(n, dtype=np.float64)
    flare_notes = [
        (0.31, 587.33, 0.26),
        (0.33, 880.00, 0.24),
        (0.36, 1108.73, 0.22),
        (0.40, 1479.98, 0.24),
        (0.45, 1760.00, 0.22),
        (0.51, 2349.32, 0.20),
    ]
    for st, freq, amp in flare_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.004) * np.exp(-2.9 * tc)
        chime[s0:] += (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-5.4 * tc)
            + 0.10 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-9.0 * tc)
        ) * env * amp

    core = sun_charge + boom + solar_whoosh + chime * 0.92
    out = core.copy()
    for d_s, g in [(0.105, 0.26), (0.225, 0.15)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.12)
    fade_out = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_starfall_event_chime(dur=2.15, sr=BGM_SR):
    """44.1 kHz magical Studio Ghibli celesta & harp falling-star cascade announcing Konpeito Starfall."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6103)

    # 1. Sweeping Studio Ghibli concert harp F-Lydian Maj9 arpeggio
    harp = np.zeros(n, dtype=np.float64)
    harp_notes = [
        (0.02, 349.23, 0.24),   # F4
        (0.09, 440.00, 0.24),   # A4
        (0.16, 523.25, 0.25),   # C5
        (0.23, 659.25, 0.26),   # E5
        (0.30, 783.99, 0.26),   # G5
        (0.38, 880.00, 0.26),   # A5
        (0.46, 1046.50, 0.28),  # C6
        (0.55, 1318.51, 0.26),  # E6
        (0.64, 1567.98, 0.24),  # G6
        (0.74, 2093.00, 0.26),  # C7
    ]
    for st, freq, amp in harp_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, th / 0.004) * np.exp(-2.35 * th)
        pluck = (
            0.66 * np.sin(math.tau * freq * th)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-4.8 * th)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-8.5 * th)
        )
        harp[s0:] += pluck * env * amp

    # 2. Sparkling falling-star celesta cascade twinkling across the sky
    celesta = np.zeros(n, dtype=np.float64)
    star_cascade = [
        (0.14, 2637.02, 0.20),
        (0.24, 2349.32, 0.19),
        (0.34, 2093.00, 0.21),
        (0.45, 3135.96, 0.20),
        (0.57, 2637.02, 0.22),
        (0.69, 2093.00, 0.21),
        (0.82, 3520.00, 0.19),
        (0.96, 3135.96, 0.18),
        (1.10, 2637.02, 0.17),
        (1.24, 2093.00, 0.20),
    ]
    for st, freq, amp in star_cascade:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.003) * np.exp(-3.4 * tc)
        celesta[s0:] += (
            0.68 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-6.2 * tc)
            + 0.08 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-10.0 * tc)
        ) * env * amp

    # 3. Dreamy starlight sky pad (F4 + C5 + A5 + E6) + soft falling-star breeze
    pad_env = np.minimum(1.0, np.maximum(0.0, t - 0.08) / 0.30) * np.exp(-1.15 * np.maximum(0.0, t - 0.45))
    sky_pad = np.zeros(n, dtype=np.float64)
    for freq, amp in [(349.23, 0.26), (523.25, 0.24), (880.00, 0.20), (1318.51, 0.16)]:
        sky_pad += amp * (0.60 * np.sin(math.tau * freq * t) + 0.40 * np.sin(math.tau * (freq * 1.0022) * t))
    sky_pad *= pad_env * 0.32

    wn = rng.uniform(-1.0, 1.0, size=n)
    breeze = (_one_pole_lp(wn, 0.18) - _one_pole_lp(wn, 0.04)) * np.sin(math.pi * np.clip(t / dur, 0.0, 1.0)) * 0.16

    core = harp * 0.88 + celesta * 0.86 + sky_pad + breeze
    out = core.copy()
    for d_s, g in [(0.145, 0.28), (0.310, 0.16), (0.490, 0.08)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.22, np.clip((dur - t) / 0.22, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_starfall_crystal_harvest(dur=1.25, sr=BGM_SR):
    """44.1 kHz crisp crystalline sugar-star chime & shimmering sparkle burst when harvesting a Konpeito meteor."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6104)

    # 1. Crisp Konpeito sugar-crystal snap transient at t=0.006s
    snap = np.zeros(n, dtype=np.float64)
    s_snap = int(round(0.006 * sr))
    if s_snap < n:
        ts = np.arange(n - s_snap, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, ts / 0.0014)
        snap[s_snap:] = (
            0.46 * np.sin(math.tau * 1760.00 * ts) * np.exp(-16.0 * ts)
            + 0.34 * np.sin(math.tau * 2637.02 * ts) * np.exp(-22.0 * ts)
            + 0.20 * np.sin(math.tau * 3520.00 * ts) * np.exp(-28.0 * ts)
        ) * att * 0.72

    # 2. Joyful ascending crystalline sugar-star chime arpeggio (C6 -> E6 -> G6 -> B6 -> C7 -> E7)
    chimes = np.zeros(n, dtype=np.float64)
    star_notes = [
        (0.015, 1046.50, 0.30),
        (0.070, 1318.51, 0.28),
        (0.125, 1567.98, 0.30),
        (0.180, 1975.53, 0.28),
        (0.240, 2093.00, 0.34),
        (0.305, 2637.02, 0.30),
    ]
    for st, freq, amp in star_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0022) * np.exp(-4.4 * tc)
        chimes[s0:] += (
            0.64 * np.sin(math.tau * freq * tc)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-7.2 * tc)
            + 0.10 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-12.0 * tc)
        ) * env * amp

    # 3. Shimmering sugar-star sparkle burst (14 high crystalline twinkles)
    sparkles = np.zeros(n, dtype=np.float64)
    for k in range(14):
        st = 0.04 + k * 0.052 + float(rng.uniform(-0.010, 0.010))
        s0 = int(round(max(0.0, st) * sr))
        if s0 >= n:
            continue
        seg_n = min(n - s0, int(round(0.22 * sr)))
        tc = np.arange(seg_n, dtype=np.float64) / float(sr)
        f_sp = float(rng.uniform(2600.0, 5600.0))
        amp = 0.18 * math.exp(-1.15 * st)
        sp_env = np.minimum(1.0, tc / 0.0015) * np.exp(-18.0 * tc)
        sparkles[s0:s0 + seg_n] += (
            0.70 * np.sin(math.tau * f_sp * tc)
            + 0.30 * np.sin(math.tau * (f_sp * 1.498) * tc) * np.exp(-12.0 * tc)
        ) * sp_env * amp

    # 4. Warm sweet Cmaj7 harvest glow chord (C5 + G5 + B5 + E6)
    chord_env = np.minimum(1.0, np.maximum(0.0, t - 0.06) / 0.04) * np.exp(-2.9 * np.maximum(0.0, t - 0.12))
    glow = (
        0.30 * np.sin(math.tau * 523.25 * t)
        + 0.26 * np.sin(math.tau * 783.99 * t)
        + 0.22 * np.sin(math.tau * 987.77 * t)
        + 0.22 * np.sin(math.tau * 1318.51 * t)
    ) * chord_env * 0.34

    core = snap + chimes * 0.90 + sparkles * 0.85 + glow
    out = core.copy()
    for d_s, g in [(0.105, 0.22), (0.220, 0.11)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_sun_sail_launch(dur=1.45, sr=BGM_SR):
    """44.1 kHz billowing canvas sail snap + uplifting warm desert wind-whoosh & harp flourish."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)
    rng = np.random.default_rng(6105)

    # 1. Billowing canvas sail snap + wooden mast thump at t=0.010s
    snap_ph = math.tau * (52.0 * t + (92.0 / 11.0) * (1.0 - np.exp(-11.0 * t)))
    sail_thump = np.sin(snap_ph) * np.minimum(1.0, t / 0.004) * np.exp(-7.2 * t) * 0.64
    wn = rng.uniform(-1.0, 1.0, size=n)
    cloth_snap = (_one_pole_lp(wn, 0.36) - _one_pole_lp(wn, 0.07)) * np.minimum(1.0, t / 0.003) * np.exp(-32.0 * t) * 1.55

    # 2. Uplifting warm desert wind-whoosh sweeping skyward
    low_air = _one_pole_lp(_one_pole_lp(wn, 0.065), 0.055)
    bright_air = _one_pole_lp(wn, 0.28) - _one_pole_lp(wn, 0.065)
    whoosh_env = np.minimum(1.0, np.maximum(0.0, t - 0.01) / 0.06) * np.exp(-2.15 * np.maximum(0.0, t - 0.14))
    wind_whoosh = (low_air * (1.25 - 0.45 * p) * 2.1 + bright_air * (0.40 + 1.05 * p) * 1.15) * whoosh_env * 0.68

    # Rising warm desert breeze flute-like harmonic glide
    glide_f = 280.0 + 620.0 * (p ** 1.12)
    glide_ph = np.cumsum(math.tau * glide_f / float(sr))
    glide = (0.72 * np.sin(glide_ph) + 0.28 * np.sin(1.5 * glide_ph)) * np.minimum(1.0, t / 0.05) * np.exp(-2.6 * t) * 0.24

    # 3. Uplifting golden Studio Ghibli desert harp flourish (D5 -> F#5 -> A5 -> B5 -> D6 -> F#6 -> A6 -> D7)
    harp = np.zeros(n, dtype=np.float64)
    harp_notes = [
        (0.05, 587.33, 0.24),
        (0.11, 739.99, 0.24),
        (0.17, 880.00, 0.25),
        (0.23, 987.77, 0.24),
        (0.30, 1174.66, 0.28),
        (0.38, 1479.98, 0.26),
        (0.46, 1760.00, 0.26),
        (0.55, 2349.32, 0.28),
    ]
    for st, freq, amp in harp_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, th / 0.004) * np.exp(-3.2 * th)
        harp[s0:] += (
            0.66 * np.sin(math.tau * freq * th)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-5.6 * th)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-9.5 * th)
        ) * env * amp

    core = sail_thump + cloth_snap + wind_whoosh + glide + harp * 0.90
    out = core.copy()
    for d_s, g in [(0.115, 0.22), (0.240, 0.11)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 62 44.1 kHz DUO SYNERGY, CLOCKTOWER, KORIKO & STARFORGED SYNTHESIZERS
# ---------------------------------------------------------------------------
def gen_duo_synergy_link(dur=1.45, sr=BGM_SR):
    """44.1 kHz warm Studio Ghibli harmonic harp & shimmering golden thread chime linking Duo partners."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6201)

    # 1. Warm Ghibli concert harp glissando in Dmaj9 (D4 -> A4 -> E5 -> F#5 -> A5 -> D6 -> E6 -> F#6 -> A6)
    harp = np.zeros(n, dtype=np.float64)
    harp_notes = [
        (0.015, 293.66, 0.24),
        (0.068, 440.00, 0.25),
        (0.120, 659.25, 0.26),
        (0.174, 739.99, 0.27),
        (0.228, 880.00, 0.28),
        (0.285, 1174.66, 0.30),
        (0.345, 1318.51, 0.28),
        (0.410, 1479.98, 0.28),
        (0.480, 1760.00, 0.30),
    ]
    for st, freq, amp in harp_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, th / 0.004) * np.exp(-2.8 * th)
        pluck = (
            0.66 * np.sin(math.tau * freq * th)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-5.4 * th)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-9.0 * th)
        )
        harp[s0:] += pluck * env * amp

    # 2. Shimmering golden spirit-thread harmonic chime sweeping smoothly from partner to partner
    thread_f = 587.33 + 587.33 * (1.0 - np.exp(-2.8 * t))
    thread_ph = np.cumsum(math.tau * thread_f / float(sr))
    thread_env = np.minimum(1.0, t / 0.09) * np.exp(-1.9 * np.maximum(0.0, t - 0.22))
    golden_thread = (
        0.52 * np.sin(thread_ph)
        + 0.28 * np.sin(1.5 * thread_ph + 0.4)
        + 0.20 * np.sin(2.003 * thread_ph)
    ) * thread_env * 0.30

    # 3. Delicate crystalline golden thread twinkles
    twinkles = np.zeros(n, dtype=np.float64)
    for k in range(10):
        st = 0.08 + k * 0.075 + float(rng.uniform(-0.012, 0.012))
        s0 = int(round(max(0.0, st) * sr))
        if s0 >= n:
            continue
        seg_n = min(n - s0, int(round(0.28 * sr)))
        tc = np.arange(seg_n, dtype=np.float64) / float(sr)
        f_tw = float(rng.choice([1760.0, 2093.0, 2349.32, 2637.02, 2959.96, 3520.0]))
        sp_env = np.minimum(1.0, tc / 0.002) * np.exp(-12.0 * tc)
        twinkles[s0:s0 + seg_n] += (
            0.70 * np.sin(math.tau * f_tw * tc)
            + 0.30 * np.sin(math.tau * (f_tw * 2.0) * tc) * np.exp(-8.0 * tc)
        ) * sp_env * 0.16

    # 4. Warm golden string pad bed (D4 + A4 + F#5)
    pad_env = np.minimum(1.0, t / 0.18) * np.exp(-1.8 * np.maximum(0.0, t - 0.36))
    pad = (
        0.36 * np.sin(math.tau * 293.66 * t)
        + 0.32 * np.sin(math.tau * 440.00 * t)
        + 0.22 * np.sin(math.tau * 739.99 * t)
        + 0.10 * np.sin(math.tau * 741.80 * t)
    ) * pad_env * 0.28

    core = harp * 0.90 + golden_thread + twinkles * 0.85 + pad
    out = core.copy()
    for d_s, g in [(0.115, 0.26), (0.245, 0.14)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_duo_synergy_burst(dur=1.85, sr=BGM_SR):
    """44.1 kHz uplifting celebratory orchestral celesta & warm brass surge when Duo Spirit Resonance activates."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # 1. Warm orchestral timpani & resonant bloom at onset
    timp_ph = math.tau * (73.42 * t + (68.0 / 12.0) * (1.0 - np.exp(-12.0 * t)))
    timpani = (
        0.74 * np.sin(timp_ph) + 0.26 * np.sin(1.5 * timp_ph) * np.exp(-7.0 * t)
    ) * np.minimum(1.0, t / 0.008) * np.exp(-4.6 * t) * 0.56

    # 2. Heroic uplifting Studio Ghibli French horn / brass swell (D4 -> A4 -> D5 -> F#5 -> A5)
    brass = np.zeros(n, dtype=np.float64)
    brass_chords = [
        (0.02, 0.55, [293.66, 440.00, 587.33, 739.99], 0.24),   # Dmaj
        (0.28, 0.65, [392.00, 493.88, 587.33, 880.00], 0.25),   # Gmaj9
        (0.56, 1.18, [293.66, 440.00, 587.33, 739.99, 880.00], 0.30),  # Heroic Dmaj resolution
    ]
    for st, cdur, freqs, amp in brass_chords:
        s0 = int(round(st * sr))
        seg_n = min(n - s0, int(round(cdur * sr)))
        if seg_n <= 0:
            continue
        tb = np.arange(seg_n, dtype=np.float64) / float(sr)
        b_env = np.minimum(1.0, tb / 0.085) * np.exp(-1.75 * np.maximum(0.0, tb - 0.16))
        vib = 1.0 + 0.0028 * np.sin(math.tau * 5.2 * tb)
        ch_sig = np.zeros(seg_n, dtype=np.float64)
        for f in freqs:
            ph = np.cumsum(math.tau * (f * vib) / float(sr))
            ch_sig += (
                0.56 * np.sin(ph)
                + 0.26 * np.sin(2.0 * ph) * (0.65 + 0.35 * np.minimum(1.0, tb / 0.10))
                + 0.12 * np.sin(3.0 * ph) * np.exp(-1.8 * tb)
                + 0.06 * np.sin(4.0 * ph) * np.exp(-3.2 * tb)
            )
        brass[s0:s0 + seg_n] += (ch_sig / float(len(freqs))) * b_env * amp

    # 3. Sparkling celebratory celesta fanfare arpeggio climbing brightly
    celesta = np.zeros(n, dtype=np.float64)
    cel_notes = [
        (0.03, 1174.66, 0.26),  # D6
        (0.11, 1479.98, 0.26),  # F#6
        (0.19, 1760.00, 0.28),  # A6
        (0.28, 1975.53, 0.26),  # B6
        (0.38, 2349.32, 0.32),  # D7
        (0.49, 2959.96, 0.30),  # F#7
        (0.60, 3520.00, 0.28),  # A7
        (0.74, 2349.32, 0.26),  # D7 warm echo
    ]
    for st, freq, amp in cel_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0025) * np.exp(-3.4 * tc)
        celesta[s0:] += (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-6.2 * tc)
            + 0.10 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-10.5 * tc)
        ) * env * amp

    # 4. Silky orchestral string halo on top
    str_env = np.minimum(1.0, np.maximum(0.0, t - 0.10) / 0.26) * np.exp(-1.45 * np.maximum(0.0, t - 0.58))
    strings = (
        0.34 * np.sin(math.tau * 587.33 * t)
        + 0.26 * np.sin(math.tau * 880.00 * t)
        + 0.22 * np.sin(math.tau * 1174.66 * t)
        + 0.18 * np.sin(math.tau * 1177.20 * t)
    ) * str_env * 0.26

    core = timpani + brass * 0.92 + celesta * 0.88 + strings
    out = core.copy()
    for d_s, g in [(0.130, 0.25), (0.275, 0.14), (0.430, 0.07)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.20, np.clip((dur - t) / 0.20, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_clocktower_chime(dur=2.45, sr=BGM_SR):
    """44.1 kHz rich warm bronze autumn clocktower bell Westminster-style Ghibli chime melody."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6203)

    # Classic warm Westminster-style 4-chime autumn belfry phrase: E5 -> C5 -> D5 -> G4 + deep bronze G3 hour toll
    bell_events = [
        (0.02, 659.25, 0.34, 1.85),   # E5
        (0.42, 523.25, 0.35, 1.80),   # C5
        (0.82, 587.33, 0.35, 1.85),   # D5
        (1.22, 392.00, 0.40, 1.45),   # G4
        (1.56, 196.00, 0.36, 1.25),   # Warm bronze G3 belfry toll
    ]
    bells = np.zeros(n, dtype=np.float64)
    # Realistic bronze church/clocktower bell partial ratios (hum, prime, minor-tierce, quint, nominal, superquint)
    partials = [
        (0.500, 0.36, 0.65),
        (1.000, 0.52, 1.00),
        (1.188, 0.24, 1.35),
        (1.500, 0.20, 1.70),
        (2.000, 0.28, 2.05),
        (2.756, 0.14, 3.10),
        (3.000, 0.09, 3.60),
    ]
    for st, f0, amp, dec_base in bell_events:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tb / 0.0045)
        sig = np.zeros(n - s0, dtype=np.float64)
        for ratio, w, d_mult in partials:
            # Subtle beating between twin bell modes creates authentic warm bronze shimmer
            f_p = f0 * ratio
            sig += w * (
                0.62 * np.sin(math.tau * f_p * tb)
                + 0.38 * np.sin(math.tau * (f_p * 1.0018) * tb)
            ) * np.exp(-dec_base * d_mult * tb)
        # Soft felt-wrapped bronze clapper strike transient
        clapper = np.sin(math.tau * (f0 * 3.45) * tb) * np.exp(-36.0 * tb) * 0.24
        bells[s0:] += (sig + clapper) * att * amp

    # Subtle gentle clockwork brass escapement tick-tock & warm autumn dusk breeze beneath the belfry
    ticks = np.zeros(n, dtype=np.float64)
    for tk_s, f_tk in [(0.22, 1980.0), (0.62, 1680.0), (1.02, 1980.0), (1.42, 1680.0)]:
        s0 = int(round(tk_s * sr))
        if s0 >= n:
            continue
        seg_n = min(n - s0, int(round(0.045 * sr)))
        tt = np.arange(seg_n, dtype=np.float64) / float(sr)
        ticks[s0:s0 + seg_n] += np.sin(math.tau * f_tk * tt) * np.exp(-95.0 * tt) * 0.14

    wn = rng.uniform(-1.0, 1.0, size=n)
    autumn_air = (_one_pole_lp(wn, 0.12) - _one_pole_lp(wn, 0.025)) * np.sin(math.pi * np.clip(t / dur, 0.0, 1.0)) * 0.11

    core = bells * 0.92 + ticks + autumn_air
    out = core.copy()
    for d_s, g in [(0.165, 0.28), (0.355, 0.16), (0.560, 0.08)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.24, np.clip((dur - t) / 0.24, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_koriko_sea_breeze(dur=1.95, sr=BGM_SR):
    """44.1 kHz gentle sunlit Mediterranean coastal bell & airy sea-breeze shimmer for Koriko Seaside Inn."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6204)

    # 1. Sunlit Koriko coastal shop/inn brass doorway bell (F5 -> A5 -> C6 -> G6 -> F6)
    bell = np.zeros(n, dtype=np.float64)
    bell_notes = [
        (0.04, 698.46, 0.26),   # F5
        (0.18, 880.00, 0.27),   # A5
        (0.32, 1046.50, 0.29),  # C6
        (0.49, 1567.98, 0.27),  # G6 (Lydian coastal sunbeam!)
        (0.68, 1396.91, 0.30),  # F6
    ]
    for st, freq, amp in bell_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tb / 0.003) * np.exp(-2.85 * tb)
        bell[s0:] += (
            0.60 * np.sin(math.tau * freq * tb)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tb) * np.exp(-4.6 * tb)
            + 0.11 * np.sin(math.tau * (freq * 2.756) * tb) * np.exp(-7.5 * tb)
            + 0.05 * np.sin(math.tau * (freq * 4.0) * tb) * np.exp(-12.0 * tb)
        ) * env * amp

    # 2. Gentle Mediterranean airy sea-breeze shimmer & distant soft wave sigh
    wn = rng.uniform(-1.0, 1.0, size=n)
    swell = np.sin(math.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.25
    sea_surf = _one_pole_lp(_one_pole_lp(wn, 0.045), 0.040) * swell * 0.42
    airy_breeze = (_one_pole_lp(wn, 0.24) - _one_pole_lp(wn, 0.055)) * swell * (0.72 + 0.28 * np.sin(math.tau * 1.15 * t)) * 0.28

    # 3. Warm coastal acoustic guitar / mandolin chord bloom (F4 + C5 + A5) + sunlit sea-glint sparkles
    guitar = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.08, 349.23, 0.20), (0.14, 523.25, 0.19), (0.20, 698.46, 0.18), (0.26, 880.00, 0.17)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tg = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tg / 0.004) * np.exp(-2.6 * tg)
        guitar[s0:] += (
            0.65 * np.sin(math.tau * freq * tg)
            + 0.25 * np.sin(math.tau * (freq * 2.0) * tg) * np.exp(-5.0 * tg)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * tg) * np.exp(-8.5 * tg)
        ) * env * amp

    glints = np.zeros(n, dtype=np.float64)
    for k in range(8):
        st = 0.22 + k * 0.15 + float(rng.uniform(-0.02, 0.02))
        s0 = int(round(max(0.0, st) * sr))
        if s0 >= n:
            continue
        seg_n = min(n - s0, int(round(0.24 * sr)))
        tc = np.arange(seg_n, dtype=np.float64) / float(sr)
        f_gl = float(rng.choice([2093.0, 2349.32, 2637.02, 2793.83, 3135.96]))
        glints[s0:s0 + seg_n] += np.sin(math.tau * f_gl * tc) * np.minimum(1.0, tc / 0.002) * np.exp(-11.0 * tc) * 0.12

    core = bell * 0.90 + sea_surf + airy_breeze + guitar * 0.72 + glints
    out = core.copy()
    for d_s, g in [(0.135, 0.25), (0.285, 0.13)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.22, np.clip((dur - t) / 0.22, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_starforged_hit_ring(dur=0.68, sr=BGM_SR):
    """44.1 kHz crisp crystalline Starforged weapon impact sparkle chime."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6205)

    # 1. Crisp metallic-crystal impact transient at t=0.0s
    wn = rng.uniform(-1.0, 1.0, size=n)
    ping_click = (_one_pole_lp(wn, 0.45) - _one_pole_lp(wn, 0.12)) * np.minimum(1.0, t / 0.0012) * np.exp(-65.0 * t) * 0.78
    anvil_tap = (
        0.54 * np.sin(math.tau * 1760.00 * t) * np.exp(-26.0 * t)
        + 0.30 * np.sin(math.tau * 2793.83 * t) * np.exp(-34.0 * t)
        + 0.16 * np.sin(math.tau * 4186.01 * t) * np.exp(-44.0 * t)
    ) * np.minimum(1.0, t / 0.0012) * 0.62

    # 2. Radiant crystalline Starforged harmonic chime ring (A5 + E6 + B6 + C#7 + E7)
    ring_env = np.minimum(1.0, t / 0.0022) * np.exp(-6.2 * t)
    crystal_ring = (
        0.34 * np.sin(math.tau * 880.00 * t)
        + 0.30 * np.sin(math.tau * 1318.51 * t) * np.exp(-1.2 * t)
        + 0.22 * np.sin(math.tau * 1975.53 * t) * np.exp(-2.4 * t)
        + 0.18 * np.sin(math.tau * 2217.46 * t) * np.exp(-3.2 * t)
        + 0.14 * np.sin(math.tau * 2637.02 * t) * np.exp(-4.5 * t)
    ) * ring_env * 0.68

    # 3. Starlight micro-sparkle cascade (6 crisp high twinkles)
    sparkles = np.zeros(n, dtype=np.float64)
    for k in range(6):
        st = 0.018 + k * 0.044
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        seg_n = min(n - s0, int(round(0.18 * sr)))
        tc = np.arange(seg_n, dtype=np.float64) / float(sr)
        f_sp = [2637.02, 3135.96, 3520.00, 4434.92, 5274.04, 3951.07][k]
        sparkles[s0:s0 + seg_n] += (
            0.72 * np.sin(math.tau * f_sp * tc)
            + 0.28 * np.sin(math.tau * (f_sp * 1.498) * tc) * np.exp(-14.0 * tc)
        ) * np.minimum(1.0, tc / 0.0012) * np.exp(-20.0 * tc) * (0.24 * math.exp(-2.2 * st))

    core = ping_click + anvil_tap + crystal_ring + sparkles
    out = core.copy()
    for d_s, g in [(0.068, 0.20), (0.145, 0.09)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 63 44.1 kHz SAKURA MOON-FESTIVAL & SPIRIT NIGHT-MARKET SYNTHESIZERS
# ---------------------------------------------------------------------------
def gen_night_market_bell(dur=1.45, sr=BGM_SR):
    """44.1 kHz cozy Japanese festival shopkeeper furin wind-chime bell & wooden hyoshigi clapper welcome."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6301)

    # 1. Crisp wooden hyoshigi festival clapper welcome pair (two resonant hardwood knocks)
    clappers = np.zeros(n, dtype=np.float64)
    wn = rng.uniform(-1.0, 1.0, size=n)
    wood_noise = _one_pole_lp(wn, 0.42) - _one_pole_lp(wn, 0.14)
    for st, amp, pitch_m in [(0.015, 0.56, 1.00), (0.145, 0.64, 1.08)]:
        s0 = int(round(st * sr))
        seg_n = min(n - s0, int(round(0.14 * sr)))
        if seg_n <= 0:
            continue
        tc = np.arange(seg_n, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tc / 0.0012)
        body = (
            0.46 * np.sin(math.tau * (940.0 * pitch_m) * tc) * np.exp(-34.0 * tc)
            + 0.34 * np.sin(math.tau * (1890.0 * pitch_m) * tc) * np.exp(-46.0 * tc)
            + 0.20 * np.sin(math.tau * (2840.0 * pitch_m) * tc) * np.exp(-62.0 * tc)
        )
        crack = wood_noise[s0:s0 + seg_n] * np.exp(-90.0 * tc) * 0.72
        clappers[s0:s0 + seg_n] += (body + crack) * att * amp

    # 2. Delicate shopkeeper furin wind-chime glass/bronze bell cadence (A5 -> D6 -> E6 -> F#6 -> A6)
    chimes = np.zeros(n, dtype=np.float64)
    bell_notes = [
        (0.055, 880.00, 0.24),
        (0.200, 1174.66, 0.30),
        (0.320, 1318.51, 0.28),
        (0.450, 1479.98, 0.26),
        (0.600, 1760.00, 0.32),
    ]
    for st, freq, amp in bell_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tb / 0.0022)
        shimmer = (
            0.54 * np.sin(math.tau * freq * tb) * np.exp(-2.8 * tb)
            + 0.24 * np.sin(math.tau * (freq * 1.0024) * tb) * np.exp(-3.1 * tb)
            + 0.14 * np.sin(math.tau * (freq * 2.756) * tb) * np.exp(-6.4 * tb)
            + 0.08 * np.sin(math.tau * (freq * 4.06) * tb) * np.exp(-10.5 * tb)
        )
        chimes[s0:] += shimmer * att * amp

    # 3. Warm cozy festival lantern evening breeze glow underneath
    breeze = (_one_pole_lp(wn, 0.16) - _one_pole_lp(wn, 0.035)) * np.sin(math.pi * np.clip(t / dur, 0.0, 1.0)) * 0.09
    warm_hum = (
        0.55 * np.sin(math.tau * 293.66 * t)
        + 0.45 * np.sin(math.tau * 440.00 * t)
    ) * np.minimum(1.0, t / 0.08) * np.exp(-2.6 * t) * 0.14

    core = clappers * 0.88 + chimes * 0.94 + breeze + warm_hum
    out = core.copy()
    for d_s, g in [(0.095, 0.22), (0.205, 0.11)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_festival_dango_heal(dur=1.55, sr=BGM_SR):
    """44.1 kHz warm nostalgic Ghibli pentatonic koto & glockenspiel comfort heal chime."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # 1. Warm Japanese pentatonic koto pluck cascade (D5 -> E5 -> F#5 -> A5 -> B5 -> D6 -> E6 -> F#6)
    koto = np.zeros(n, dtype=np.float64)
    koto_notes = [
        (0.015, 587.33, 0.25),
        (0.085, 659.25, 0.24),
        (0.155, 739.99, 0.26),
        (0.230, 880.00, 0.28),
        (0.310, 987.77, 0.26),
        (0.395, 1174.66, 0.30),
        (0.485, 1318.51, 0.27),
        (0.580, 1479.98, 0.29),
    ]
    for st, freq, amp in koto_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tk = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tk / 0.003)
        # Characteristic koto pluck brightness & subtle downward pitch settle
        ph = math.tau * freq * (tk + 0.012 * (1.0 - np.exp(-tk / 0.022)) * 0.022)
        pluck = (
            0.58 * np.sin(ph) * np.exp(-2.9 * tk)
            + 0.26 * np.sin(2.0 * ph) * np.exp(-5.4 * tk)
            + 0.11 * np.sin(3.0 * ph) * np.exp(-8.8 * tk)
            + 0.05 * np.sin(4.0 * ph) * np.exp(-13.0 * tk)
        )
        koto[s0:] += pluck * att * amp

    # 2. Sparkling comfort glockenspiel octave bells (D6 -> A6 -> D7 -> F#7)
    glock = np.zeros(n, dtype=np.float64)
    glock_notes = [
        (0.04, 1174.66, 0.20),
        (0.24, 1760.00, 0.22),
        (0.42, 2349.32, 0.26),
        (0.62, 2959.96, 0.24),
    ]
    for st, freq, amp in glock_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tg = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tg / 0.0018)
        bar = (
            0.70 * np.sin(math.tau * freq * tg) * np.exp(-3.4 * tg)
            + 0.22 * np.sin(math.tau * (freq * 2.756) * tg) * np.exp(-9.2 * tg)
            + 0.08 * np.sin(math.tau * (freq * 5.404) * tg) * np.exp(-16.0 * tg)
        )
        glock[s0:] += bar * att * amp

    # 3. Cozy warm comfort pad (D4 + A4 + F#5) gently blooming
    pad_env = np.minimum(1.0, t / 0.14) * np.exp(-1.75 * np.maximum(0.0, t - 0.32))
    pad = (
        0.38 * np.sin(math.tau * 293.66 * t)
        + 0.34 * np.sin(math.tau * 440.00 * t)
        + 0.28 * np.sin(math.tau * 739.99 * t)
    ) * pad_env * 0.26

    core = koto * 0.92 + glock * 0.86 + pad
    out = core.copy()
    for d_s, g in [(0.115, 0.24), (0.240, 0.13)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.18, np.clip((dur - t) / 0.18, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 66 44.1 kHz ELEMENTAL REACTION, PERFECT DODGE, FORGE & SPIRIT FOREST
# ---------------------------------------------------------------------------
def gen_elemental_reaction_burst(dur=0.52, sr=BGM_SR):
    """44.1 kHz shimmering crystal-steam harmonic chord + punchy fantasy boom."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266601)

    # 1. Punchy fantasy boom (sub-bass pitch drop + warm chest thump)
    boom_f = 42.0 + 128.0 * np.exp(-22.0 * t)
    boom_ph = np.cumsum(math.tau * boom_f / float(sr))
    boom = np.sin(boom_ph) * np.minimum(1.0, t / 0.004) * np.exp(-8.5 * t) * 0.62

    # 2. Pressurized crystal-steam burst sweep
    wn = rng.uniform(-1.0, 1.0, size=n)
    steam_band = _one_pole_lp(wn, 0.34) - _one_pole_lp(wn, 0.08)
    steam_env = np.minimum(1.0, t / 0.014) * np.exp(-7.2 * np.maximum(0.0, t - 0.04))
    steam = steam_band * steam_env * 0.44

    # 3. Shimmering crystal-steam harmonic chord (C5, G5, D6, E6, B6)
    chord = np.zeros(n, dtype=np.float64)
    partials = [
        (0.004, 523.25, 0.24, 5.5),
        (0.012, 783.99, 0.24, 5.2),
        (0.022, 1174.66, 0.26, 4.8),
        (0.036, 1318.51, 0.24, 4.5),
        (0.052, 1975.53, 0.20, 4.2),
    ]
    for st, freq, amp, dec in partials:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        c_env = np.minimum(1.0, tc / 0.003) * np.exp(-dec * tc)
        tone = (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 1.0022) * tc)
            + 0.10 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-9.0 * tc)
        )
        chord[s0:] += tone * c_env * amp

    core = boom + steam + chord
    out = core.copy()
    for d_s, g in [(0.075, 0.22), (0.165, 0.11)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_perfect_dodge_chime(dur=0.34, sr=BGM_SR):
    """44.1 kHz crisp Ghibli flute-wind whoosh + silver bell twinkle."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266602)

    # 1. Crisp flute-wind whoosh (rising airy silk sweep + soft ocarina breath)
    wn = rng.uniform(-1.0, 1.0, size=n)
    whoosh_band = _one_pole_lp(wn, 0.36) - _one_pole_lp(wn, 0.09)
    p = np.clip(t / 0.22, 0.0, 1.0)
    whoosh_env = (np.sin(math.pi * p) ** 1.15) * np.where(t <= 0.22, 1.0, np.exp(-16.0 * (t - 0.22)))
    flute_f = 460.0 + 780.0 * (p ** 0.85)
    flute_ph = np.cumsum(math.tau * flute_f / float(sr))
    flute_air = np.sin(flute_ph) * 0.18 * whoosh_env

    # 2. Silver bell twinkle (G5 -> B5 -> D6 -> G6)
    bells = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.020, 783.99, 0.24), (0.068, 987.77, 0.25), (0.116, 1174.66, 0.26), (0.162, 1567.98, 0.28)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tb / 0.002) * np.exp(-9.5 * tb)
        bell = (
            0.64 * np.sin(math.tau * freq * tb)
            + 0.24 * np.sin(math.tau * (freq * 1.0025) * tb)
            + 0.12 * np.sin(math.tau * (freq * 2.0) * tb) * np.exp(-14.0 * tb)
        )
        bells[s0:] += bell * env * amp

    out = whoosh_band * whoosh_env * 0.56 + flute_air + bells * 0.96
    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_forge_threat_alarm(dur=0.58, sr=BGM_SR):
    """44.1 kHz warm resonant bronze watchtower bell double-toll."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # Double bronze bell toll (D4 -> A4 warm watchtower warning)
    tolls = [
        (0.010, 293.66, 0.42),
        (0.235, 440.00, 0.48),
    ]
    for st, base_f, amp in tolls:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tb / 0.003)
        # Authentic bronze bell modal partials
        bell = (
            0.46 * np.sin(math.tau * base_f * tb) * np.exp(-4.2 * tb)
            + 0.24 * np.sin(math.tau * (base_f * 2.0) * tb) * np.exp(-5.8 * tb)
            + 0.14 * np.sin(math.tau * (base_f * 2.41) * tb) * np.exp(-7.5 * tb)
            + 0.10 * np.sin(math.tau * (base_f * 3.0) * tb) * np.exp(-9.0 * tb)
            + 0.06 * np.sin(math.tau * (base_f * 4.08) * tb) * np.exp(-13.0 * tb)
        )
        # Warm wooden mallet strike body
        mallet = np.sin(math.tau * (base_f * 0.5) * tb) * np.exp(-26.0 * tb) * 0.18
        out[s0:] += (bell + mallet) * att * amp

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.085, np.clip((dur - t) / 0.085, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_forge_stoke_bellows(dur=0.38, sr=BGM_SR):
    """44.1 kHz tactile leather bellows air rush + bright anvil spark ring."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266604)

    # 1. Leather bellows squeeze thump + surging hearth air rush
    wn = rng.uniform(-1.0, 1.0, size=n)
    bellows_air = _one_pole_lp(wn, 0.28) - _one_pole_lp(wn, 0.045)
    air_p = np.clip(t / 0.24, 0.0, 1.0)
    air_env = (np.sin(math.pi * air_p) ** 1.1) * np.where(t <= 0.24, 1.0, np.exp(-14.0 * (t - 0.24)))
    leather_thump = np.sin(math.tau * (95.0 - 38.0 * air_p) * t) * np.minimum(1.0, t / 0.004) * np.exp(-18.0 * t) * 0.28

    # 2. Bright anvil spark ring & ember pop at peak airflow
    sparks = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.115, 1174.66, 0.26), (0.140, 1760.00, 0.24), (0.175, 2637.02, 0.20)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        ts = np.arange(n - s0, dtype=np.float64) / float(sr)
        s_env = np.minimum(1.0, ts / 0.002) * np.exp(-10.5 * ts)
        ring = (
            0.62 * np.sin(math.tau * freq * ts)
            + 0.26 * np.sin(math.tau * (freq * 1.498) * ts)
            + 0.12 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-15.0 * ts)
        )
        sparks[s0:] += ring * s_env * amp

    out = bellows_air * air_env * 0.68 + leather_thump + sparks
    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_ambient_spirit_forest(dur=4.0, sr=BGM_SR):
    """4.0s seamless 44.1 kHz loop: tranquil Kodama woodland breeze, gentle bamboo rustle & soft wooden chimes."""
    n = int(round(dur * sr))
    ov = int(round(0.45 * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266605)

    # 1. Tranquil woodland canopy breeze + bamboo leaf rustle (extended by ov for zero loop seam)
    wn = rng.uniform(-1.0, 1.0, n + ov)
    breeze_lp = _one_pole_lp(wn, 0.036) - _one_pole_lp(wn, 0.005)
    bamboo_band = _one_pole_lp(wn, 0.30) - _one_pole_lp(wn, 0.12)

    t_ext = np.arange(n + ov, dtype=np.float64) / float(sr)
    breeze_swell = 0.60 + 0.26 * np.sin(math.tau * 1.0 * t_ext / dur) + 0.14 * np.sin(math.tau * 2.0 * t_ext / dur + 0.9)
    rustle_swell = 0.48 + 0.30 * np.sin(math.tau * 3.0 * t_ext / dur + 0.4) + 0.22 * np.sin(math.tau * 5.0 * t_ext / dur + 1.8)
    raw_air = breeze_lp * breeze_swell * 1.35 + bamboo_band * np.maximum(0.15, rustle_swell) * 0.32

    # Seamless crossfade tail into loop start
    air_loop = raw_air[:n].copy()
    xf = np.linspace(0.0, 1.0, ov, dtype=np.float64)
    air_loop[:ov] = air_loop[:ov] * xf + raw_air[n:n + ov] * (1.0 - xf)

    # 2. Integer-cycle tranquil woodland harmonic air pad (phase-locked at t=0 and t=dur!)
    pad_swell = 0.65 + 0.35 * np.sin(math.tau * 1.0 * t / dur)
    pad = (
        0.10 * np.sin(math.tau * 196.0 * t)
        + 0.07 * np.sin(math.tau * 293.66 * t + 0.4)
        + 0.04 * np.sin(math.tau * 392.0 * t + 1.1)
    ) * pad_swell

    # 3. Soft distant wooden Kodama chimes safely inside [0.55s, 3.35s] so loop wrap has zero click
    chimes = np.zeros(n, dtype=np.float64)
    wood_notes = [
        (0.68, 587.33, 0.16),
        (1.06, 783.99, 0.14),
        (2.28, 659.25, 0.15),
        (2.68, 880.00, 0.13),
    ]
    for st, freq, amp in wood_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tw = np.arange(n - s0, dtype=np.float64) / float(sr)
        w_env = np.minimum(1.0, tw / 0.006) * np.exp(-4.6 * tw)
        wood = (
            0.74 * np.sin(math.tau * freq * tw)
            + 0.18 * np.sin(math.tau * (freq * 2.0) * tw) * np.exp(-9.0 * tw)
            + 0.08 * np.sin(math.tau * (freq * 3.0) * tw) * np.exp(-14.0 * tw)
        )
        chimes[s0:] += wood * w_env * amp

    out = air_loop + pad + chimes
    out = np.tanh(out * 1.02)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 67 44.1 kHz AUTO-PICKUP, AREA DISENCHANT, SHOWDOWN, CLUTCH & WATER STEP
# ---------------------------------------------------------------------------
def gen_auto_pickup_chime(dur=0.19, sr=BGM_SR):
    """44.1 kHz airy wooden marimba-sparkle pickup pop (~0.19s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # Warm wooden marimba pop (G5 -> D6) with soft mallet knock & tiny celesta sparkle
    notes = [
        (0.004, 783.99, 0.44, 17.0),
        (0.052, 1174.66, 0.48, 15.0),
    ]
    for st, freq, amp, dec in notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tn = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tn / 0.0025)
        marimba = (
            0.72 * np.sin(math.tau * freq * tn) * np.exp(-dec * tn)
            + 0.18 * np.sin(math.tau * (freq * 3.98) * tn) * np.exp(-34.0 * tn)
            + 0.10 * np.sin(math.tau * (freq * 2.0) * tn) * np.exp(-22.0 * tn)
        )
        mallet = np.sin(math.tau * (freq * 0.42) * tn) * np.exp(-52.0 * tn) * 0.14
        out[s0:] += (marimba + mallet) * att * amp

    # Airy sparkle glint (D7 harmonic whisper)
    s_sp = int(round(0.068 * sr))
    if s_sp < n:
        ts = np.arange(n - s_sp, dtype=np.float64) / float(sr)
        spark = np.sin(math.tau * 2349.32 * ts) * np.minimum(1.0, ts / 0.002) * np.exp(-20.0 * ts) * 0.16
        out[s_sp:] += spark

    out = np.tanh(out * 1.04)
    fade_out = np.where(t > dur - 0.032, np.clip((dur - t) / 0.032, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_area_disenchant_sweep(dur=0.42, sr=BGM_SR):
    """44.1 kHz shimmering crystal-shard cascade chime (~0.42s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266702)

    # 1. Airy crystalline dust sweep
    wn = rng.uniform(-1.0, 1.0, size=n)
    dust_band = _one_pole_lp(wn, 0.42) - _one_pole_lp(wn, 0.14)
    dust_env = np.minimum(1.0, t / 0.025) * np.exp(-5.8 * np.maximum(0.0, t - 0.05))
    dust = dust_band * dust_env * 0.24

    # 2. Ascending crystal-shard cascade (D5 -> F#5 -> A5 -> C#6 -> E6 -> A6)
    chimes = np.zeros(n, dtype=np.float64)
    cascade = [
        (0.008, 587.33, 0.24),
        (0.052, 739.99, 0.25),
        (0.096, 880.00, 0.27),
        (0.140, 1108.73, 0.28),
        (0.184, 1318.51, 0.29),
        (0.228, 1760.00, 0.30),
    ]
    for st, freq, amp in cascade:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        c_env = np.minimum(1.0, tc / 0.002) * np.exp(-9.2 * tc)
        shard = (
            0.64 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 1.0024) * tc)
            + 0.12 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-13.0 * tc)
        )
        chimes[s0:] += shard * c_env * amp

    out = dust + chimes
    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_final_showdown_fanfare(dur=0.88, sr=BGM_SR):
    """44.1 kHz heroic Ghibli French-horn + taiko + warm brass bell sting (~0.88s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266703)
    out = np.zeros(n, dtype=np.float64)

    # 1. Taiko double strike (t=0.008s and t=0.145s)
    wn = rng.uniform(-1.0, 1.0, size=n)
    skin_lp = _one_pole_lp(wn, 0.18)
    for st, amp, f_hi, f_lo in [(0.008, 0.48, 128.0, 52.0), (0.145, 0.56, 142.0, 54.0)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        td = np.arange(n - s0, dtype=np.float64) / float(sr)
        df = f_lo + (f_hi - f_lo) * np.exp(-24.0 * td)
        dph = np.cumsum(math.tau * df / float(sr))
        body = np.sin(dph) * np.minimum(1.0, td / 0.003) * np.exp(-10.5 * td)
        slap = skin_lp[:n - s0] * np.exp(-38.0 * td) * 0.30
        out[s0:] += (body + slap) * amp

    # 2. Heroic Ghibli French-horn motif (D4 -> A4 -> D5 heroic fifth + octave swell)
    horns = [
        (0.020, 0.15, 293.66, 0.28),
        (0.165, 0.18, 440.00, 0.32),
        (0.320, 0.52, 587.33, 0.40),
        (0.320, 0.52, 293.66, 0.24),
    ]
    for st, hdur, freq, amp in horns:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        hlen = min(n - s0, int(round((hdur + 0.10) * sr)))
        th = np.arange(hlen, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, th / 0.028)
        rel = np.exp(-3.8 * np.maximum(0.0, th - hdur * 0.55))
        bright = 0.55 + 0.45 * np.minimum(1.0, th / 0.08)
        horn = (
            0.54 * np.sin(math.tau * freq * th)
            + 0.26 * bright * np.sin(math.tau * (freq * 2.0) * th)
            + 0.14 * bright * np.sin(math.tau * (freq * 3.0) * th)
            + 0.06 * bright * np.sin(math.tau * (freq * 4.0) * th)
        )
        out[s0:s0 + hlen] += horn * att * rel * amp

    # 3. Warm golden brass bell sting crowning the climax (t=0.33s, A5 + D6 shimmer)
    for st, bfreq, amp in [(0.330, 880.00, 0.26), (0.345, 1174.66, 0.24)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        b_env = np.minimum(1.0, tb / 0.003) * np.exp(-4.8 * tb)
        bell = (
            0.56 * np.sin(math.tau * bfreq * tb)
            + 0.26 * np.sin(math.tau * (bfreq * 2.0) * tb) * np.exp(-6.5 * tb)
            + 0.18 * np.sin(math.tau * (bfreq * 2.99) * tb) * np.exp(-9.0 * tb)
        )
        out[s0:] += bell * b_env * amp

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_chicken_clutch_heartbeat(dur=0.36, sr=BGM_SR):
    """44.1 kHz warm urgent double-pulse + light feather flutter (~0.36s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266704)
    out = np.zeros(n, dtype=np.float64)

    # 1. Warm urgent double heartbeat pulse (lub-dub at 0.012s & 0.145s)
    for st, f_hi, f_lo, amp in [(0.012, 86.0, 52.0, 0.62), (0.145, 96.0, 56.0, 0.54)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        bf = f_lo + (f_hi - f_lo) * np.exp(-26.0 * tb)
        bph = np.cumsum(math.tau * bf / float(sr))
        pulse = (
            0.78 * np.sin(bph)
            + 0.22 * np.sin(bph * 2.0) * np.exp(-22.0 * tb)
        ) * np.minimum(1.0, tb / 0.005) * np.exp(-15.5 * tb)
        out[s0:] += pulse * amp

    # 2. Light airy feather flutter (2 soft wing-rush puffs)
    wn = rng.uniform(-1.0, 1.0, size=n)
    feather_band = _one_pole_lp(wn, 0.30) - _one_pole_lp(wn, 0.09)
    flutter_env = (
        np.exp(-((t - 0.085) / 0.042) ** 2) * 0.24
        + np.exp(-((t - 0.225) / 0.048) ** 2) * 0.22
    )
    out += feather_band * flutter_env

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.045, np.clip((dur - t) / 0.045, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_footstep_water(dur=0.24, sr=BGM_SR):
    """44.1 kHz crisp shallow-water wading splash step (~0.24s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266705)

    # 1. Soft shallow water boot-dip thump
    dip_f = 50.0 + 75.0 * np.exp(-32.0 * t)
    dip_ph = np.cumsum(math.tau * dip_f / float(sr))
    dip = np.sin(dip_ph) * np.minimum(1.0, t / 0.003) * np.exp(-24.0 * t) * 0.30

    # 2. Crisp shallow splash spray (mid-high water noise burst)
    wn = rng.uniform(-1.0, 1.0, size=n)
    splash_band = _one_pole_lp(wn, 0.46) - _one_pole_lp(wn, 0.11)
    splash_env = np.minimum(1.0, t / 0.012) * np.exp(-13.5 * np.maximum(0.0, t - 0.02))
    splash = splash_band * splash_env * 0.65

    # 3. Tiny sparkling water droplet micro-blips
    drops = np.zeros(n, dtype=np.float64)
    for st, df0, df1, amp in [
        (0.035, 760.0, 1380.0, 0.16),
        (0.078, 920.0, 1650.0, 0.14),
        (0.118, 1120.0, 1980.0, 0.11),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        td = np.arange(n - s0, dtype=np.float64) / float(sr)
        f_cur = df0 + (df1 - df0) * np.minimum(1.0, td / 0.028)
        d_ph = np.cumsum(math.tau * f_cur / float(sr))
        drops[s0:] += np.sin(d_ph) * np.minimum(1.0, td / 0.0015) * np.exp(-42.0 * td) * amp

    out = dip + splash + drops
    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.035, np.clip((dur - t) / 0.035, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_sky_lantern_release(dur=2.15, sr=BGM_SR):
    """44.1 kHz ethereal ascending sky-lantern breeze swell with soft washi paper rustle & shimmering harmonic bells."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)
    rng = np.random.default_rng(6303)

    # 1. Soft washi paper rustle & warm lantern-flame updraft swell
    wn = rng.uniform(-1.0, 1.0, size=n)
    paper_band = _one_pole_lp(wn, 0.34) - _one_pole_lp(wn, 0.11)
    paper_env = np.minimum(1.0, t / 0.08) * np.exp(-2.6 * np.maximum(0.0, t - 0.18)) * (0.65 + 0.35 * np.sin(math.tau * 7.5 * t))
    paper_rustle = paper_band * paper_env * 0.34

    air_low = _one_pole_lp(_one_pole_lp(wn, 0.06), 0.05)
    air_mid = _one_pole_lp(wn, 0.22) - _one_pole_lp(wn, 0.055)
    breeze_env = (np.sin(math.pi * np.clip(p, 0.0, 1.0)) ** 1.15) * (0.45 + 0.55 * p)
    breeze_swell = (air_low * 1.55 + air_mid * (0.35 + 0.95 * p)) * breeze_env * 0.42

    # 2. Ethereal ascending sky-lantern breeze harmonic glide (D4 -> A4 -> D5 -> A5)
    glide_f = 293.66 + 446.33 * (p ** 1.18)
    glide_ph = np.cumsum(math.tau * glide_f / float(sr))
    glide_env = np.minimum(1.0, t / 0.22) * np.exp(-1.15 * np.maximum(0.0, t - 0.65))
    ethereal_glide = (
        0.54 * np.sin(glide_ph)
        + 0.28 * np.sin(1.5 * glide_ph + 0.3)
        + 0.18 * np.sin(2.002 * glide_ph)
    ) * glide_env * 0.28

    # 3. Shimmering harmonic sky-bells floating skyward as the lantern flock rises
    bells = np.zeros(n, dtype=np.float64)
    bell_seq = [
        (0.08, 1174.66, 0.22),  # D6
        (0.24, 1479.98, 0.24),  # F#6
        (0.41, 1760.00, 0.26),  # A6
        (0.59, 2217.46, 0.24),  # C#7
        (0.78, 2637.02, 0.26),  # E7
        (0.98, 2959.96, 0.25),  # F#7
        (1.20, 3520.00, 0.22),  # A7
    ]
    for st, freq, amp in bell_seq:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tb / 0.008)
        sh = (
            0.60 * np.sin(math.tau * freq * tb) * np.exp(-2.1 * tb)
            + 0.26 * np.sin(math.tau * (freq * 1.002) * tb) * np.exp(-2.4 * tb)
            + 0.14 * np.sin(math.tau * (freq * 2.0) * tb) * np.exp(-4.6 * tb)
        )
        bells[s0:] += sh * att * amp

    # 4. Warm golden night-sky string halo (D4 + A4 + E5 + F#5)
    halo_env = np.minimum(1.0, np.maximum(0.0, t - 0.15) / 0.35) * np.exp(-1.15 * np.maximum(0.0, t - 0.90))
    halo = (
        0.30 * np.sin(math.tau * 293.66 * t)
        + 0.28 * np.sin(math.tau * 440.00 * t)
        + 0.22 * np.sin(math.tau * 659.25 * t)
        + 0.20 * np.sin(math.tau * 739.99 * t)
    ) * halo_env * 0.25

    core = paper_rustle + breeze_swell + ethereal_glide + bells * 0.92 + halo
    out = core.copy()
    for d_s, g in [(0.145, 0.28), (0.310, 0.17), (0.490, 0.09)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.24, np.clip((dur - t) / 0.24, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_champion_streak_chime(dur=1.95, sr=BGM_SR):
    """44.1 kHz heroic celebratory Japanese taiko-and-brass victory streak fanfare for 3+ consecutive kills."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6304)
    wn = rng.uniform(-1.0, 1.0, size=n)
    stick_snap = _one_pole_lp(wn, 0.45) - _one_pole_lp(wn, 0.12)

    # 1. Celebratory Japanese Taiko triple-boom intro (don - don - DON!)
    taiko = np.zeros(n, dtype=np.float64)
    for st, f_base, amp in [(0.015, 76.0, 0.56), (0.190, 82.0, 0.52), (0.355, 73.42, 0.72)]:
        s0 = int(round(st * sr))
        seg_n = min(n - s0, int(round(0.60 * sr)))
        if seg_n <= 0:
            continue
        td = np.arange(seg_n, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, td / 0.004)
        ph = math.tau * (f_base * td + (78.0 / 16.0) * (1.0 - np.exp(-16.0 * td)))
        drum = (
            0.70 * np.sin(ph) * np.exp(-5.4 * td)
            + 0.22 * np.sin(1.58 * ph) * np.exp(-8.8 * td)
            + 0.08 * np.sin(2.35 * ph) * np.exp(-14.0 * td)
        )
        slap = stick_snap[s0:s0 + seg_n] * np.exp(-55.0 * td) * 0.48
        taiko[s0:s0 + seg_n] += (drum + slap) * att * amp

    # 2. Heroic celebratory brass fanfare chords (Dmaj -> Gmaj -> Amaj -> radiant Dmaj9!)
    brass = np.zeros(n, dtype=np.float64)
    brass_events = [
        (0.06, 0.44, [293.66, 440.00, 587.33], 0.24),
        (0.24, 0.44, [392.00, 493.88, 783.99], 0.26),
        (0.42, 0.48, [440.00, 554.37, 880.00], 0.28),
        (0.62, 1.25, [293.66, 440.00, 587.33, 739.99, 1174.66], 0.34),
    ]
    for st, cdur, freqs, amp in brass_events:
        s0 = int(round(st * sr))
        seg_n = min(n - s0, int(round(cdur * sr)))
        if seg_n <= 0:
            continue
        tb = np.arange(seg_n, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tb / 0.055) * np.exp(-1.55 * np.maximum(0.0, tb - 0.18))
        vib = 1.0 + 0.0032 * np.sin(math.tau * 5.4 * tb)
        sig = np.zeros(seg_n, dtype=np.float64)
        for f in freqs:
            ph = np.cumsum(math.tau * (f * vib) / float(sr))
            sig += (
                0.52 * np.sin(ph)
                + 0.28 * np.sin(2.0 * ph) * (0.68 + 0.32 * np.minimum(1.0, tb / 0.08))
                + 0.14 * np.sin(3.0 * ph) * np.exp(-1.5 * tb)
                + 0.06 * np.sin(4.0 * ph) * np.exp(-2.8 * tb)
            )
        brass[s0:s0 + seg_n] += (sig / float(len(freqs))) * env * amp

    # 3. Golden victory streak festival chime cascade on top
    chimes = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [
        (0.36, 1174.66, 0.24),
        (0.48, 1479.98, 0.26),
        (0.60, 1760.00, 0.28),
        (0.72, 2349.32, 0.32),
        (0.86, 2959.96, 0.28),
        (1.02, 3520.00, 0.24),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0022) * np.exp(-3.1 * tc)
        chimes[s0:] += (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-5.8 * tc)
            + 0.10 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-9.8 * tc)
        ) * env * amp

    core = taiko * 0.90 + brass * 0.94 + chimes * 0.86
    out = core.copy()
    for d_s, g in [(0.125, 0.25), (0.265, 0.14), (0.420, 0.07)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.09)
    fade_out = np.where(t > dur - 0.20, np.clip((dur - t) / 0.20, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_festival_taiko_flourish(dur=1.15, sr=BGM_SR):
    """44.1 kHz crisp upbeat double-tap festival taiko drum roll & wooden bachi clack flourish."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6305)
    wn = rng.uniform(-1.0, 1.0, size=n)
    snap_band = _one_pole_lp(wn, 0.48) - _one_pole_lp(wn, 0.15)

    out_core = np.zeros(n, dtype=np.float64)
    # Upbeat Japanese matsuri rhythm: don - don - ka-ka - DON! (skin hits + crisp rim wooden clacks)
    skin_hits = [
        (0.015, 84.0, 0.62, 7.2),
        (0.145, 92.0, 0.56, 7.6),
        (0.415, 86.0, 0.58, 7.4),
        (0.545, 74.0, 0.86, 4.6),
    ]
    for st, f0, amp, dec in skin_hits:
        s0 = int(round(st * sr))
        seg_n = min(n - s0, int(round(0.55 * sr)))
        if seg_n <= 0:
            continue
        td = np.arange(seg_n, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, td / 0.003)
        ph = math.tau * (f0 * td + (88.0 / 20.0) * (1.0 - np.exp(-20.0 * td)))
        drum = (
            0.72 * np.sin(ph) * np.exp(-dec * td)
            + 0.20 * np.sin(1.56 * ph) * np.exp(-(dec * 1.55) * td)
            + 0.08 * np.sin(2.42 * ph) * np.exp(-(dec * 2.2) * td)
        )
        slap = snap_band[s0:s0 + seg_n] * np.exp(-68.0 * td) * 0.55
        out_core[s0:s0 + seg_n] += (drum + slap) * att * amp

    # Crisp wooden bachi rim clacks (fuchi / hyoshigi double-tap)
    rim_clacks = [
        (0.255, 1.00, 0.54),
        (0.335, 1.12, 0.62),
        (0.680, 1.18, 0.42),
    ]
    for st, pm, amp in rim_clacks:
        s0 = int(round(st * sr))
        seg_n = min(n - s0, int(round(0.12 * sr)))
        if seg_n <= 0:
            continue
        tc = np.arange(seg_n, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tc / 0.001)
        wood = (
            0.48 * np.sin(math.tau * (1120.0 * pm) * tc) * np.exp(-42.0 * tc)
            + 0.34 * np.sin(math.tau * (2180.0 * pm) * tc) * np.exp(-56.0 * tc)
            + 0.18 * np.sin(math.tau * (3320.0 * pm) * tc) * np.exp(-74.0 * tc)
        )
        click = snap_band[s0:s0 + seg_n] * np.exp(-98.0 * tc) * 0.80
        out_core[s0:s0 + seg_n] += (wood + click) * att * amp

    # Bright celebratory matsuri kane brass bell accent on finale hit (t=0.545s)
    k_s0 = int(round(0.545 * sr))
    if k_s0 < n:
        tk = np.arange(n - k_s0, dtype=np.float64) / float(sr)
        k_env = np.minimum(1.0, tk / 0.002) * np.exp(-4.5 * tk)
        kane = (
            0.55 * np.sin(math.tau * 1174.66 * tk)
            + 0.30 * np.sin(math.tau * 2349.32 * tk) * np.exp(-3.5 * tk)
            + 0.15 * np.sin(math.tau * 3240.00 * tk) * np.exp(-7.5 * tk)
        ) * k_env * 0.32
        out_core[k_s0:] += kane

    out = out_core.copy()
    for d_s, g in [(0.088, 0.20), (0.185, 0.10)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += out_core[:-d] * g

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 64 44.1 kHz AERIAL SKY-GLIDER RINGS, WISHING WELL & SKY-AMBUSH SYNTHESIZERS
# ---------------------------------------------------------------------------
def gen_sky_ring_chime(dur=1.35, sr=BGM_SR):
    """44.1 kHz sparkling ascending Laputa wind-chime arpeggio + airy glider boost whoosh."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)
    rng = np.random.default_rng(6401)

    # 1. Airy glider boost whoosh (sweeping high-sky breeze passing through an aerial ring)
    wn = rng.uniform(-1.0, 1.0, size=n)
    whoosh_low = _one_pole_lp(wn, 0.18) - _one_pole_lp(wn, 0.04)
    whoosh_hi = _one_pole_lp(wn, 0.48) - _one_pole_lp(wn, 0.16)
    whoosh_env = np.minimum(1.0, t / 0.045) * np.exp(-2.8 * np.maximum(0.0, t - 0.12))
    glide_sweep_f = 280.0 + 620.0 * (1.0 - np.exp(-3.4 * t))
    glide_ph = np.cumsum(math.tau * glide_sweep_f / float(sr))
    whoosh = (whoosh_low * 0.95 + whoosh_hi * (0.55 + 0.75 * p) + 0.16 * np.sin(glide_ph)) * whoosh_env * 0.56

    # 2. Sparkling ascending Laputa wind-chime arpeggio (E6 -> G#6 -> B6 -> E7 -> F#7 -> G#7)
    chimes = np.zeros(n, dtype=np.float64)
    notes = [
        (0.010, 1318.51, 0.28),
        (0.085, 1661.22, 0.27),
        (0.160, 1975.53, 0.30),
        (0.240, 2637.02, 0.34),
        (0.325, 2959.96, 0.28),
        (0.415, 3322.44, 0.25),
    ]
    for st, freq, amp in notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tc / 0.0018)
        bell = (
            0.62 * np.sin(math.tau * freq * tc) * np.exp(-3.0 * tc)
            + 0.24 * np.sin(math.tau * (freq * 1.0022) * tc) * np.exp(-3.4 * tc)
            + 0.14 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-8.5 * tc)
        )
        chimes[s0:] += bell * att * amp

    # 3. Warm crystalline Laputa levitation chord shimmer (E5 + B5 + G#6)
    chord_env = np.minimum(1.0, t / 0.05) * np.exp(-2.1 * np.maximum(0.0, t - 0.15))
    chord = (
        0.38 * np.sin(math.tau * 659.25 * t)
        + 0.34 * np.sin(math.tau * 987.77 * t)
        + 0.28 * np.sin(math.tau * 1661.22 * t)
    ) * chord_env * 0.20

    core = whoosh + chimes * 0.96 + chord
    out = core.copy()
    for d_s, g in [(0.095, 0.24), (0.205, 0.12)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_sky_course_fanfare(dur=1.95, sr=BGM_SR):
    """44.1 kHz joyful celebratory flute-and-harp Sky-Ace triumph fanfare on 3-ring combo."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # 1. Rippling celestial harp arpeggio cascade (E4 -> B4 -> E5 -> G#5 -> B5 -> E6 -> G#6 -> B6)
    harp = np.zeros(n, dtype=np.float64)
    harp_notes = [
        (0.015, 329.63, 0.22),
        (0.075, 493.88, 0.23),
        (0.135, 659.25, 0.26),
        (0.195, 830.61, 0.26),
        (0.260, 987.77, 0.28),
        (0.325, 1318.51, 0.30),
        (0.395, 1661.22, 0.28),
        (0.470, 1975.53, 0.28),
    ]
    for st, freq, amp in harp_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, th / 0.004)
        pluck = (
            0.58 * np.sin(math.tau * freq * th) * np.exp(-2.1 * th)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-4.2 * th)
            + 0.11 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-7.0 * th)
            + 0.05 * np.sin(math.tau * (freq * 4.0) * th) * np.exp(-10.5 * th)
        )
        harp[s0:] += pluck * att * amp

    # 2. Joyful Sky-Ace ocarina/flute triumph melody (B5 -> E6 -> F#6 -> G#6 -> B6!)
    flute = np.zeros(n, dtype=np.float64)
    mel = [
        (0.08, 0.16, 987.77, 0.26),
        (0.23, 0.16, 1318.51, 0.28),
        (0.38, 0.16, 1479.98, 0.28),
        (0.53, 0.28, 1661.22, 0.32),
        (0.79, 0.92, 1975.53, 0.35),
    ]
    for st, mdur, freq, amp in mel:
        s0 = int(round(st * sr))
        seg_n = min(n - s0, int(round(mdur * sr)))
        if seg_n <= 0:
            continue
        tf = np.arange(seg_n, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tf / 0.025) * np.exp(-1.5 * np.maximum(0.0, tf - mdur * 0.45))
        vib = 1.0 + 0.0042 * np.sin(math.tau * 5.8 * tf)
        ph = np.cumsum(math.tau * (freq * vib) / float(sr))
        tone = (
            0.70 * np.sin(ph)
            + 0.20 * np.sin(2.0 * ph) * np.exp(-1.4 * tf)
            + 0.10 * np.sin(3.0 * ph) * np.exp(-2.8 * tf)
        )
        flute[s0:s0 + seg_n] += tone * env * amp

    # 3. Sparkling high celesta & warm triumphant Eadd9 string bed
    celesta = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.54, 2637.02, 0.24), (0.68, 3322.44, 0.26), (0.82, 3951.07, 0.28)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.002) * np.exp(-3.0 * tc)
        celesta[s0:] += (0.72 * np.sin(math.tau * freq * tc) + 0.28 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-6.0 * tc)) * env * amp

    pad_env = np.minimum(1.0, np.maximum(0.0, t - 0.10) / 0.18) * np.exp(-1.45 * np.maximum(0.0, t - 0.72))
    pad = (
        0.32 * np.sin(math.tau * 329.63 * t)
        + 0.28 * np.sin(math.tau * 493.88 * t)
        + 0.22 * np.sin(math.tau * 659.25 * t)
        + 0.18 * np.sin(math.tau * 739.99 * t)
    ) * pad_env * 0.24

    core = harp * 0.92 + flute * 0.96 + celesta * 0.85 + pad
    out = core.copy()
    for d_s, g in [(0.125, 0.26), (0.265, 0.15), (0.410, 0.08)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.07)
    fade_out = np.where(t > dur - 0.22, np.clip((dur - t) / 0.22, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_wishing_well_toss(dur=1.35, sr=BGM_SR):
    """44.1 kHz crisp metallic gold coin flip, bright splash plink & watery cavern shimmer."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6403)

    # 1. Crisp metallic gold coin flip ring + spin shimmer (t=0.01s..0.28s)
    coin_seg_n = min(n, int(round(0.45 * sr)))
    tc = np.arange(coin_seg_n, dtype=np.float64) / float(sr)
    coin_att = np.minimum(1.0, tc / 0.0008)
    spin_mod = 0.72 + 0.28 * np.sin(math.tau * 26.0 * tc)
    coin_sig = (
        0.44 * np.sin(math.tau * 2637.0 * tc) * np.exp(-9.5 * tc)
        + 0.34 * np.sin(math.tau * 4186.0 * tc) * np.exp(-12.0 * tc)
        + 0.22 * np.sin(math.tau * 6320.0 * tc) * np.exp(-16.0 * tc)
    ) * coin_att * spin_mod * 0.62
    coin = np.zeros(n, dtype=np.float64)
    coin[:coin_seg_n] = coin_sig

    # 2. Bright splash plink & rising bubble chirp when coin hits deep spring water (t=0.23s)
    splash = np.zeros(n, dtype=np.float64)
    sp0 = int(round(0.23 * sr))
    if sp0 < n:
        ts = np.arange(n - sp0, dtype=np.float64) / float(sr)
        # Water bubble pitch rise (classic crisp stone-well plop: 540Hz -> 1380Hz)
        bub_f = 540.0 + 840.0 * (1.0 - np.exp(-26.0 * ts))
        bub_ph = np.cumsum(math.tau * bub_f / float(sr))
        bub = np.sin(bub_ph) * np.minimum(1.0, ts / 0.003) * np.exp(-18.0 * ts) * 0.68

        # Crisp filtered water splash droplets
        wn = rng.uniform(-1.0, 1.0, size=n - sp0)
        drop_n = _one_pole_lp(wn, 0.44) - _one_pole_lp(wn, 0.14)
        splash_env = np.minimum(1.0, ts / 0.004) * np.exp(-10.5 * ts)
        splash[sp0:] += bub + drop_n * splash_env * 0.42

        # Secondary dainty droplet plink at t=0.36s
        dp0 = int(round(0.36 * sr))
        if dp0 < n:
            td = np.arange(n - dp0, dtype=np.float64) / float(sr)
            df = 820.0 + 760.0 * (1.0 - np.exp(-28.0 * td))
            dph = np.cumsum(math.tau * df / float(sr))
            splash[dp0:] += np.sin(dph) * np.minimum(1.0, td / 0.002) * np.exp(-22.0 * td) * 0.34

    # 3. Watery stone-well cavern shimmer (echoing harmonic water bells: G5 -> D6 -> B6)
    cavern = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.25, 783.99, 0.20), (0.37, 1174.66, 0.22), (0.50, 1975.53, 0.18)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tw = np.arange(n - s0, dtype=np.float64) / float(sr)
        wenv = np.minimum(1.0, tw / 0.010) * np.exp(-3.0 * tw)
        cavern[s0:] += (0.68 * np.sin(math.tau * freq * tw) + 0.32 * np.sin(math.tau * (freq * 1.5) * tw) * np.exp(-5.0 * tw)) * wenv * amp

    core = coin + splash + cavern
    out = core.copy()
    # Stone-well acoustic reflections
    for d_s, g in [(0.115, 0.28), (0.245, 0.17), (0.390, 0.09)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_wishing_well_blessing(dur=1.85, sr=BGM_SR):
    """44.1 kHz warm magical Kodama crystal bell & harp blessing chord for Omikuji fortune."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # 1. Gentle wooden-crystal Kodama spirit bell knocks (hollow resonant chimes: C6 -> G6 -> D7)
    kodama = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.015, 1046.50, 0.28), (0.095, 1567.98, 0.26), (0.175, 2349.32, 0.24)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tk = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tk / 0.0025) * np.exp(-4.2 * tk)
        kodama[s0:] += (
            0.62 * np.sin(math.tau * freq * tk)
            + 0.26 * np.sin(math.tau * (freq * 1.995) * tk) * np.exp(-6.5 * tk)
            + 0.12 * np.sin(math.tau * (freq * 3.01) * tk) * np.exp(-11.0 * tk)
        ) * env * amp

    # 2. Warm magical Ghibli harp blessing sweep (C5 -> E5 -> G5 -> B5 -> D6 -> G6 -> C7)
    harp = np.zeros(n, dtype=np.float64)
    harp_seq = [
        (0.14, 523.25, 0.24),
        (0.21, 659.25, 0.24),
        (0.28, 783.99, 0.26),
        (0.36, 987.77, 0.26),
        (0.44, 1174.66, 0.28),
        (0.53, 1567.98, 0.28),
        (0.63, 2093.00, 0.30),
    ]
    for st, freq, amp in harp_seq:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, th / 0.004)
        pluck = (
            0.62 * np.sin(math.tau * freq * th) * np.exp(-2.0 * th)
            + 0.25 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-4.4 * th)
            + 0.13 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-8.0 * th)
        )
        harp[s0:] += pluck * att * amp

    # 3. Shimmering high crystal omikuji chime halo & warm Cmaj9 blessing pad
    crystal_s0 = int(round(0.48 * sr))
    crystal = np.zeros(n, dtype=np.float64)
    if crystal_s0 < n:
        tc = np.arange(n - crystal_s0, dtype=np.float64) / float(sr)
        cenv = np.minimum(1.0, tc / 0.004) * np.exp(-2.2 * tc)
        crystal[crystal_s0:] = (
            0.46 * np.sin(math.tau * 2637.02 * tc)
            + 0.34 * np.sin(math.tau * 3135.96 * tc)
            + 0.20 * np.sin(math.tau * 4186.01 * tc)
        ) * cenv * 0.22

    pad_env = np.minimum(1.0, t / 0.16) * np.exp(-1.55 * np.maximum(0.0, t - 0.55))
    pad = (
        0.34 * np.sin(math.tau * 261.63 * t)
        + 0.28 * np.sin(math.tau * 392.00 * t)
        + 0.22 * np.sin(math.tau * 493.88 * t)
        + 0.16 * np.sin(math.tau * 587.33 * t)
    ) * pad_env * 0.26

    core = kodama + harp * 0.94 + crystal + pad
    out = core.copy()
    for d_s, g in [(0.135, 0.27), (0.285, 0.16), (0.450, 0.08)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.22, np.clip((dur - t) / 0.22, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_sky_ambush_strike(dur=0.85, sr=BGM_SR):
    """44.1 kHz crisp slicing wind-gust impact chime for a Sky-Drop Ambush (+12% DMG) hit."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6405)

    # 1. Fast rushing aerial dive wind-slice (1900Hz -> 240Hz)
    wn = rng.uniform(-1.0, 1.0, size=n)
    wind_hi = _one_pole_lp(wn, 0.58) - _one_pole_lp(wn, 0.18)
    wind_env = np.minimum(1.0, t / 0.008) * np.exp(-9.5 * t)
    slash_f = 240.0 + 1680.0 * np.exp(-16.0 * t)
    slash_ph = np.cumsum(math.tau * slash_f / float(sr))
    wind_slice = (0.62 * np.sin(slash_ph) + 0.38 * wind_hi) * wind_env * 0.64

    # 2. Crisp impact thump punch on landing strike (t=0.025s)
    thump = np.zeros(n, dtype=np.float64)
    t0 = int(round(0.020 * sr))
    if t0 < n:
        tp = np.arange(n - t0, dtype=np.float64) / float(sr)
        th_f = 68.0 + 145.0 * np.exp(-28.0 * tp)
        th_ph = np.cumsum(math.tau * th_f / float(sr))
        thump[t0:] = np.sin(th_ph) * np.minimum(1.0, tp / 0.002) * np.exp(-11.5 * tp) * 0.68

    # 3. Sharp heroic Laputa crystal-steel bonus impact chime (A5 + E6 + C#7)
    chime = np.zeros(n, dtype=np.float64)
    c0 = int(round(0.025 * sr))
    if c0 < n:
        tc = np.arange(n - c0, dtype=np.float64) / float(sr)
        c_att = np.minimum(1.0, tc / 0.0015)
        chime[c0:] = (
            0.44 * np.sin(math.tau * 880.00 * tc) * np.exp(-4.8 * tc)
            + 0.34 * np.sin(math.tau * 1318.51 * tc) * np.exp(-5.4 * tc)
            + 0.22 * np.sin(math.tau * 2217.46 * tc) * np.exp(-6.8 * tc)
        ) * c_att * 0.56

    core = wind_slice + thump + chime
    out = core.copy()
    for d_s, g in [(0.065, 0.20), (0.145, 0.10)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.09)
    fade_out = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 65 44.1 kHz TACTILE COMBAT FEEDBACK, HEAVY LANDING & DUO RESCUE SYNTHS
# ---------------------------------------------------------------------------
def gen_armor_break_shatter(dur=0.92, sr=BGM_SR):
    """44.1 kHz ultra-satisfying crystalline glass-shatter + bright harmonic chime."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6501)

    # 1. Crisp shield-rupture impact punch (210 Hz -> 56 Hz) + sharp crystal crack noise
    punch_ph = math.tau * (56.0 * t + (154.0 / 26.0) * (1.0 - np.exp(-26.0 * t)))
    sub_hit = np.sin(punch_ph) * np.minimum(1.0, t / 0.0014) * np.exp(-16.0 * t) * 0.66
    wn = rng.uniform(-1.0, 1.0, size=n)
    glass_hp = wn - _one_pole_lp(wn, 0.30)
    glass_mid = _one_pole_lp(wn, 0.44) - _one_pole_lp(wn, 0.10)
    crack_burst = (glass_hp * 0.92 + glass_mid * 0.72) * np.minimum(1.0, t / 0.0009) * np.exp(-14.5 * t) * 0.62

    # 2. Cascading crystalline glass shards tinkling outward (12 staggered inharmonic pings)
    shards = np.zeros(n, dtype=np.float64)
    shard_specs = [
        (0.004, 2489.02, 0.28), (0.012, 3322.44, 0.25), (0.022, 4186.01, 0.24),
        (0.036, 2093.00, 0.22), (0.052, 4978.03, 0.20), (0.070, 2959.96, 0.20),
        (0.092, 3729.31, 0.18), (0.118, 4434.92, 0.15), (0.148, 2637.02, 0.14),
        (0.185, 3520.00, 0.12), (0.228, 5274.04, 0.10), (0.280, 3135.96, 0.08),
    ]
    for st, freq, amp in shard_specs:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        ts = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, ts / 0.0012) * np.exp(-13.5 * ts)
        sig = (
            0.55 * np.sin(math.tau * freq * ts)
            + 0.29 * np.sin(math.tau * (freq * 1.414) * ts) * np.exp(-7.5 * ts)
            + 0.16 * np.sin(math.tau * (freq * 2.18) * ts) * np.exp(-13.0 * ts)
        )
        shards[s0:] += sig * env * amp

    # 3. Bright harmonic confirm chime punching cleanly through combat mix (D6 -> F#6 -> A6 -> D7)
    chime = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [
        (0.015, 1174.66, 0.28),
        (0.042, 1479.98, 0.28),
        (0.072, 1760.00, 0.32),
        (0.105, 2349.32, 0.34),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0018) * np.exp(-4.4 * tc)
        bell = (
            0.64 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-6.2 * tc)
            + 0.12 * np.sin(math.tau * (freq * 3.0) * tc) * np.exp(-10.5 * tc)
        )
        chime[s0:] += bell * env * amp

    core = sub_hit + crack_burst + shards * 0.94 + chime * 0.96
    out = core.copy()
    for d_s, g in [(0.068, 0.22), (0.148, 0.11)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.12)
    fade_out = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_chicken_knockdown_pop(dur=0.78, sr=BGM_SR):
    """44.1 kHz playful crisp feather-poof & cheerful comedic chicken pop-cluck."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6502)

    # 1. Playful crisp cork/bubble transform POP (200 -> 560 Hz elastic pitch snap) + airy feather poof
    pop_len = min(n, int(round(0.08 * sr)))
    tp = np.arange(pop_len, dtype=np.float64) / float(sr)
    pop_f = 200.0 + 360.0 * (1.0 - np.exp(-52.0 * tp))
    pop_ph = np.cumsum(math.tau * pop_f / float(sr))
    pop_sig = np.zeros(n, dtype=np.float64)
    pop_sig[:pop_len] = np.sin(pop_ph) * np.minimum(1.0, tp / 0.0018) * np.exp(-38.0 * tp) * 0.85

    wn = rng.uniform(-1.0, 1.0, size=n)
    poof_band = _one_pole_lp(wn, 0.42) - _one_pole_lp(wn, 0.12)
    poof_env = np.minimum(1.0, np.maximum(0.0, t - 0.006) / 0.008) * np.exp(-15.0 * t)
    feather_poof = poof_band * poof_env * 0.58

    # 2. Cheerful comedic chicken double pop-cluck ("bawk-BAWK!")
    clucks = np.zeros(n, dtype=np.float64)
    for st, cdur, f_lo, f_hi, amp in [
        (0.045, 0.105, 640.0, 960.0, 0.56),
        (0.165, 0.145, 560.0, 1080.0, 0.68),
    ]:
        s0 = int(round(st * sr))
        seg_n = min(n - s0, int(round(cdur * sr)))
        if seg_n <= 0:
            continue
        tc = np.arange(seg_n, dtype=np.float64) / float(sr)
        p = tc / max(0.01, cdur)
        arch = np.sin(math.pi * np.clip(p, 0.0, 1.0))
        warble = 1.0 + 0.065 * np.sin(math.tau * 34.0 * tc)
        cf = (f_lo + (f_hi - f_lo) * (arch ** 0.85)) * warble
        cph = np.cumsum(math.tau * cf / float(sr))
        cenv = np.minimum(1.0, tc / 0.006) * np.exp(-4.8 * tc) * (0.45 + 0.55 * arch)
        nasal = (
            0.54 * np.sin(cph)
            + 0.28 * np.sin(2.0 * cph + 0.4)
            + 0.18 * np.sin(3.0 * cph)
        )
        clucks[s0:s0 + seg_n] += nasal * cenv * amp

    # 3. Light joyful pizzicato sparkle triad confirming the knockdown (G5 -> B5 -> D6)
    sparkle = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.08, 783.99, 0.20), (0.15, 987.77, 0.22), (0.22, 1174.66, 0.26)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tk = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tk / 0.0025) * np.exp(-6.4 * tk)
        sparkle[s0:] += (0.70 * np.sin(math.tau * freq * tk) + 0.30 * np.sin(math.tau * freq * 2.0 * tk) * np.exp(-8.0 * tk)) * env * amp

    core = pop_sig + feather_poof + clucks + sparkle
    out = core.copy()
    d1 = int(round(0.075 * sr))
    if d1 < n:
        out[d1:] += core[:-d1] * 0.16

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_heavy_landing_thud(dur=0.46, sr=BGM_SR):
    """44.1 kHz grounded soft earthy boot-thump + grassy rustle for high drops."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(6503)

    # 1. Dual-boot grounded earthy turf thumps (primary heel impact + quick trailing boot settle)
    boots = np.zeros(n, dtype=np.float64)
    for st, f_hi, f_lo, dec, amp in [
        (0.000, 134.0, 42.0, 14.5, 0.88),
        (0.036, 112.0, 48.0, 18.0, 0.52),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        b_ph = math.tau * (f_lo * tb + ((f_hi - f_lo) / 22.0) * (1.0 - np.exp(-22.0 * tb)))
        thump = np.sin(b_ph) * np.minimum(1.0, tb / 0.0028) * np.exp(-dec * tb)
        body = np.sin(math.tau * (f_lo * 1.85) * tb) * np.minimum(1.0, tb / 0.003) * np.exp(-(dec * 1.45) * tb) * 0.32
        boots[s0:] += (thump + body) * amp

    # 2. Soft grassy meadow rustle & earthy turf crunch
    wn = rng.uniform(-1.0, 1.0, size=n)
    dirt_low = _one_pole_lp(wn, 0.14) - _one_pole_lp(wn, 0.03)
    grass_hi = _one_pole_lp(wn, 0.42) - _one_pole_lp(wn, 0.14)
    rustle_env = np.minimum(1.0, t / 0.006) * np.exp(-10.5 * t)
    grass_rustle = (dirt_low * 0.95 + grass_hi * 0.55) * rustle_env * 0.56

    # Tiny natural turf/leaf scatter grains
    for gt in [0.045, 0.095, 0.155]:
        g0 = int(round(gt * sr))
        glen = min(n - g0, int(round(0.025 * sr)))
        if glen > 0:
            tg = np.arange(glen, dtype=np.float64) / float(sr)
            gn = rng.uniform(-1.0, 1.0, size=glen)
            boots[g0:g0 + glen] += (_one_pole_lp(gn, 0.40) - _one_pole_lp(gn, 0.12)) * np.exp(-75.0 * tg) * 0.24

    out = np.tanh((boots + grass_rustle) * 1.12)
    fade_out = np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_camera_shoulder_whoosh(dur=0.14, sr=BGM_SR):
    """44.1 kHz ultra-subtle 0.14s silky air-swish when swapping camera shoulder."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)
    rng = np.random.default_rng(6504)

    # Silky smooth bell-curved air swish (zero harsh attack click, ultra-soft spectral contour)
    wn = rng.uniform(-1.0, 1.0, size=n)
    air_soft = _one_pole_lp(wn, 0.24) - _one_pole_lp(wn, 0.06)
    air_sheen = _one_pole_lp(wn, 0.40) - _one_pole_lp(wn, 0.16)
    env = (np.sin(math.pi * np.clip(p, 0.0, 1.0)) ** 1.35)
    sweep_f = 340.0 + 180.0 * np.sin(math.pi * np.clip(p, 0.0, 1.0))
    sweep_ph = np.cumsum(math.tau * sweep_f / float(sr))
    tonal_silk = np.sin(sweep_ph) * 0.14

    out = (air_soft * 0.90 + air_sheen * (0.28 + 0.34 * np.sin(math.pi * p)) + tonal_silk) * env
    out = np.tanh(out * 1.02)
    out -= float(np.mean(out))
    return out


def gen_duo_auto_rescue_chime(dur=1.45, sr=BGM_SR):
    """44.1 kHz warm reassuring harp-and-bell chime when Duo-Bot Partner auto-triggers defensive Spirit Resonance."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)

    # 1. Warm reassuring Fmaj9 Ghibli harp sweep (F4 -> A4 -> C5 -> E5 -> G5 -> C6)
    harp = np.zeros(n, dtype=np.float64)
    harp_seq = [
        (0.012, 349.23, 0.24),
        (0.068, 440.00, 0.24),
        (0.125, 523.25, 0.27),
        (0.185, 659.25, 0.27),
        (0.248, 783.99, 0.28),
        (0.315, 1046.50, 0.30),
    ]
    for st, freq, amp in harp_seq:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, th / 0.004)
        pluck = (
            0.60 * np.sin(math.tau * freq * th) * np.exp(-2.2 * th)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-4.6 * th)
            + 0.14 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-8.2 * th)
        )
        harp[s0:] += pluck * att * amp

    # 2. Reassuring guardian spirit bells (C6 -> G6 -> C7)
    bells = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.16, 1046.50, 0.26), (0.31, 1567.98, 0.28), (0.46, 2093.00, 0.26)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tb / 0.003) * np.exp(-2.6 * tb)
        bell = (
            0.62 * np.sin(math.tau * freq * tb)
            + 0.26 * np.sin(math.tau * (freq * 1.0018) * tb)
            + 0.12 * np.sin(math.tau * (freq * 2.0) * tb) * np.exp(-5.0 * tb)
        )
        bells[s0:] += bell * env * amp

    # 3. Warm protective Fmaj7 harmonic pad halo (F4 + C5 + A5)
    pad_env = np.minimum(1.0, t / 0.12) * np.exp(-1.75 * np.maximum(0.0, t - 0.35))
    pad = (
        0.36 * np.sin(math.tau * 349.23 * t)
        + 0.34 * np.sin(math.tau * 523.25 * t)
        + 0.30 * np.sin(math.tau * 880.00 * t)
    ) * pad_env * 0.24

    core = harp * 0.94 + bells * 0.90 + pad
    out = core.copy()
    for d_s, g in [(0.115, 0.24), (0.245, 0.13)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.18, np.clip((dur - t) / 0.18, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 66 44.1 kHz ELEMENTAL REACTION, PERFECT DODGE, FORGE & SPIRIT FOREST
# ---------------------------------------------------------------------------
def gen_elemental_reaction_burst(dur=0.52, sr=BGM_SR):
    """44.1 kHz shimmering crystal-steam harmonic chord + punchy fantasy boom."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266601)

    # 1. Punchy fantasy boom (sub-bass pitch drop + warm chest thump)
    boom_f = 42.0 + 128.0 * np.exp(-22.0 * t)
    boom_ph = np.cumsum(math.tau * boom_f / float(sr))
    boom = np.sin(boom_ph) * np.minimum(1.0, t / 0.004) * np.exp(-8.5 * t) * 0.62

    # 2. Pressurized crystal-steam burst sweep
    wn = rng.uniform(-1.0, 1.0, size=n)
    steam_band = _one_pole_lp(wn, 0.34) - _one_pole_lp(wn, 0.08)
    steam_env = np.minimum(1.0, t / 0.014) * np.exp(-7.2 * np.maximum(0.0, t - 0.04))
    steam = steam_band * steam_env * 0.44

    # 3. Shimmering crystal-steam harmonic chord (C5, G5, D6, E6, B6)
    chord = np.zeros(n, dtype=np.float64)
    partials = [
        (0.004, 523.25, 0.24, 5.5),
        (0.012, 783.99, 0.24, 5.2),
        (0.022, 1174.66, 0.26, 4.8),
        (0.036, 1318.51, 0.24, 4.5),
        (0.052, 1975.53, 0.20, 4.2),
    ]
    for st, freq, amp, dec in partials:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        c_env = np.minimum(1.0, tc / 0.003) * np.exp(-dec * tc)
        tone = (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 1.0022) * tc)
            + 0.10 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-9.0 * tc)
        )
        chord[s0:] += tone * c_env * amp

    core = boom + steam + chord
    out = core.copy()
    for d_s, g in [(0.075, 0.22), (0.165, 0.11)]:
        d = int(round(d_s * sr))
        if d < n:
            out[d:] += core[:-d] * g

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_perfect_dodge_chime(dur=0.34, sr=BGM_SR):
    """44.1 kHz crisp Ghibli flute-wind whoosh + silver bell twinkle."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266602)

    # 1. Crisp flute-wind whoosh (rising airy silk sweep + soft ocarina breath)
    wn = rng.uniform(-1.0, 1.0, size=n)
    whoosh_band = _one_pole_lp(wn, 0.36) - _one_pole_lp(wn, 0.09)
    p = np.clip(t / 0.22, 0.0, 1.0)
    whoosh_env = (np.sin(math.pi * p) ** 1.15) * np.where(t <= 0.22, 1.0, np.exp(-16.0 * (t - 0.22)))
    flute_f = 460.0 + 780.0 * (p ** 0.85)
    flute_ph = np.cumsum(math.tau * flute_f / float(sr))
    flute_air = np.sin(flute_ph) * 0.18 * whoosh_env

    # 2. Silver bell twinkle (G5 -> B5 -> D6 -> G6)
    bells = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.020, 783.99, 0.24), (0.068, 987.77, 0.25), (0.116, 1174.66, 0.26), (0.162, 1567.98, 0.28)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tb / 0.002) * np.exp(-9.5 * tb)
        bell = (
            0.64 * np.sin(math.tau * freq * tb)
            + 0.24 * np.sin(math.tau * (freq * 1.0025) * tb)
            + 0.12 * np.sin(math.tau * (freq * 2.0) * tb) * np.exp(-14.0 * tb)
        )
        bells[s0:] += bell * env * amp

    out = whoosh_band * whoosh_env * 0.56 + flute_air + bells * 0.96
    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_forge_threat_alarm(dur=0.58, sr=BGM_SR):
    """44.1 kHz warm resonant bronze watchtower bell double-toll."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # Double bronze bell toll (D4 -> A4 warm watchtower warning)
    tolls = [
        (0.010, 293.66, 0.42),
        (0.235, 440.00, 0.48),
    ]
    for st, base_f, amp in tolls:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tb / 0.003)
        # Authentic bronze bell modal partials
        bell = (
            0.46 * np.sin(math.tau * base_f * tb) * np.exp(-4.2 * tb)
            + 0.24 * np.sin(math.tau * (base_f * 2.0) * tb) * np.exp(-5.8 * tb)
            + 0.14 * np.sin(math.tau * (base_f * 2.41) * tb) * np.exp(-7.5 * tb)
            + 0.10 * np.sin(math.tau * (base_f * 3.0) * tb) * np.exp(-9.0 * tb)
            + 0.06 * np.sin(math.tau * (base_f * 4.08) * tb) * np.exp(-13.0 * tb)
        )
        # Warm wooden mallet strike body
        mallet = np.sin(math.tau * (base_f * 0.5) * tb) * np.exp(-26.0 * tb) * 0.18
        out[s0:] += (bell + mallet) * att * amp

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.085, np.clip((dur - t) / 0.085, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_forge_stoke_bellows(dur=0.38, sr=BGM_SR):
    """44.1 kHz tactile leather bellows air rush + bright anvil spark ring."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266604)

    # 1. Leather bellows squeeze thump + surging hearth air rush
    wn = rng.uniform(-1.0, 1.0, size=n)
    bellows_air = _one_pole_lp(wn, 0.28) - _one_pole_lp(wn, 0.045)
    air_p = np.clip(t / 0.24, 0.0, 1.0)
    air_env = (np.sin(math.pi * air_p) ** 1.1) * np.where(t <= 0.24, 1.0, np.exp(-14.0 * (t - 0.24)))
    leather_thump = np.sin(math.tau * (95.0 - 38.0 * air_p) * t) * np.minimum(1.0, t / 0.004) * np.exp(-18.0 * t) * 0.28

    # 2. Bright anvil spark ring & ember pop at peak airflow
    sparks = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.115, 1174.66, 0.26), (0.140, 1760.00, 0.24), (0.175, 2637.02, 0.20)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        ts = np.arange(n - s0, dtype=np.float64) / float(sr)
        s_env = np.minimum(1.0, ts / 0.002) * np.exp(-10.5 * ts)
        ring = (
            0.62 * np.sin(math.tau * freq * ts)
            + 0.26 * np.sin(math.tau * (freq * 1.498) * ts)
            + 0.12 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-15.0 * ts)
        )
        sparks[s0:] += ring * s_env * amp

    out = bellows_air * air_env * 0.68 + leather_thump + sparks
    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_ambient_spirit_forest(dur=4.0, sr=BGM_SR):
    """4.0s seamless 44.1 kHz loop: tranquil Kodama woodland breeze, gentle bamboo rustle & soft wooden chimes."""
    n = int(round(dur * sr))
    ov = int(round(0.45 * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266605)

    # 1. Tranquil woodland canopy breeze + bamboo leaf rustle (extended by ov for zero loop seam)
    wn = rng.uniform(-1.0, 1.0, n + ov)
    breeze_lp = _one_pole_lp(wn, 0.036) - _one_pole_lp(wn, 0.005)
    bamboo_band = _one_pole_lp(wn, 0.30) - _one_pole_lp(wn, 0.12)

    t_ext = np.arange(n + ov, dtype=np.float64) / float(sr)
    breeze_swell = 0.60 + 0.26 * np.sin(math.tau * 1.0 * t_ext / dur) + 0.14 * np.sin(math.tau * 2.0 * t_ext / dur + 0.9)
    rustle_swell = 0.48 + 0.30 * np.sin(math.tau * 3.0 * t_ext / dur + 0.4) + 0.22 * np.sin(math.tau * 5.0 * t_ext / dur + 1.8)
    raw_air = breeze_lp * breeze_swell * 1.35 + bamboo_band * np.maximum(0.15, rustle_swell) * 0.32

    # Seamless crossfade tail into loop start
    air_loop = raw_air[:n].copy()
    xf = np.linspace(0.0, 1.0, ov, dtype=np.float64)
    air_loop[:ov] = air_loop[:ov] * xf + raw_air[n:n + ov] * (1.0 - xf)

    # 2. Integer-cycle tranquil woodland harmonic air pad (phase-locked at t=0 and t=dur!)
    pad_swell = 0.65 + 0.35 * np.sin(math.tau * 1.0 * t / dur)
    pad = (
        0.10 * np.sin(math.tau * 196.0 * t)
        + 0.07 * np.sin(math.tau * 293.66 * t + 0.4)
        + 0.04 * np.sin(math.tau * 392.0 * t + 1.1)
    ) * pad_swell

    # 3. Soft distant wooden Kodama chimes safely inside [0.55s, 3.35s] so loop wrap has zero click
    chimes = np.zeros(n, dtype=np.float64)
    wood_notes = [
        (0.68, 587.33, 0.16),
        (1.06, 783.99, 0.14),
        (2.28, 659.25, 0.15),
        (2.68, 880.00, 0.13),
    ]
    for st, freq, amp in wood_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tw = np.arange(n - s0, dtype=np.float64) / float(sr)
        w_env = np.minimum(1.0, tw / 0.006) * np.exp(-4.6 * tw)
        wood = (
            0.74 * np.sin(math.tau * freq * tw)
            + 0.18 * np.sin(math.tau * (freq * 2.0) * tw) * np.exp(-9.0 * tw)
            + 0.08 * np.sin(math.tau * (freq * 3.0) * tw) * np.exp(-14.0 * tw)
        )
        chimes[s0:] += wood * w_env * amp

    out = air_loop + pad + chimes
    out = np.tanh(out * 1.02)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 67 44.1 kHz AUTO-PICKUP, AREA DISENCHANT, SHOWDOWN, CLUTCH & WATER STEP
# ---------------------------------------------------------------------------
def gen_auto_pickup_chime(dur=0.19, sr=BGM_SR):
    """44.1 kHz airy wooden marimba-sparkle pickup pop (~0.19s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # Warm wooden marimba pop (G5 -> D6) with soft mallet knock & tiny celesta sparkle
    notes = [
        (0.004, 783.99, 0.44, 17.0),
        (0.052, 1174.66, 0.48, 15.0),
    ]
    for st, freq, amp, dec in notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tn = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, tn / 0.0025)
        marimba = (
            0.72 * np.sin(math.tau * freq * tn) * np.exp(-dec * tn)
            + 0.18 * np.sin(math.tau * (freq * 3.98) * tn) * np.exp(-34.0 * tn)
            + 0.10 * np.sin(math.tau * (freq * 2.0) * tn) * np.exp(-22.0 * tn)
        )
        mallet = np.sin(math.tau * (freq * 0.42) * tn) * np.exp(-52.0 * tn) * 0.14
        out[s0:] += (marimba + mallet) * att * amp

    # Airy sparkle glint (D7 harmonic whisper)
    s_sp = int(round(0.068 * sr))
    if s_sp < n:
        ts = np.arange(n - s_sp, dtype=np.float64) / float(sr)
        spark = np.sin(math.tau * 2349.32 * ts) * np.minimum(1.0, ts / 0.002) * np.exp(-20.0 * ts) * 0.16
        out[s_sp:] += spark

    out = np.tanh(out * 1.04)
    fade_out = np.where(t > dur - 0.032, np.clip((dur - t) / 0.032, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_area_disenchant_sweep(dur=0.42, sr=BGM_SR):
    """44.1 kHz shimmering crystal-shard cascade chime (~0.42s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266702)

    # 1. Airy crystalline dust sweep
    wn = rng.uniform(-1.0, 1.0, size=n)
    dust_band = _one_pole_lp(wn, 0.42) - _one_pole_lp(wn, 0.14)
    dust_env = np.minimum(1.0, t / 0.025) * np.exp(-5.8 * np.maximum(0.0, t - 0.05))
    dust = dust_band * dust_env * 0.24

    # 2. Ascending crystal-shard cascade (D5 -> F#5 -> A5 -> C#6 -> E6 -> A6)
    chimes = np.zeros(n, dtype=np.float64)
    cascade = [
        (0.008, 587.33, 0.24),
        (0.052, 739.99, 0.25),
        (0.096, 880.00, 0.27),
        (0.140, 1108.73, 0.28),
        (0.184, 1318.51, 0.29),
        (0.228, 1760.00, 0.30),
    ]
    for st, freq, amp in cascade:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        c_env = np.minimum(1.0, tc / 0.002) * np.exp(-9.2 * tc)
        shard = (
            0.64 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 1.0024) * tc)
            + 0.12 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-13.0 * tc)
        )
        chimes[s0:] += shard * c_env * amp

    out = dust + chimes
    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_final_showdown_fanfare(dur=0.88, sr=BGM_SR):
    """44.1 kHz heroic Ghibli French-horn + taiko + warm brass bell sting (~0.88s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266703)
    out = np.zeros(n, dtype=np.float64)

    # 1. Taiko double strike (t=0.008s and t=0.145s)
    wn = rng.uniform(-1.0, 1.0, size=n)
    skin_lp = _one_pole_lp(wn, 0.18)
    for st, amp, f_hi, f_lo in [(0.008, 0.48, 128.0, 52.0), (0.145, 0.56, 142.0, 54.0)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        td = np.arange(n - s0, dtype=np.float64) / float(sr)
        df = f_lo + (f_hi - f_lo) * np.exp(-24.0 * td)
        dph = np.cumsum(math.tau * df / float(sr))
        body = np.sin(dph) * np.minimum(1.0, td / 0.003) * np.exp(-10.5 * td)
        slap = skin_lp[:n - s0] * np.exp(-38.0 * td) * 0.30
        out[s0:] += (body + slap) * amp

    # 2. Heroic Ghibli French-horn motif (D4 -> A4 -> D5 heroic fifth + octave swell)
    horns = [
        (0.020, 0.15, 293.66, 0.28),
        (0.165, 0.18, 440.00, 0.32),
        (0.320, 0.52, 587.33, 0.40),
        (0.320, 0.52, 293.66, 0.24),
    ]
    for st, hdur, freq, amp in horns:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        hlen = min(n - s0, int(round((hdur + 0.10) * sr)))
        th = np.arange(hlen, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, th / 0.028)
        rel = np.exp(-3.8 * np.maximum(0.0, th - hdur * 0.55))
        bright = 0.55 + 0.45 * np.minimum(1.0, th / 0.08)
        horn = (
            0.54 * np.sin(math.tau * freq * th)
            + 0.26 * bright * np.sin(math.tau * (freq * 2.0) * th)
            + 0.14 * bright * np.sin(math.tau * (freq * 3.0) * th)
            + 0.06 * bright * np.sin(math.tau * (freq * 4.0) * th)
        )
        out[s0:s0 + hlen] += horn * att * rel * amp

    # 3. Warm golden brass bell sting crowning the climax (t=0.33s, A5 + D6 shimmer)
    for st, bfreq, amp in [(0.330, 880.00, 0.26), (0.345, 1174.66, 0.24)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        b_env = np.minimum(1.0, tb / 0.003) * np.exp(-4.8 * tb)
        bell = (
            0.56 * np.sin(math.tau * bfreq * tb)
            + 0.26 * np.sin(math.tau * (bfreq * 2.0) * tb) * np.exp(-6.5 * tb)
            + 0.18 * np.sin(math.tau * (bfreq * 2.99) * tb) * np.exp(-9.0 * tb)
        )
        out[s0:] += bell * b_env * amp

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_chicken_clutch_heartbeat(dur=0.36, sr=BGM_SR):
    """44.1 kHz warm urgent double-pulse + light feather flutter (~0.36s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266704)
    out = np.zeros(n, dtype=np.float64)

    # 1. Warm urgent double heartbeat pulse (lub-dub at 0.012s & 0.145s)
    for st, f_hi, f_lo, amp in [(0.012, 86.0, 52.0, 0.62), (0.145, 96.0, 56.0, 0.54)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        bf = f_lo + (f_hi - f_lo) * np.exp(-26.0 * tb)
        bph = np.cumsum(math.tau * bf / float(sr))
        pulse = (
            0.78 * np.sin(bph)
            + 0.22 * np.sin(bph * 2.0) * np.exp(-22.0 * tb)
        ) * np.minimum(1.0, tb / 0.005) * np.exp(-15.5 * tb)
        out[s0:] += pulse * amp

    # 2. Light airy feather flutter (2 soft wing-rush puffs)
    wn = rng.uniform(-1.0, 1.0, size=n)
    feather_band = _one_pole_lp(wn, 0.30) - _one_pole_lp(wn, 0.09)
    flutter_env = (
        np.exp(-((t - 0.085) / 0.042) ** 2) * 0.24
        + np.exp(-((t - 0.225) / 0.048) ** 2) * 0.22
    )
    out += feather_band * flutter_env

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.045, np.clip((dur - t) / 0.045, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_footstep_water(dur=0.24, sr=BGM_SR):
    """44.1 kHz crisp shallow-water wading splash step (~0.24s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266705)

    # 1. Soft shallow water boot-dip thump
    dip_f = 50.0 + 75.0 * np.exp(-32.0 * t)
    dip_ph = np.cumsum(math.tau * dip_f / float(sr))
    dip = np.sin(dip_ph) * np.minimum(1.0, t / 0.003) * np.exp(-24.0 * t) * 0.30

    # 2. Crisp shallow splash spray (mid-high water noise burst)
    wn = rng.uniform(-1.0, 1.0, size=n)
    splash_band = _one_pole_lp(wn, 0.46) - _one_pole_lp(wn, 0.11)
    splash_env = np.minimum(1.0, t / 0.012) * np.exp(-13.5 * np.maximum(0.0, t - 0.02))
    splash = splash_band * splash_env * 0.65

    # 3. Tiny sparkling water droplet micro-blips
    drops = np.zeros(n, dtype=np.float64)
    for st, df0, df1, amp in [
        (0.035, 760.0, 1380.0, 0.16),
        (0.078, 920.0, 1650.0, 0.14),
        (0.118, 1120.0, 1980.0, 0.11),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        td = np.arange(n - s0, dtype=np.float64) / float(sr)
        f_cur = df0 + (df1 - df0) * np.minimum(1.0, td / 0.028)
        d_ph = np.cumsum(math.tau * f_cur / float(sr))
        drops[s0:] += np.sin(d_ph) * np.minimum(1.0, td / 0.0015) * np.exp(-42.0 * td) * amp

    out = dip + splash + drops
    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.035, np.clip((dur - t) / 0.035, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 68 44.1 kHz BOSS ENRAGE, SPECTATOR CHEER, MAP PING CLEAR, MASTERY & REVIVE
# ---------------------------------------------------------------------------
def gen_boss_phase2_enrage(dur=0.72, sr=BGM_SR):
    """44.1 kHz resonant mythical horn + crystalline rumble for Boss Phase-2 Enrage (~0.72s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266801)

    # 1. Deep mythical crystalline earth rumble & taiko surge
    wn = rng.uniform(-1.0, 1.0, size=n)
    sub_rumble_noise = _one_pole_lp(_one_pole_lp(wn, 0.08), 0.06)
    rumble_f = 58.0 + 36.0 * np.exp(-9.0 * t)
    rumble_ph = np.cumsum(math.tau * rumble_f / float(sr))
    rumble = (
        np.sin(rumble_ph) * 0.42
        + sub_rumble_noise * 0.95
    ) * np.minimum(1.0, t / 0.018) * np.exp(-2.8 * t)

    # 2. Resonant mythical brass horn fifth swell (D3=146.83 Hz + A3=220.0 Hz -> slight pitch rise into rage)
    horn = np.zeros(n, dtype=np.float64)
    for st, f0, f1, amp in [
        (0.012, 138.59, 146.83, 0.42),
        (0.012, 207.65, 220.00, 0.34),
        (0.110, 293.66, 293.66, 0.28),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        fh = f0 + (f1 - f0) * np.minimum(1.0, th / 0.14)
        ph = np.cumsum(math.tau * fh / float(sr))
        att = np.minimum(1.0, th / 0.045)
        rel = np.exp(-2.9 * np.maximum(0.0, th - 0.16))
        bright = 0.50 + 0.50 * np.minimum(1.0, th / 0.12)
        brass = (
            0.54 * np.sin(ph)
            + 0.26 * bright * np.sin(2.0 * ph)
            + 0.14 * bright * np.sin(3.0 * ph)
            + 0.06 * bright * np.sin(4.0 * ph)
        )
        horn[s0:] += brass * att * rel * amp

    # 3. Crystalline phase-shift shimmer burst (shimmering crystal overtones)
    crystal = np.zeros(n, dtype=np.float64)
    for st, cfreq, amp in [
        (0.060, 1174.66, 0.16),
        (0.115, 1760.00, 0.17),
        (0.175, 2349.32, 0.15),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        c_env = np.minimum(1.0, tc / 0.004) * np.exp(-6.2 * tc)
        crystal[s0:] += (
            0.68 * np.sin(math.tau * cfreq * tc)
            + 0.32 * np.sin(math.tau * (cfreq * 1.498) * tc)
        ) * c_env * amp

    out = rumble + horn + crystal
    out = np.tanh(out * 1.10)
    fade_out = np.where(t > dur - 0.065, np.clip((dur - t) / 0.065, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_spectator_cheer_chime(dur=0.36, sr=BGM_SR):
    """44.1 kHz warm Ghibli harp glissando + sparkle bell (~0.36s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # 1. Warm Ghibli harp glissando (C5 -> E5 -> G5 -> B5 -> D6 -> E6)
    harp_notes = [
        (0.004, 523.25, 0.25),
        (0.034, 659.25, 0.26),
        (0.064, 783.99, 0.28),
        (0.094, 987.77, 0.28),
        (0.124, 1174.66, 0.30),
        (0.154, 1318.51, 0.32),
    ]
    for st, freq, amp in harp_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        att = np.minimum(1.0, th / 0.003)
        pluck = (
            0.66 * np.sin(math.tau * freq * th) * np.exp(-9.5 * th)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-16.0 * th)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-24.0 * th)
        )
        out[s0:] += pluck * att * amp

    # 2. Delicate sparkle celesta bell crowning the cheer
    for st, bfreq, amp in [(0.165, 1567.98, 0.22), (0.195, 2093.00, 0.20)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        bell = (
            0.70 * np.sin(math.tau * bfreq * tb)
            + 0.30 * np.sin(math.tau * (bfreq * 2.002) * tb) * np.exp(-14.0 * tb)
        ) * np.minimum(1.0, tb / 0.002) * np.exp(-11.5 * tb)
        out[s0:] += bell * amp

    out = np.tanh(out * 1.04)
    fade_out = np.where(t > dur - 0.042, np.clip((dur - t) / 0.042, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_map_ping_clear(dur=0.18, sr=BGM_SR):
    """44.1 kHz soft parchment brush-off swoosh (~0.18s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266803)

    # 1. Soft parchment paper brush-off bandpass noise sweep
    wn = rng.uniform(-1.0, 1.0, size=n)
    paper_hi = _one_pole_lp(wn, 0.38) - _one_pole_lp(wn, 0.12)
    paper_lo = _one_pole_lp(wn, 0.22) - _one_pole_lp(wn, 0.06)
    p = np.clip(t / max(0.01, dur), 0.0, 1.0)
    swoosh_env = np.sin(math.pi * p) ** 0.85 * np.exp(-5.0 * np.maximum(0.0, t - 0.04))
    swoosh = (paper_hi * (1.0 - p * 0.65) + paper_lo * (0.35 + p * 0.65)) * swoosh_env * 0.72

    # 2. Gentle dry wood/quill tap at start (descending pitch)
    tap_f = 520.0 * np.exp(-14.0 * t) + 180.0
    tap_ph = np.cumsum(math.tau * tap_f / float(sr))
    tap = np.sin(tap_ph) * np.minimum(1.0, t / 0.002) * np.exp(-26.0 * t) * 0.20

    out = swoosh + tap
    out = np.tanh(out * 1.03)
    fade_out = np.where(t > dur - 0.028, np.clip((dur - t) / 0.028, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_class_mastery_proc(dur=0.32, sr=BGM_SR):
    """44.1 kHz bright harmonic chime for 4-Class Power Shot Mastery (~0.32s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # 1. Snappy crystalline transient accent
    snap_f = 1600.0 * np.exp(-28.0 * t) + 640.0
    snap_ph = np.cumsum(math.tau * snap_f / float(sr))
    out += np.sin(snap_ph) * np.minimum(1.0, t / 0.0015) * np.exp(-32.0 * t) * 0.26

    # 2. Bright harmonic A-major/fifth chime chord (A5, C#6, E6, A6)
    chimes = [
        (0.004, 880.00, 0.30, 9.5),
        (0.024, 1108.73, 0.28, 10.0),
        (0.044, 1318.51, 0.28, 9.5),
        (0.064, 1760.00, 0.24, 8.8),
    ]
    for st, freq, amp, dec in chimes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        c_env = np.minimum(1.0, tc / 0.002) * np.exp(-dec * tc)
        tone = (
            0.64 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 1.999) * tc) * np.exp(-14.0 * tc)
            + 0.12 * np.sin(math.tau * (freq * 3.003) * tc) * np.exp(-20.0 * tc)
        )
        out[s0:] += tone * c_env * amp

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.040, np.clip((dur - t) / 0.040, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_duo_revive_in_progress(dur=0.56, sr=BGM_SR):
    """44.1 kHz rising hopeful phoenix bell chord (~0.56s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = np.clip(t / max(0.01, dur), 0.0, 1.0)
    rng = np.random.default_rng(20266805)
    out = np.zeros(n, dtype=np.float64)

    # 1. Warm rising phoenix breath swell
    wn = rng.uniform(-1.0, 1.0, size=n)
    air = _one_pole_lp(wn, 0.28) - _one_pole_lp(wn, 0.08)
    air_env = (np.sin(math.pi * p) ** 1.1) * (0.35 + 0.65 * p)
    out += air * air_env * 0.22

    # 2. Rising hopeful phoenix bell chord (F4 -> C5 -> G5 -> A5 -> C6 -> F6)
    bells = [
        (0.010, 349.23, 0.22, 4.2),
        (0.055, 523.25, 0.25, 4.6),
        (0.105, 783.99, 0.26, 4.8),
        (0.155, 880.00, 0.26, 5.0),
        (0.205, 1046.50, 0.28, 5.2),
        (0.255, 1396.91, 0.25, 5.6),
    ]
    for st, freq, amp, dec in bells:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        b_env = np.minimum(1.0, tb / 0.005) * np.exp(-dec * tb)
        bell = (
            0.62 * np.sin(math.tau * freq * tb)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tb) * np.exp(-7.5 * tb)
            + 0.14 * np.sin(math.tau * (freq * 2.998) * tb) * np.exp(-10.5 * tb)
        )
        out[s0:] += bell * b_env * amp

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.065, np.clip((dur - t) / 0.065, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 69 44.1 kHz SKY-DROP, SANDBOX, WEATHER SYNERGY & DUEL MATCH POINT (250 WAV MILESTONE)
# ---------------------------------------------------------------------------
def gen_sky_drop_deploy(dur=0.62, sr=BGM_SR):
    """44.1 kHz Nausicaa glider cloth snap + sunlit high-altitude wind chord (~0.62s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = np.clip(t / max(0.01, dur), 0.0, 1.0)
    rng = np.random.default_rng(20266901)

    # 1. Crisp glider canvas snap burst (snappy cloth transient + low-mid thump)
    wn = rng.uniform(-1.0, 1.0, size=n)
    snap_bp = _one_pole_lp(wn, 0.42) - _one_pole_lp(wn, 0.10)
    snap_env = np.minimum(1.0, t / 0.002) * np.exp(-32.0 * t)
    thump_f = 230.0 * np.exp(-26.0 * t) + 88.0
    thump_ph = np.cumsum(math.tau * thump_f / float(sr))
    cloth_snap = (snap_bp * 0.85 + np.sin(thump_ph) * 0.48) * snap_env * 0.72

    # 2. High-altitude sweeping wind rush
    wind_hi = _one_pole_lp(wn, 0.34) - _one_pole_lp(wn, 0.07)
    wind_lo = _one_pole_lp(wn, 0.16) - _one_pole_lp(wn, 0.04)
    wind_env = (np.sin(math.pi * p) ** 0.75) * np.exp(-2.1 * t)
    wind_rush = (wind_lo * (1.0 - 0.55 * p) + wind_hi * (0.35 + 0.65 * p)) * wind_env * 0.52

    # 3. Sunlit high-altitude open fifth + major-9th wind chord (D4, A4, E5, F#5, A5)
    chord = np.zeros(n, dtype=np.float64)
    for st, freq, amp, dec in [
        (0.045, 293.66, 0.22, 2.8),
        (0.055, 440.00, 0.24, 3.0),
        (0.085, 659.25, 0.22, 3.4),
        (0.115, 739.99, 0.18, 3.6),
        (0.145, 880.00, 0.20, 3.8),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        c_env = np.minimum(1.0, tc / 0.025) * np.exp(-dec * tc)
        voice = (
            0.70 * np.sin(math.tau * freq * tc)
            + 0.22 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-5.0 * tc)
            + 0.08 * np.sin(math.tau * (freq * 3.0) * tc) * np.exp(-8.0 * tc)
        )
        chord[s0:] += voice * c_env * amp

    out = cloth_snap + wind_rush + chord
    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.060, np.clip((dur - t) / 0.060, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_sandbox_class_swap(dur=0.32, sr=BGM_SR):
    """44.1 kHz crisp magical crystal chime for Practice Sandbox class switching (~0.32s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # 1. Crisp enchanted click-spark transient
    spark_f = 1850.0 * np.exp(-30.0 * t) + 740.0
    spark_ph = np.cumsum(math.tau * spark_f / float(sr))
    out += np.sin(spark_ph) * np.minimum(1.0, t / 0.0015) * np.exp(-34.0 * t) * 0.24

    # 2. Bright magical E-major crystal chime cascade (E5, B5, E6, G#6)
    notes = [
        (0.005, 659.25, 0.28, 9.0),
        (0.032, 987.77, 0.28, 9.5),
        (0.058, 1318.51, 0.30, 9.2),
        (0.086, 1661.22, 0.24, 8.6),
    ]
    for st, freq, amp, dec in notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.002) * np.exp(-dec * tc)
        crystal = (
            0.65 * np.sin(math.tau * freq * tc)
            + 0.25 * np.sin(math.tau * (freq * 2.001) * tc) * np.exp(-13.0 * tc)
            + 0.10 * np.sin(math.tau * (freq * 3.004) * tc) * np.exp(-19.0 * tc)
        )
        out[s0:] += crystal * env * amp

    out = np.tanh(out * 1.04)
    fade_out = np.where(t > dur - 0.042, np.clip((dur - t) / 0.042, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_sandbox_power_refill(dur=0.38, sr=BGM_SR):
    """44.1 kHz sparkling upward arpeggio for instant Overcharge/Shards refill (~0.38s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # 1. Warm golden harmonic swell base (C4 + G4 + C5)
    base_env = np.minimum(1.0, t / 0.018) * np.exp(-6.2 * t)
    out += (
        0.18 * np.sin(math.tau * 261.63 * t)
        + 0.16 * np.sin(math.tau * 392.00 * t)
        + 0.14 * np.sin(math.tau * 523.25 * t)
    ) * base_env

    # 2. Sparkling upward celesta-harp arpeggio (C5 -> E5 -> G5 -> B5 -> C6 -> E6 -> G6)
    arp = [
        (0.004, 523.25, 0.22),
        (0.036, 659.25, 0.23),
        (0.068, 783.99, 0.25),
        (0.100, 987.77, 0.26),
        (0.132, 1046.50, 0.28),
        (0.164, 1318.51, 0.28),
        (0.196, 1567.98, 0.26),
    ]
    for st, freq, amp in arp:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        ta = np.arange(n - s0, dtype=np.float64) / float(sr)
        a_env = np.minimum(1.0, ta / 0.002) * np.exp(-10.5 * ta)
        bell = (
            0.66 * np.sin(math.tau * freq * ta)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * ta) * np.exp(-15.0 * ta)
            + 0.10 * np.sin(math.tau * (freq * 3.002) * ta) * np.exp(-22.0 * ta)
        )
        out[s0:] += bell * a_env * amp

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.045, np.clip((dur - t) / 0.045, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_weather_synergy_chime(dur=0.44, sr=BGM_SR):
    """44.1 kHz airy elemental harmonic swell when Weather-Elemental Synergy boosts a reaction (~0.44s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = np.clip(t / max(0.01, dur), 0.0, 1.0)
    rng = np.random.default_rng(20266904)
    out = np.zeros(n, dtype=np.float64)

    # 1. Airy elemental breeze breath
    wn = rng.uniform(-1.0, 1.0, size=n)
    air = _one_pole_lp(wn, 0.30) - _one_pole_lp(wn, 0.07)
    air_env = (np.sin(math.pi * p) ** 1.15) * np.exp(-2.4 * t)
    out += air * air_env * 0.26

    # 2. Lush F-major9 harmonic swell (F4 -> C5 -> G5 -> A5 -> C6)
    harmonics = [
        (0.008, 349.23, 0.20, 4.8),
        (0.036, 523.25, 0.24, 5.2),
        (0.068, 783.99, 0.25, 5.6),
        (0.100, 880.00, 0.24, 6.0),
        (0.136, 1046.50, 0.26, 6.2),
    ]
    for st, freq, amp, dec in harmonics:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        h_env = np.minimum(1.0, th / 0.012) * np.exp(-dec * th)
        shimmer = 0.85 + 0.15 * np.sin(math.tau * 7.5 * th)
        tone = (
            0.66 * np.sin(math.tau * freq * th)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-8.5 * th)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-12.0 * th)
        )
        out[s0:] += tone * h_env * shimmer * amp

    out = np.tanh(out * 1.04)
    fade_out = np.where(t > dur - 0.052, np.clip((dur - t) / 0.052, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_duel_match_point_horn(dur=0.68, sr=BGM_SR):
    """44.1 kHz heroic brass + taiko sting for 1v1 Duel Match Point (~0.68s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20266905)
    out = np.zeros(n, dtype=np.float64)

    # 1. Double taiko drum sting (t=0.00s & t=0.105s)
    wn = rng.uniform(-1.0, 1.0, size=n)
    skin_noise = _one_pole_lp(wn, 0.28) - _one_pole_lp(wn, 0.05)
    for st, f0, f1, amp in [(0.000, 145.0, 52.0, 0.44), (0.105, 160.0, 56.0, 0.52)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        td = np.arange(n - s0, dtype=np.float64) / float(sr)
        df = f1 + (f0 - f1) * np.exp(-20.0 * td)
        dph = np.cumsum(math.tau * df / float(sr))
        d_env = np.minimum(1.0, td / 0.003) * np.exp(-11.0 * td)
        drum = (np.sin(dph) * 0.80 + skin_noise[:n - s0] * 0.38 * np.exp(-24.0 * td)) * d_env * amp
        out[s0:] += drum

    # 2. Heroic brass fifth + major triad fanfare (G3, D4, G4 -> B4 -> D5)
    brass_notes = [
        (0.025, 185.00, 196.00, 0.30, 3.0),
        (0.025, 277.18, 293.66, 0.28, 3.0),
        (0.110, 392.00, 392.00, 0.30, 3.2),
        (0.160, 493.88, 493.88, 0.26, 3.3),
        (0.215, 587.33, 587.33, 0.30, 3.1),
    ]
    for st, f0, f1, amp, dec in brass_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        fb = f0 + (f1 - f0) * np.minimum(1.0, tb / 0.06)
        bph = np.cumsum(math.tau * fb / float(sr))
        b_env = np.minimum(1.0, tb / 0.022) * np.exp(-dec * np.maximum(0.0, tb - 0.14))
        bright = 0.55 + 0.45 * np.minimum(1.0, tb / 0.08)
        horn = (
            0.52 * np.sin(bph)
            + 0.28 * bright * np.sin(2.0 * bph)
            + 0.14 * bright * np.sin(3.0 * bph)
            + 0.06 * bright * np.sin(4.0 * bph)
        )
        out[s0:] += horn * b_env * amp

    out = np.tanh(out * 1.12)
    fade_out = np.where(t > dur - 0.060, np.clip((dur - t) / 0.060, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 70 44.1 kHz PONY MOUNT COMBAT, 6-BIOME EXPLORER & LAN READY (255 WAV MILESTONE)
# ---------------------------------------------------------------------------
def gen_mount_hoof_kick(dur=0.34, sr=BGM_SR):
    """44.1 kHz punchy dwarf-pony double hoof-thump + wind-whoosh knockback impact (~0.34s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267001)
    out = np.zeros(n, dtype=np.float64)

    wn = rng.uniform(-1.0, 1.0, size=n)
    crunch_bp = _one_pole_lp(wn, 0.38) - _one_pole_lp(wn, 0.08)

    # 1. Punchy double hoof-thump (t=0.000s lead hoof, t=0.072s power kick impact)
    for st, f0, f1, thump_amp, clk_f in [
        (0.000, 175.0, 56.0, 0.48, 860.0),
        (0.072, 215.0, 48.0, 0.64, 1120.0),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        hf = f1 + (f0 - f1) * np.exp(-28.0 * th)
        hph = np.cumsum(math.tau * hf / float(sr))
        h_env = np.minimum(1.0, th / 0.002) * np.exp(-15.5 * th)
        shoe_clack = np.sin(math.tau * clk_f * th) * np.exp(-42.0 * th) * 0.24
        hoof = (np.sin(hph) * 0.84 + crunch_bp[:n - s0] * 0.42 * np.exp(-26.0 * th) + shoe_clack) * h_env * thump_amp
        out[s0:] += hoof

    # 2. Gale wind-whoosh knockback sweep (0.04s..0.34s)
    whoosh_s0 = int(round(0.040 * sr))
    if whoosh_s0 < n:
        tw = np.arange(n - whoosh_s0, dtype=np.float64) / float(sr)
        wp = np.clip(tw / max(0.01, dur - 0.040), 0.0, 1.0)
        wind_hi = _one_pole_lp(wn[whoosh_s0:], 0.34) - _one_pole_lp(wn[whoosh_s0:], 0.07)
        w_env = (np.sin(math.pi * wp) ** 0.72) * np.exp(-3.4 * tw)
        gale_f = 320.0 + 460.0 * wp
        gale_ph = np.cumsum(math.tau * gale_f / float(sr))
        out[whoosh_s0:] += (wind_hi * 0.62 + np.sin(gale_ph) * 0.18) * w_env * 0.46

    out = np.tanh(out * 1.16)
    fade_out = np.where(t > dur - 0.036, np.clip((dur - t) / 0.036, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_mount_road_gallop_chime(dur=0.26, sr=BGM_SR):
    """44.1 kHz bright brass stirrup twinkle when catching Royal Road +12% gallop breeze (~0.26s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267002)
    out = np.zeros(n, dtype=np.float64)

    # 1. Soft cobblestone breeze shimmer
    wn = rng.uniform(-1.0, 1.0, size=n)
    breeze = _one_pole_lp(wn, 0.28) - _one_pole_lp(wn, 0.06)
    b_env = np.minimum(1.0, t / 0.010) * np.exp(-9.0 * t)
    out += breeze * b_env * 0.18

    # 2. Bright brass stirrup double twinkle (A5 -> E6 -> A6)
    twinkles = [
        (0.002, 880.00, 0.28, 12.0),
        (0.045, 1318.51, 0.30, 11.5),
        (0.088, 1760.00, 0.30, 10.5),
    ]
    for st, freq, amp, dec in twinkles:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tb / 0.0015) * np.exp(-dec * tb)
        brass = (
            0.58 * np.sin(math.tau * freq * tb)
            + 0.28 * np.sin(math.tau * (freq * 2.003) * tb) * np.exp(-15.0 * tb)
            + 0.14 * np.sin(math.tau * (freq * 3.012) * tb) * np.exp(-22.0 * tb)
        )
        out[s0:] += brass * env * amp

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.035, np.clip((dur - t) / 0.035, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_biome_discovery_fanfare(dur=0.64, sr=BGM_SR):
    """44.1 kHz magical Ghibli flute + harp ascending motif for 3-Biome / 6-Biome Explorer milestone (~0.64s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # 1. Ascending Ghibli harp arpeggio (D5 -> F#5 -> A5 -> D6 -> E6 -> F#6 -> A6)
    harp_notes = [
        (0.004, 587.33, 0.20, 6.2),
        (0.048, 739.99, 0.20, 6.0),
        (0.092, 880.00, 0.22, 5.8),
        (0.138, 1174.66, 0.24, 5.4),
        (0.186, 1318.51, 0.22, 5.2),
        (0.236, 1479.98, 0.24, 5.0),
        (0.290, 1760.00, 0.26, 4.6),
    ]
    for st, freq, amp, dec in harp_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        th = np.arange(n - s0, dtype=np.float64) / float(sr)
        h_env = np.minimum(1.0, th / 0.0025) * np.exp(-dec * th)
        harp = (
            0.66 * np.sin(math.tau * freq * th)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * th) * np.exp(-10.0 * th)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * th) * np.exp(-16.0 * th)
        )
        out[s0:] += harp * h_env * amp

    # 2. Warm Studio Ghibli ocarina/flute ascending motif (D5 -> A5 -> D6)
    flute_notes = [
        (0.020, 0.16, 587.33, 0.22),
        (0.155, 0.16, 880.00, 0.24),
        (0.285, 0.34, 1174.66, 0.28),
    ]
    for st, ndur, freq, amp in flute_notes:
        s0 = int(round(st * sr))
        slen = min(n - s0, int(round(ndur * sr)))
        if s0 >= n or slen <= 0:
            continue
        tf = np.arange(slen, dtype=np.float64) / float(sr)
        vib = 1.0 + 0.0045 * np.sin(math.tau * 5.6 * tf)
        fph = np.cumsum(math.tau * (freq * vib) / float(sr))
        att = np.minimum(1.0, tf / 0.026)
        rel = np.minimum(1.0, (ndur - tf) / 0.055)
        f_env = att * np.clip(rel, 0.0, 1.0)
        flute = (
            0.76 * np.sin(fph)
            + 0.18 * np.sin(2.0 * fph)
            + 0.06 * np.sin(3.0 * fph)
        )
        out[s0:s0 + slen] += flute * f_env * amp

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.065, np.clip((dur - t) / 0.065, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_lan_ready_chime(dur=0.28, sr=BGM_SR):
    """44.1 kHz warm wooden marimba confirmation chime for LAN Ready toggle (~0.28s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # Warm rosewood marimba triad confirmation (G4 -> D5 -> G5)
    bars = [
        (0.002, 392.00, 0.30, 11.5),
        (0.058, 587.33, 0.32, 10.5),
        (0.114, 783.99, 0.34, 9.5),
    ]
    for st, freq, amp, dec in bars:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tm = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tm / 0.002) * np.exp(-dec * tm)
        # Marimba tuned bar overtone (fundamental + ~4x bright wooden attack transient)
        bar = (
            0.74 * np.sin(math.tau * freq * tm)
            + 0.22 * np.sin(math.tau * (freq * 3.98) * tm) * np.exp(-34.0 * tm)
            + 0.06 * np.sin(math.tau * (freq * 2.0) * tm) * np.exp(-16.0 * tm)
        )
        out[s0:] += bar * env * amp

    out = np.tanh(out * 1.04)
    fade_out = np.where(t > dur - 0.036, np.clip((dur - t) / 0.036, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_mount_vault_empowered(dur=0.36, sr=BGM_SR):
    """44.1 kHz crisp airborne whistle + blade glint for Saddle-Vault +12% strike buff (~0.36s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = np.clip(t / max(0.01, dur), 0.0, 1.0)
    rng = np.random.default_rng(20267005)
    out = np.zeros(n, dtype=np.float64)

    # 1. Crisp airborne vault whistle + wind rush
    wn = rng.uniform(-1.0, 1.0, size=n)
    air = _one_pole_lp(wn, 0.36) - _one_pole_lp(wn, 0.08)
    air_env = (np.sin(math.pi * p) ** 0.70) * np.exp(-4.2 * t)
    wf = 540.0 + 880.0 * (1.0 - np.exp(-8.5 * t))
    wph = np.cumsum(math.tau * wf / float(sr))
    w_env = np.minimum(1.0, t / 0.008) * np.exp(-6.5 * t)
    out += air * air_env * 0.36 + np.sin(wph) * w_env * 0.32

    # 2. Sharp steel blade glint (t=0.075s, high crystalline shimmer)
    glints = [
        (0.075, 1760.00, 0.24, 12.0),
        (0.098, 2489.02, 0.24, 11.0),
        (0.125, 3520.00, 0.18, 11.5),
    ]
    for st, freq, amp, dec in glints:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tg = np.arange(n - s0, dtype=np.float64) / float(sr)
        g_env = np.minimum(1.0, tg / 0.0015) * np.exp(-dec * tg)
        shing = 0.70 * np.sin(math.tau * freq * tg) + 0.30 * np.sin(math.tau * (freq * 1.498) * tg) * np.exp(-16.0 * tg)
        out[s0:] += shing * g_env * amp

    out = np.tanh(out * 1.07)
    fade_out = np.where(t > dur - 0.042, np.clip((dur - t) / 0.042, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 71 44.1 kHz TACTICAL WIND-SLIDE, BUILD HARMONY & FORGE EMBER-RUSH (260 WAV MILESTONE)
# ---------------------------------------------------------------------------
def gen_tactical_slide_whoosh(dur=0.42, sr=BGM_SR):
    """44.1 kHz silky downhill turf-glide whoosh + airy wind-ribbon swish (~0.42s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = np.clip(t / max(0.01, dur), 0.0, 1.0)
    rng = np.random.default_rng(20267101)
    wn = rng.uniform(-1.0, 1.0, size=n)

    # 1. Turf brush + boots-skid filtered noise sweep (rich low-mid friction + airy top wind)
    turf_lp = _one_pole_lp(wn, 0.24) - _one_pole_lp(wn, 0.045)
    air_hi = _one_pole_lp(wn, 0.48) - _one_pole_lp(wn, 0.16)
    glide_env = np.minimum(1.0, t / 0.024) * np.exp(-3.4 * t) * (1.0 - 0.45 * (p ** 2.2))
    out = turf_lp * glide_env * 0.92 + air_hi * (np.sin(math.pi * p) ** 0.75) * 0.44

    # 2. Silky Ghibli wind-gust pitch drop (480 -> 210 Hz soft flute-like slipstream)
    wf = 210.0 + 270.0 * np.exp(-6.2 * t)
    wph = np.cumsum(math.tau * wf / float(sr))
    out += np.sin(wph) * np.minimum(1.0, t / 0.015) * np.exp(-5.4 * t) * 0.30

    # 3. Initial boot-plant soft thump (t=0.0s)
    bph = math.tau * (88.0 * t + (64.0 / 28.0) * (1.0 - np.exp(-28.0 * t)))
    out += np.sin(bph) * np.minimum(1.0, t / 0.002) * np.exp(-26.0 * t) * 0.48

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_slide_jump_vault(dur=0.34, sr=BGM_SR):
    """44.1 kHz springy upward wind-vault launch chime + crisp gust snap (~0.34s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = np.clip(t / max(0.01, dur), 0.0, 1.0)
    rng = np.random.default_rng(20267102)
    out = np.zeros(n, dtype=np.float64)

    # 1. Upward spring-air lift sweep (280 -> 860 Hz)
    wf = 280.0 + 580.0 * (1.0 - np.exp(-9.5 * t))
    wph = np.cumsum(math.tau * wf / float(sr))
    out += np.sin(wph) * np.minimum(1.0, t / 0.006) * np.exp(-6.8 * t) * 0.44
    wn = rng.uniform(-1.0, 1.0, size=n)
    gust = (_one_pole_lp(wn, 0.42) - _one_pole_lp(wn, 0.10)) * (np.sin(math.pi * p) ** 0.72) * np.exp(-4.5 * t)
    out += gust * 0.56

    # 2. Bright playful two-note wind-bell lift (A5 -> E6)
    for st, freq, amp in [(0.020, 880.00, 0.24), (0.072, 1318.51, 0.28)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tb = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tb / 0.0025) * np.exp(-9.5 * tb)
        out[s0:] += (0.72 * np.sin(math.tau * freq * tb) + 0.28 * np.sin(math.tau * (freq * 2.0) * tb) * np.exp(-14.0 * tb)) * env * amp

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.042, np.clip((dur - t) / 0.042, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_build_harmony_activate(dur=0.72, sr=BGM_SR):
    """44.1 kHz lush Ghibli celesta + concert harp elemental harmony chord bloom (~0.72s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # 1. Warm shimmering Lydian harp arpeggio (F5 -> A5 -> C6 -> E6 -> G6 -> B6)
    notes = [698.46, 880.00, 1046.50, 1318.51, 1567.98, 1975.53]
    for idx, freq in enumerate(notes):
        s0 = int(round((0.008 + idx * 0.044) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0035) * np.exp(-(3.4 + 0.25 * idx) * tc)
        harp = (
            0.62 * np.sin(math.tau * freq * tc)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-6.5 * tc)
            + 0.12 * np.sin(math.tau * (freq * 3.0) * tc) * np.exp(-10.5 * tc)
        )
        out[s0:] += harp * env * (0.24 if idx < 4 else 0.20)

    # 2. Warm harmonic resonance pad underneath (F4 + C5 + A5)
    pad_env = np.minimum(1.0, t / 0.045) * np.exp(-2.8 * t)
    for pf, pamp in [(349.23, 0.22), (523.25, 0.20), (880.00, 0.14)]:
        out += np.sin(math.tau * pf * t) * pad_env * pamp

    # Soft storybook echo
    d1 = int(round(0.11 * sr))
    if d1 < n:
        out[d1:] += out[:-d1] * 0.22

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.095, np.clip((dur - t) / 0.095, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_forge_ember_rush(dur=0.58, sr=BGM_SR):
    """44.1 kHz roaring Calcifer hearth ember-surge + golden anvil ring (~0.58s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267104)
    out = np.zeros(n, dtype=np.float64)

    # 1. Roaring forge flame bellows rush
    wn = rng.uniform(-1.0, 1.0, size=n)
    flame_lo = _one_pole_lp(_one_pole_lp(wn, 0.08), 0.06)
    flame_hi = _one_pole_lp(wn, 0.34) - _one_pole_lp(wn, 0.09)
    f_env = np.minimum(1.0, t / 0.025) * np.exp(-3.6 * t)
    out += (flame_lo * 2.2 + flame_hi * 0.85) * f_env * 0.54

    # 2. Bright heroic anvil double-ring + rising fire triad (D5 -> A5 -> D6)
    for st, freq, amp, dec in [
        (0.006, 587.33, 0.34, 7.2),
        (0.048, 880.00, 0.32, 6.4),
        (0.095, 1174.66, 0.36, 5.2),
        (0.140, 1760.00, 0.24, 6.8),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.002) * np.exp(-dec * tc)
        anvil = (
            0.56 * np.sin(math.tau * freq * tc)
            + 0.28 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-9.0 * tc)
            + 0.16 * np.sin(math.tau * (freq * 2.76) * tc) * np.exp(-14.0 * tc)
        )
        out[s0:] += anvil * env * amp

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.075, np.clip((dur - t) / 0.075, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_harmony_leech_chime(dur=0.32, sr=BGM_SR):
    """44.1 kHz delicate crystal-warmth heal sparkle chime when Build Harmony procs (~0.32s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    for st, freq, amp in [(0.005, 1174.66, 0.26), (0.052, 1479.98, 0.28), (0.105, 1760.00, 0.24)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0025) * np.exp(-9.8 * tc)
        out[s0:] += (0.72 * np.sin(math.tau * freq * tc) + 0.28 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-14.0 * tc)) * env * amp

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.040, np.clip((dur - t) / 0.040, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 72 44.1 kHz STORM FORECAST, SHIELD-CRACK, STORM-RUNNER & FORGE HOTKEY (265 WAV MILESTONE)
# ---------------------------------------------------------------------------
def gen_storm_forecast_scan(dur=0.72, sr=BGM_SR):
    """44.1 kHz celestial brass astrolabe sweep + rising Studio Ghibli wind-harp radar chime (~0.72s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = np.clip(t / max(0.01, dur), 0.0, 1.0)
    rng = np.random.default_rng(20267201)
    out = np.zeros(n, dtype=np.float64)

    # 1. Ethereal astrolabe radar sweep (rising sine harmonic + soft wind breeze)
    wf = 330.0 + 990.0 * (p ** 1.35)
    wph = np.cumsum(math.tau * wf / float(sr))
    wn = rng.uniform(-1.0, 1.0, size=n)
    breeze = (_one_pole_lp(wn, 0.28) - _one_pole_lp(wn, 0.06)) * (np.sin(math.pi * p) ** 0.85)
    out += np.sin(wph) * (np.sin(math.pi * p) ** 0.72) * 0.28 + breeze * 0.34

    # 2. Shimmering celestial harp & brass-bell forecast triad (E5 -> G#5 -> B5 -> E6 -> G#6)
    notes = [659.25, 830.61, 987.77, 1318.51, 1661.22]
    for idx, freq in enumerate(notes):
        s0 = int(round((0.03 + idx * 0.056) * sr))
        if s0 >= n:
            break
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.003) * np.exp(-(3.6 + 0.25 * idx) * tc)
        ch = (
            0.60 * np.sin(math.tau * freq * tc)
            + 0.28 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-6.5 * tc)
            + 0.12 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-11.0 * tc)
        )
        out[s0:] += ch * env * (0.26 if idx < 4 else 0.22)

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.090, np.clip((dur - t) / 0.090, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_player_shield_crack(dur=0.42, sr=BGM_SR):
    """44.1 kHz crisp crystalline personal armor-break glass shatter + warning drop (~0.42s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267202)
    out = np.zeros(n, dtype=np.float64)

    # 1. Tight low-mid shield collapse thump (220 -> 72 Hz)
    cph = math.tau * (72.0 * t + (148.0 / 26.0) * (1.0 - np.exp(-26.0 * t)))
    out += np.sin(cph) * np.minimum(1.0, t / 0.0015) * np.exp(-16.0 * t) * 0.56

    # 2. Crystalline glass-shard fracture pings (bright high resonant cluster)
    wn = rng.uniform(-1.0, 1.0, size=n)
    crisp = (wn - _one_pole_lp(wn, 0.42)) * np.minimum(1.0, t / 0.0012) * np.exp(-24.0 * t)
    out += crisp * 0.52
    shards = [
        (0.000, 2217.46, 0.28, 13.0),
        (0.018, 3135.96, 0.26, 15.0),
        (0.042, 2637.02, 0.24, 14.0),
        (0.072, 3951.07, 0.20, 16.0),
        (0.112, 1864.66, 0.18, 12.0),
    ]
    for st, freq, amp, dec in shards:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.001) * np.exp(-dec * tc)
        out[s0:] += (0.65 * np.sin(math.tau * freq * tc) + 0.35 * np.sin(math.tau * (freq * 1.414) * tc)) * env * amp

    out = np.tanh(out * 1.08)
    fade_out = np.where(t > dur - 0.050, np.clip((dur - t) / 0.050, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_storm_runner_surge(dur=0.44, sr=BGM_SR):
    """44.1 kHz uplifting tailwind rush + motivating lavender wind-chime lift (~0.44s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = np.clip(t / max(0.01, dur), 0.0, 1.0)
    rng = np.random.default_rng(20267203)
    out = np.zeros(n, dtype=np.float64)

    # 1. Silky forward tailwind swoosh (rising airy slipstream)
    wn = rng.uniform(-1.0, 1.0, size=n)
    wind = (_one_pole_lp(wn, 0.38) - _one_pole_lp(wn, 0.08)) * (np.sin(math.pi * p) ** 0.72)
    wf = 310.0 + 490.0 * (1.0 - np.exp(-7.5 * t))
    wph = np.cumsum(math.tau * wf / float(sr))
    out += wind * 0.56 + np.sin(wph) * np.minimum(1.0, t / 0.012) * np.exp(-5.8 * t) * 0.30

    # 2. Motivating wind-chime upward interval (D5 -> A5 -> D6)
    for st, freq, amp in [(0.025, 587.33, 0.22), (0.085, 880.00, 0.24), (0.145, 1174.66, 0.22)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.003) * np.exp(-8.2 * tc)
        out[s0:] += (0.72 * np.sin(math.tau * freq * tc) + 0.28 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-13.0 * tc)) * env * amp

    out = np.tanh(out * 1.06)
    fade_out = np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_forge_quick_hotkey(dur=0.26, sr=BGM_SR):
    """44.1 kHz snappy warm walnut-brass key click + tiny anvil spark glint (~0.26s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267204)
    out = np.zeros(n, dtype=np.float64)

    # 1. Warm carved-wood tactile clack (0.00s)
    wn = rng.uniform(-1.0, 1.0, size=n)
    clack = (_one_pole_lp(wn, 0.32) - _one_pole_lp(wn, 0.08)) * np.minimum(1.0, t / 0.001) * np.exp(-72.0 * t)
    wood = np.sin(math.tau * 340.0 * t) * np.exp(-48.0 * t) * 0.42
    out += clack * 0.72 + wood

    # 2. Crisp brass-ember confirmation ping (t=0.02s, C6 -> G6)
    for st, freq, amp in [(0.015, 1046.50, 0.28), (0.048, 1567.98, 0.26)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0015) * np.exp(-14.0 * tc)
        out[s0:] += (0.70 * np.sin(math.tau * freq * tc) + 0.30 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-22.0 * tc)) * env * amp

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.032, np.clip((dur - t) / 0.032, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


def gen_forecast_zone_lock(dur=0.48, sr=BGM_SR):
    """44.1 kHz resonant golden compass bell chime locking future safe zone (~0.48s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)

    # Warm golden compass lock bell (G5 + B5 + D6 + G6)
    for st, freq, amp, dec in [
        (0.004, 783.99, 0.32, 6.2),
        (0.042, 987.77, 0.28, 6.0),
        (0.082, 1174.66, 0.30, 5.5),
        (0.125, 1567.98, 0.34, 4.8),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0025) * np.exp(-dec * tc)
        bell = (
            0.64 * np.sin(math.tau * freq * tc)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-9.0 * tc)
            + 0.10 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-13.0 * tc)
        )
        out[s0:] += bell * env * amp

    out = np.tanh(out * 1.05)
    fade_out = np.where(t > dur - 0.060, np.clip((dur - t) / 0.060, 0.0, 1.0), 1.0)
    out *= fade_out
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 73 44.1 kHz AAA 2-STORY HOUSE OVERHAUL AUDIO SUITE (270 WAV MILESTONE)
# ---------------------------------------------------------------------------
def gen_balcony_wind_leap(dur=0.68, sr=BGM_SR):
    """44.1 kHz airy Studio Ghibli updraft gust + ascending glass wind-chime arpeggio (~0.68s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267301)
    # 1. Warm airy updraft whoosh sweeping upward
    noise = rng.standard_normal(n)
    k = np.hanning(31)
    k /= np.sum(k)
    whoosh_base = np.convolve(noise, k, mode="same")
    sweep_f = 240.0 + 780.0 * (1.0 - np.exp(-5.2 * t))
    sweep_ph = np.cumsum(math.tau * sweep_f / float(sr))
    gust = (0.55 * whoosh_base + 0.45 * np.sin(sweep_ph)) * np.minimum(1.0, t / 0.045) * np.exp(-3.4 * t) * 0.48
    # 2. Ascending glass wind-chime arpeggio (A5 -> C#6 -> E6 -> A6)
    chime = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.02, 880.0, 0.24), (0.075, 1108.73, 0.25), (0.13, 1318.51, 0.27), (0.195, 1760.0, 0.30)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.003) * np.exp(-5.2 * tc)
        chime[s0:] += (0.68 * np.sin(math.tau * freq * tc) + 0.24 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-9.0 * tc)) * env * amp
    out = np.tanh((gust + chime) * 1.12)
    out *= np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_upper_chest_jackpot(dur=0.84, sr=BGM_SR):
    """44.1 kHz Floor 2 High-Tier Gold Chest harp arpeggio & shimmering shard cascade (~0.84s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    notes = [
        (0.005, 587.33, 0.25),
        (0.055, 739.99, 0.26),
        (0.105, 880.00, 0.27),
        (0.160, 1174.66, 0.30),
        (0.220, 1479.98, 0.29),
        (0.285, 1760.00, 0.32),
        (0.355, 2349.32, 0.28),
    ]
    for st, freq, amp in notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.003) * np.exp(-4.2 * tc)
        out[s0:] += (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-7.5 * tc)
            + 0.10 * np.sin(math.tau * (freq * 3.0) * tc) * np.exp(-12.0 * tc)
        ) * env * amp
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_high_ground_overwatch_lock(dur=0.34, sr=BGM_SR):
    """44.1 kHz crisp crystalline focus chime when claiming a Floor 2 Overwatch vantage (~0.34s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.004, 1318.51, 0.24), (0.055, 1975.53, 0.28)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0025) * np.exp(-9.5 * tc)
        out[s0:] += (0.72 * np.sin(math.tau * freq * tc) + 0.28 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-14.0 * tc)) * env * amp
    out = np.tanh(out * 1.04)
    out *= np.where(t > dur - 0.045, np.clip((dur - t) / 0.045, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_exterior_stair_ascend(dur=0.30, sr=BGM_SR):
    """44.1 kHz warm exterior timber staircase double-step + subtle wind-bell accent (~0.30s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267304)
    out = np.zeros(n, dtype=np.float64)
    for st, f0, amp in [(0.008, 165.0, 0.38), (0.125, 192.0, 0.34)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        thump = np.sin(math.tau * f0 * tc * np.exp(-3.5 * tc)) * np.exp(-24.0 * tc)
        tap = rng.standard_normal(n - s0) * np.exp(-52.0 * tc) * 0.22
        out[s0:] += (thump + tap) * amp
    chime_env = np.minimum(1.0, t / 0.008) * np.exp(-11.0 * t)
    out += np.sin(math.tau * 1046.5 * t) * chime_env * 0.14
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.04, np.clip((dur - t) / 0.04, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_townhouse_plaza_bell(dur=0.52, sr=BGM_SR):
    """44.1 kHz warm sunlit Studio Ghibli village brass bell chime for Floor 2 bonus loot (~0.52s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for st, freq, amp, dec in [(0.004, 523.25, 0.28, 5.4), (0.068, 783.99, 0.28, 5.0), (0.138, 1046.50, 0.34, 4.4)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.003) * np.exp(-dec * tc)
        out[s0:] += (
            0.62 * np.sin(math.tau * freq * tc)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-8.5 * tc)
            + 0.12 * np.sin(math.tau * (freq * 2.756) * tc) * np.exp(-12.5 * tc)
        ) * env * amp
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 74 44.1 kHz P0 HOTFIX, COZY TOUR & FINAL COLLAPSE AUDIO SUITE (275 WAV MILESTONE)
# ---------------------------------------------------------------------------
def gen_chicken_clutch_shave_chime(dur=0.42, sr=BGM_SR):
    """44.1 kHz bright ascending sky-blue celesta chime when Chicken Peck/Egg shaves revive timer (~0.42s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.004, 783.99, 0.25), (0.052, 987.77, 0.26), (0.102, 1174.66, 0.28), (0.155, 1567.98, 0.32)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0025) * np.exp(-7.5 * tc)
        out[s0:] += (
            0.70 * np.sin(math.tau * freq * tc)
            + 0.22 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-12.0 * tc)
            + 0.08 * np.sin(math.tau * (freq * 3.0) * tc) * np.exp(-16.0 * tc)
        ) * env * amp
    out = np.tanh(out * 1.08)
    out *= np.where(t > dur - 0.055, np.clip((dur - t) / 0.055, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_weapon_inspect_flourish(dur=0.48, sr=BGM_SR):
    """44.1 kHz crisp weapon spin swoosh + shimmering harmonic steel ring on [V] inspect (~0.48s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267402)
    noise = rng.standard_normal(n)
    k = np.hanning(25)
    k /= np.sum(k)
    swish = np.convolve(noise, k, mode="same") * np.minimum(1.0, t / 0.025) * np.exp(-9.0 * t) * 0.34
    ring = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.045, 1046.50, 0.24), (0.110, 1567.98, 0.28), (0.165, 2093.00, 0.22)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.002) * np.exp(-7.2 * tc)
        ring[s0:] += (0.64 * np.sin(math.tau * freq * tc) + 0.36 * np.sin(math.tau * (freq * 2.41) * tc) * np.exp(-13.0 * tc)) * env * amp
    out = np.tanh((swish + ring) * 1.08)
    out *= np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_sandbox_tool_click(dur=0.28, sr=BGM_SR):
    """44.1 kHz warm wooden Atelier click + soft cozy Studio bell pop for Practice Sandbox (~0.28s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    wood = np.sin(math.tau * 340.0 * t * np.exp(-4.0 * t)) * np.minimum(1.0, t / 0.002) * np.exp(-32.0 * t) * 0.42
    chime = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.006, 659.25, 0.24), (0.048, 987.77, 0.28)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.002) * np.exp(-13.0 * tc)
        chime[s0:] += (0.74 * np.sin(math.tau * freq * tc) + 0.26 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-18.0 * tc)) * env * amp
    out = np.tanh((wood + chime) * 1.06)
    out *= np.where(t > dur - 0.035, np.clip((dur - t) / 0.035, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_ally_forge_stoke_sync(dur=0.56, sr=BGM_SR):
    """44.1 kHz warm Duo bellows surge + triumphant hearth chime harmony for allied Forge stoke (~0.56s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267404)
    noise = rng.standard_normal(n)
    k = np.hanning(39)
    k /= np.sum(k)
    bellows = np.convolve(noise, k, mode="same") * np.minimum(1.0, t / 0.035) * np.exp(-5.4 * t) * 0.42
    chord = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.020, 587.33, 0.22), (0.070, 739.99, 0.24), (0.125, 880.00, 0.26), (0.185, 1174.66, 0.30)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.004) * np.exp(-5.0 * tc)
        chord[s0:] += (0.66 * np.sin(math.tau * freq * tc) + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-9.0 * tc)) * env * amp
    out = np.tanh((bellows + chord) * 1.08)
    out *= np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_blitz_final_collapse_horn(dur=0.88, sr=BGM_SR):
    """44.1 kHz heroic Ghibli French horn fifth + crystalline chime tail for Closing-to-0 Storm (~0.88s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for st, base_f, amp, dec in [(0.008, 293.66, 0.38, 2.3), (0.165, 440.00, 0.42, 2.1)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.035) * np.exp(-dec * tc)
        vib = 1.0 + 0.0045 * np.sin(math.tau * 5.2 * tc)
        ph = np.cumsum(math.tau * base_f * vib / float(sr))
        horn = (
            0.55 * np.sin(ph)
            + 0.28 * np.sin(2.0 * ph) * np.exp(-1.5 * tc)
            + 0.14 * np.sin(3.0 * ph) * np.exp(-2.8 * tc)
            + 0.07 * np.sin(4.0 * ph) * np.exp(-4.2 * tc)
        )
        out[s0:] += horn * env * amp
    # Subtle silver overtone chime announcing final circle collapse
    s_ch = int(round(0.22 * sr))
    if s_ch < n:
        tc = np.arange(n - s_ch, dtype=np.float64) / float(sr)
        out[s_ch:] += np.sin(math.tau * 1760.0 * tc) * np.minimum(1.0, tc / 0.005) * np.exp(-4.8 * tc) * 0.14
    out = np.tanh(out * 1.12)
    out *= np.where(t > dur - 0.11, np.clip((dur - t) / 0.11, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 75 44.1 kHz COMBAT BALANCE 3.0, CROUCH COVER & MOUNT ABSORB AUDIO SUITE (280 WAV MILESTONE)
# ---------------------------------------------------------------------------
def gen_crouch_cloth_rustle(dur=0.26, sr=BGM_SR):
    """44.1 kHz soft warm Studio Ghibli cloak/linen crouch rustle + subtle leather creak (~0.26s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267501)
    noise = rng.standard_normal(n)
    k = np.hanning(33)
    k /= np.sum(k)
    cloth = np.convolve(noise, k, mode="same") * np.minimum(1.0, t / 0.028) * np.exp(-13.5 * t) * 0.45
    thump = np.sin(math.tau * 180.0 * t * np.exp(-4.5 * t)) * np.exp(-26.0 * t) * 0.18
    out = np.tanh((cloth + thump) * 1.08)
    out *= np.where(t > dur - 0.035, np.clip((dur - t) / 0.035, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_empowered_strike_ready(dur=0.40, sr=BGM_SR):
    """44.1 kHz crisp sunlit wind-harp harmonic chime signaling Empowered Strike (+20% DMG) ready (~0.40s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.004, 659.25, 0.24), (0.050, 987.77, 0.27), (0.100, 1318.51, 0.30)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.0025) * np.exp(-8.5 * tc)
        out[s0:] += (0.72 * np.sin(math.tau * freq * tc) + 0.28 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-13.0 * tc)) * env * amp
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.05, np.clip((dur - t) / 0.05, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_empowered_strike_impact(dur=0.46, sr=BGM_SR):
    """44.1 kHz punchy crystalline elemental burst impact for Empowered Strike (+20% DMG) (~0.46s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267503)
    punch = np.sin(math.tau * 220.0 * t * np.exp(-6.5 * t)) * np.exp(-18.0 * t) * 0.44
    crackle = rng.standard_normal(n) * np.exp(-24.0 * t) * 0.22
    chime = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.006, 880.00, 0.26), (0.042, 1318.51, 0.28), (0.088, 1760.00, 0.26)]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.002) * np.exp(-7.8 * tc)
        chime[s0:] += (0.68 * np.sin(math.tau * freq * tc) + 0.32 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-11.0 * tc)) * env * amp
    out = np.tanh((punch + crackle + chime) * 1.12)
    out *= np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_mount_armor_shrug(dur=0.38, sr=BGM_SR):
    """44.1 kHz resonant brass saddle-plate deflection ring when Pony Absorb shrugs off damage (~0.38s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267504)
    clang = (
        0.52 * np.sin(math.tau * 587.33 * t)
        + 0.30 * np.sin(math.tau * 1174.66 * t) * np.exp(-7.0 * t)
        + 0.18 * np.sin(math.tau * 1618.0 * t) * np.exp(-11.5 * t)
    ) * np.minimum(1.0, t / 0.002) * np.exp(-9.2 * t) * 0.46
    spark = rng.standard_normal(n) * np.exp(-38.0 * t) * 0.20
    out = np.tanh((clang + spark) * 1.10)
    out *= np.where(t > dur - 0.045, np.clip((dur - t) / 0.045, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_balcony_leap_charge_hum(dur=0.52, sr=BGM_SR):
    """44.1 kHz airy harmonic wind-ring hum signaling [SPACE] Balcony Wind-Leap is ready (~0.52s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267505)
    noise = rng.standard_normal(n)
    k = np.hanning(45)
    k /= np.sum(k)
    breeze = np.convolve(noise, k, mode="same") * np.minimum(1.0, t / 0.06) * np.exp(-3.6 * t) * 0.26
    env = np.minimum(1.0, t / 0.055) * np.exp(-4.0 * t)
    hum = (
        0.48 * np.sin(math.tau * 523.25 * t)
        + 0.32 * np.sin(math.tau * 783.99 * t)
        + 0.20 * np.sin(math.tau * 1046.50 * t)
    ) * env * 0.30
    out = np.tanh((breeze + hum) * 1.06)
    out *= np.where(t > dur - 0.075, np.clip((dur - t) / 0.075, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 76 44.1 kHz UX, SMART PING, FORGE TAB, MAP PRESET & ONBOARDING WAVs (285/285!)
# ---------------------------------------------------------------------------
def gen_onboarding_step_complete(dur=0.56, sr=BGM_SR):
    """44.1 kHz joyful Ghibli marimba + celesta rising 5-note onboarding chime (~0.56s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    notes = [
        (0.00, 523.25, 0.30),
        (0.065, 659.25, 0.32),
        (0.130, 783.99, 0.34),
        (0.195, 880.00, 0.32),
        (0.265, 1046.50, 0.38),
    ]
    for st, freq, amp in notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        tc = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tc / 0.003) * np.exp(-8.5 * tc)
        marimba = (
            0.66 * np.sin(math.tau * freq * tc)
            + 0.24 * np.sin(math.tau * (freq * 2.0) * tc) * np.exp(-12.0 * tc)
            + 0.10 * np.sin(math.tau * (freq * 3.98) * tc) * np.exp(-24.0 * tc)
        )
        out[s0:] += marimba * env * amp
    out = np.tanh(out * 1.12)
    out *= np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_ping_wheel_slice_tick(dur=0.18, sr=BGM_SR):
    """44.1 kHz crisp tactile carved-wood radial detent tick + subtle brass ping (~0.18s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267602)
    click = rng.standard_normal(n) * np.minimum(1.0, t / 0.001) * np.exp(-140.0 * t) * 0.28
    wood = np.sin(math.tau * (980.0 - 260.0 * np.minimum(1.0, t / 0.03)) * t) * np.minimum(1.0, t / 0.0012) * np.exp(-42.0 * t) * 0.42
    bell = np.sin(math.tau * 1760.0 * t) * np.minimum(1.0, t / 0.002) * np.exp(-24.0 * t) * 0.20
    out = np.tanh((click + wood + bell) * 1.15)
    out *= np.where(t > dur - 0.025, np.clip((dur - t) / 0.025, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_ping_need_heal_chime(dur=0.48, sr=BGM_SR):
    """44.1 kHz emerald potion vial clink + friendly 3-note duo heal-share chime (~0.48s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    # Soft glass vial bubbles
    for bt, bf in [(0.01, 680.0), (0.055, 860.0), (0.10, 1080.0)]:
        b0 = int(round(bt * sr))
        if b0 < n:
            tc = np.arange(n - b0, dtype=np.float64) / float(sr)
            b_env = np.minimum(1.0, tc / 0.004) * np.exp(-38.0 * tc)
            out[b0:] += np.sin(math.tau * (bf + 280.0 * tc) * tc) * b_env * 0.24
    # Warm emerald triad (D5 -> F#5 -> A5)
    for st, freq, amp in [(0.04, 587.33, 0.30), (0.13, 739.99, 0.32), (0.22, 880.00, 0.36)]:
        s0 = int(round(st * sr))
        if s0 < n:
            tc = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, tc / 0.004) * np.exp(-7.5 * tc)
            out[s0:] += (0.72 * np.sin(math.tau * freq * tc) + 0.28 * np.sin(math.tau * freq * 2.0 * tc) * np.exp(-12.0 * tc)) * env * amp
    out = np.tanh(out * 1.10)
    out *= np.where(t > dur - 0.05, np.clip((dur - t) / 0.05, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_forge_tab_flip(dur=0.24, sr=BGM_SR):
    """44.1 kHz illuminated parchment folio turn + warm brass clasp click (~0.24s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267604)
    noise = rng.standard_normal(n)
    k = np.hanning(25)
    k /= np.sum(k)
    rustle = (noise - np.convolve(noise, k, mode="same")) * np.sin(math.pi * np.clip(t / 0.14, 0.0, 1.0)) * np.exp(-12.0 * t) * 0.34
    clasp = np.sin(math.tau * 1318.51 * t) * np.minimum(1.0, t / 0.0015) * np.exp(-28.0 * t) * 0.26
    warmth = np.sin(math.tau * 659.25 * t) * np.minimum(1.0, t / 0.004) * np.exp(-18.0 * t) * 0.18
    out = np.tanh((rustle + clasp + warmth) * 1.12)
    out *= np.where(t > dur - 0.03, np.clip((dur - t) / 0.03, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_map_preset_switch(dur=0.28, sr=BGM_SR):
    """44.1 kHz cartographer vellum rustle + twin compass harmonic ping (~0.28s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267605)
    noise = rng.standard_normal(n)
    k = np.hanning(31)
    k /= np.sum(k)
    vellum = (noise - np.convolve(noise, k, mode="same")) * np.minimum(1.0, t / 0.015) * np.exp(-16.0 * t) * 0.30
    p1 = np.sin(math.tau * 880.0 * t) * np.minimum(1.0, t / 0.002) * np.exp(-18.0 * t) * 0.26
    s2 = int(round(0.065 * sr))
    p2 = np.zeros(n, dtype=np.float64)
    if s2 < n:
        tc = np.arange(n - s2, dtype=np.float64) / float(sr)
        p2[s2:] = np.sin(math.tau * 1318.51 * tc) * np.minimum(1.0, tc / 0.002) * np.exp(-14.0 * tc) * 0.28
    out = np.tanh((vellum + p1 + p2) * 1.12)
    out *= np.where(t > dur - 0.04, np.clip((dur - t) / 0.04, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_duel_round_countdown_beep(dur=0.28, sr=BGM_SR):
    """44.1 kHz crisp Ghibli arena brass-woodblock countdown pulse (~0.28s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    wood = np.sin(math.tau * 784.0 * t) * np.minimum(1.0, t / 0.002) * np.exp(-15.0 * t) * 0.45
    over = np.sin(math.tau * 1568.0 * t) * np.minimum(1.0, t / 0.0015) * np.exp(-22.0 * t) * 0.24
    sub = np.sin(math.tau * 392.0 * t) * np.minimum(1.0, t / 0.003) * np.exp(-12.0 * t) * 0.22
    out = np.tanh((wood + over + sub) * 1.15)
    out *= np.where(t > dur - 0.04, np.clip((dur - t) / 0.04, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_duel_round_go_gong(dur=0.95, sr=BGM_SR):
    """44.1 kHz ceremonial bronze arena gong + golden fanfare shimmer (~0.95s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267702)
    strike = (rng.standard_normal(n) * 0.28) * np.minimum(1.0, t / 0.003) * np.exp(-28.0 * t)
    gong = (
        0.44 * np.sin(math.tau * 196.0 * t) * np.exp(-2.6 * t)
        + 0.30 * np.sin(math.tau * 293.66 * t) * np.exp(-3.2 * t)
        + 0.26 * np.sin(math.tau * 392.0 * t) * np.exp(-3.8 * t)
        + 0.20 * np.sin(math.tau * 587.33 * t) * np.exp(-5.0 * t)
        + 0.14 * np.sin(math.tau * 816.0 * t) * np.exp(-7.2 * t)
    ) * np.minimum(1.0, t / 0.006)
    chime = (
        0.22 * np.sin(math.tau * 1046.5 * t) * np.exp(-5.5 * t)
        + 0.18 * np.sin(math.tau * 1318.5 * t) * np.exp(-6.2 * t)
    ) * np.minimum(1.0, t / 0.012)
    out = np.tanh((strike + gong + chime) * 1.10)
    out *= np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_lan_peer_ready_chime(dur=0.42, sr=BGM_SR):
    """44.1 kHz warm dual-bell LAN teammate ready chime (~0.42s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    b1 = (0.52 * np.sin(math.tau * 659.25 * t) + 0.24 * np.sin(math.tau * 1318.5 * t)) * np.minimum(1.0, t / 0.003) * np.exp(-8.5 * t)
    s2 = int(round(0.095 * sr))
    b2 = np.zeros(n, dtype=np.float64)
    if s2 < n:
        tc = np.arange(n - s2, dtype=np.float64) / float(sr)
        b2[s2:] = (0.56 * np.sin(math.tau * 987.77 * tc) + 0.24 * np.sin(math.tau * 1975.5 * tc)) * np.minimum(1.0, tc / 0.003) * np.exp(-7.2 * tc)
    out = np.tanh((b1 + b2) * 1.05)
    out *= np.where(t > dur - 0.05, np.clip((dur - t) / 0.05, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_bot_smoke_veil_vanish(dur=0.52, sr=BGM_SR):
    """44.1 kHz silky spirit-smoke veil puff + soft bamboo wind chime (~0.52s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267704)
    w = rng.standard_normal(n)
    puff = (_one_pole_lp(w, 0.24) - _one_pole_lp(w, 0.05)) * np.minimum(1.0, t / 0.018) * np.exp(-6.5 * t) * 1.35
    chime = (0.24 * np.sin(math.tau * 1174.66 * t) + 0.14 * np.sin(math.tau * 1760.0 * t)) * np.minimum(1.0, t / 0.010) * np.exp(-9.5 * t)
    sub = np.sin(math.tau * (160.0 - 70.0 * np.clip(t / 0.22, 0.0, 1.0)) * t) * np.minimum(1.0, t / 0.005) * np.exp(-11.0 * t) * 0.30
    out = np.tanh((puff + chime + sub) * 1.10)
    out *= np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_spectator_ping_whisper(dur=0.36, sr=BGM_SR):
    """44.1 kHz airy ethereal spirit-bell whisper ping for Duo Spectator (~0.36s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(20267705)
    air = (_one_pole_lp(rng.standard_normal(n), 0.32) - _one_pole_lp(rng.standard_normal(n), 0.14)) * np.minimum(1.0, t / 0.020) * np.exp(-9.0 * t) * 0.35
    bell = (
        0.42 * np.sin(math.tau * 1046.5 * t) * np.exp(-7.5 * t)
        + 0.26 * np.sin(math.tau * 1567.98 * t) * np.exp(-9.0 * t)
        + 0.16 * np.sin(math.tau * 2093.0 * t) * np.exp(-12.0 * t)
    ) * np.minimum(1.0, t / 0.006)
    out = np.tanh((air + bell) * 1.08)
    out *= np.where(t > dur - 0.05, np.clip((dur - t) / 0.05, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# WAVE 2 STUDIO GHIBLI 44.1 kHz ORCHESTRAL BGM SYNTHESIZER (Vectorized Seamless Loop)
# ---------------------------------------------------------------------------
def _midi_hz(midi_note):
    return 440.0 * (2.0 ** ((midi_note - 69.0) / 12.0))


def _mix_wrap_1d(buf, n0, sig):
    total_n = buf.shape[0]
    n0 = int(n0) % total_n
    m = sig.shape[0]
    if m <= 0:
        return
    if n0 + m <= total_n:
        buf[n0:n0 + m] += sig
    else:
        first = total_n - n0
        buf[n0:] += sig[:first]
        rem = m - first
        pos = first
        while rem > 0:
            chunk = min(rem, total_n)
            buf[:chunk] += sig[pos:pos + chunk]
            pos += chunk
            rem -= chunk


def _mix_wrap(buf, n0, sig, pan=0.0):
    """Mix mono sig into 1D mono or 2D (2, N) stereo wrap-around buffer with equal-power pan [-1..+1]."""
    if buf.ndim == 2 and buf.shape[0] == 2:
        p = max(-1.0, min(1.0, float(pan)))
        angle = (p + 1.0) * (math.pi * 0.25)
        _mix_wrap_1d(buf[0], n0, sig * math.cos(angle))
        _mix_wrap_1d(buf[1], n0, sig * math.sin(angle))
    else:
        _mix_wrap_1d(buf, n0, sig)


def _mix_wrap_stereo(buf, n0, sig_l, sig_r):
    """Mix stereo (sig_l, sig_r) into 2D (2, N) stereo or 1D mono wrap-around buffer."""
    if buf.ndim == 2 and buf.shape[0] == 2:
        _mix_wrap_1d(buf[0], n0, sig_l)
        _mix_wrap_1d(buf[1], n0, sig_r)
    else:
        _mix_wrap_1d(buf, n0, 0.5 * (sig_l + sig_r))


def _fast_noise_bp(n_len, sr, lo_hz, hi_hz, rng):
    """Lightweight deterministic bandpass noise burst for instrument attack transients."""
    w = rng.standard_normal(n_len)
    if n_len < 32:
        return w
    return _fft_filter(w, sr=sr, hp_hz=lo_hz, lp_hz=hi_hz, order=2, is_loop=False)


def _add_felt_piano(buf, start_s, dur_s, midi_note, amp=0.20, sr=BGM_SR):
    """Studio felt-hammer Ghibli piano: velocity-shaped inharmonicity, woody hammer transient, dual-stage decay & stereo key-spread."""
    hz = _midi_hz(midi_note)
    nyq = 0.46 * float(sr)
    n0 = int(round(start_s * sr))
    tail_s = dur_s + 0.85
    n_len = max(1, int(round(tail_s * sr)))
    t = np.arange(n_len, dtype=np.float64) / float(sr)
    vel = max(0.35, min(1.35, float(amp) / 0.20))
    rng = np.random.default_rng((int(round(start_s * 1000.0)) * 131 + int(midi_note) * 17 + 101) & 0xFFFFFFFF)

    # Dual-stage natural piano envelope (fast strike bloom + singing sustain + soft damper release)
    att_s = max(0.004, 0.011 - 0.004 * min(1.0, vel))
    att = 1.0 - np.exp(-t / (att_s * 0.35))
    tau_fast = max(0.11, min(0.38, 0.22 * (261.6 / max(65.0, hz)) ** 0.35))
    tau_slow = max(0.60, min(2.40, (dur_s * 1.35 + 0.35) * (261.6 / max(65.0, hz)) ** 0.25))
    dec = 0.56 * np.exp(-t / tau_fast) + 0.44 * np.exp(-t / tau_slow)
    rel = np.where(t > dur_s, np.exp(-7.5 * np.maximum(0.0, t - dur_s)), 1.0)

    # Piano string stiffness inharmonicity B
    B = min(0.0018, 0.00011 * (hz / 261.63) ** 0.85)
    sig = np.zeros(n_len, dtype=np.float64)
    # 3-string unison chorus on fundamental & 2nd partial
    w0 = math.tau * hz * t
    sig += 0.46 * np.sin(w0 * 0.99952) + 0.54 * np.sin(w0) + 0.44 * np.sin(w0 * 1.00055)
    # Velocity-shaped harmonics with faster decay for higher partials (warm dynamic low-pass sweep!)
    for k in range(2, 10):
        fk = k * hz * math.sqrt(1.0 + B * k * k)
        if fk >= nyq:
            break
        wk = math.tau * fk * t
        h_amp = (vel ** (0.28 * (k - 1))) / (k ** 1.62)
        if k == 2:
            h_amp *= 0.88
        h_dec = np.exp(-(1.2 + 1.05 * (k ** 1.22) * (1.25 - 0.25 * min(1.2, vel))) * t)
        if k <= 3:
            sig += h_amp * (0.62 * np.sin(wk) + 0.38 * np.sin(wk * 1.00048)) * h_dec
        else:
            sig += h_amp * np.sin(wk) * h_dec

    # Woody felt-hammer thump & soft mechanical key transient (~22 ms)
    nh = min(n_len, int(round(0.028 * sr)))
    if nh >= 16:
        th = t[:nh]
        hammer_noise = _fast_noise_bp(nh, sr, 280.0, 1450.0 * (0.8 + 0.3 * vel), rng)
        hammer_knock = np.sin(math.tau * min(520.0, 190.0 + hz * 0.45) * th) * np.exp(-190.0 * th)
        hammer_env = np.exp(-115.0 * th) * np.minimum(1.0, th / 0.0012)
        sig[:nh] += (hammer_noise * 0.22 + hammer_knock * 0.14) * hammer_env * (0.7 + 0.5 * vel)

    # Subtle natural octave soundboard warmth
    if hz * 0.5 >= 55.0:
        sig += 0.045 * np.sin(0.5 * w0) * np.exp(-2.8 * t)

    # Gentle stereo keyboard tracking (low notes slightly left, high notes right-of-center)
    pan = max(-0.46, min(0.38, -0.18 + (midi_note - 60.0) * 0.016))
    _mix_wrap(buf, n0, sig * att * dec * rel * (amp * 0.72), pan=pan)


def _add_pizzicato_bass(buf, start_s, dur_s, midi_note, amp=0.22, sr=BGM_SR):
    """Warm orchestral upright pizzicato bass / cello body with woody resonance and sub-fundamental."""
    hz = _midi_hz(midi_note)
    n0 = int(round(start_s * sr))
    n_len = max(1, int(round(min(dur_s + 0.48, 1.65) * sr)))
    t = np.arange(n_len, dtype=np.float64) / float(sr)
    rng = np.random.default_rng((int(round(start_s * 1000.0)) * 73 + int(midi_note) * 29 + 202) & 0xFFFFFFFF)

    att = np.minimum(1.0, t / 0.005)
    dec = 0.65 * np.exp(-4.8 * t) + 0.35 * np.exp(-2.2 * t)
    # Realistic gut-string upward pluck tension settling in ~26 ms
    phase = math.tau * hz * (t + 0.017 * (1.0 - np.exp(-t / 0.024)) * 0.024)
    sig = (
        0.92 * np.sin(phase)
        + 0.38 * np.sin(2.0 * phase) * np.exp(-5.4 * t)
        + 0.16 * np.sin(3.0 * phase) * np.exp(-9.2 * t)
        + 0.07 * np.sin(4.0 * phase) * np.exp(-14.5 * t)
        + 0.03 * np.sin(5.0 * phase) * np.exp(-20.0 * t)
    )
    # Warm low-mid upright bass wooden body resonance (~145 Hz & ~235 Hz)
    body = (
        0.16 * np.sin(math.tau * 145.0 * t) * np.exp(-26.0 * t)
        + 0.09 * np.sin(math.tau * 235.0 * t) * np.exp(-38.0 * t)
    )
    sig += body

    # Soft finger-pluck transient
    npk = min(n_len, int(round(0.022 * sr)))
    if npk >= 16:
        tp = t[:npk]
        pluck = _fast_noise_bp(npk, sr, 180.0, 950.0, rng) * np.exp(-150.0 * tp) * 0.24
        sig[:npk] += pluck

    # Keep bass anchored dead-center for clean low end
    _mix_wrap(buf, n0, sig * att * dec * (amp * 0.88), pan=0.0)


def _add_ocarina_flute(buf, start_s, dur_s, midi_note, amp=0.18, sr=BGM_SR):
    """Expressive wooden flute / ocarina lead: filtered breath chiff transient, warm harmonic rolloff & delayed vibrato."""
    hz = _midi_hz(midi_note)
    n0 = int(round(start_s * sr))
    n_len = max(1, int(round((dur_s + 0.20) * sr)))
    t = np.arange(n_len, dtype=np.float64) / float(sr)
    rng = np.random.default_rng((int(round(start_s * 1000.0)) * 97 + int(midi_note) * 41 + 303) & 0xFFFFFFFF)

    att_s = min(0.085, max(0.032, dur_s * 0.18))
    att = 0.5 - 0.5 * np.cos(math.pi * np.clip(t / att_s, 0.0, 1.0))
    rel = np.where(t < dur_s - 0.05, 1.0, np.clip((dur_s + 0.18 - t) / 0.23, 0.0, 1.0))
    rel = rel * rel * (3.0 - 2.0 * rel)
    # Subtle expressive dynamic breath swell across sustained notes
    swell = 0.90 + 0.10 * np.sin(math.pi * np.clip(t / max(0.05, dur_s), 0.0, 1.0))

    # Gentle upward pitch scoop on entry (-13 cents settling in 32 ms) + warm delayed vibrato
    scoop = (-0.0075 if dur_s >= 0.24 else -0.003) * (1.0 - np.exp(-t / 0.032)) * 0.032
    vib_rate = 5.15 + float(rng.uniform(-0.22, 0.26))
    vib_depth = 0.0046 * np.clip((t - 0.12) / 0.20, 0.0, 1.0)
    vib_int = -(vib_depth / (math.tau * vib_rate)) * (np.cos(math.tau * vib_rate * t) - 1.0)
    phase = math.tau * hz * (t + scoop + vib_int)

    # Warm wooden-flute odd/even harmonic rolloff (slight bright bloom on attack)
    bright = 1.0 + 0.35 * np.exp(-t / 0.09)
    sig = (
        0.84 * np.sin(phase)
        + 0.27 * bright * np.sin(2.0 * phase)
        + 0.10 * bright * np.sin(3.0 * phase)
        + 0.036 * np.sin(4.0 * phase)
        + 0.014 * np.sin(5.0 * phase)
    )

    # Soft filtered breath noise transient (chiff) + delicate continuous airy breath
    raw_n = rng.standard_normal(n_len)
    chiff_lo = max(450.0, min(3200.0, hz * 1.3))
    chiff_hi = max(chiff_lo + 600.0, min(6800.0, hz * 4.2))
    chiff = _fft_filter(raw_n, sr=sr, hp_hz=chiff_lo, lp_hz=chiff_hi, order=2, is_loop=False)
    chiff_env = np.minimum(1.0, t / 0.014) * np.exp(-t / 0.055)
    air = _fft_filter(raw_n, sr=sr, hp_hz=1800.0, lp_hz=5800.0, order=1, is_loop=False) * 0.038 * att * rel
    sig += chiff * chiff_env * 0.24 + air

    out = sig * att * rel * swell * (amp * 0.90)
    _mix_wrap(buf, n0, out, pan=0.06)


def _add_celesta(buf, start_s, dur_s, midi_note, amp=0.12, sr=BGM_SR):
    """Crystalline celesta / concert harp sparkle chime with soft felt-mallet tap & subtle inharmonic bar partials."""
    hz = _midi_hz(midi_note)
    nyq = 0.46 * float(sr)
    n0 = int(round(start_s * sr))
    n_len = max(1, int(round((dur_s + 0.58) * sr)))
    t = np.arange(n_len, dtype=np.float64) / float(sr)
    rng = np.random.default_rng((int(round(start_s * 1000.0)) * 53 + int(midi_note) * 19 + 404) & 0xFFFFFFFF)

    att = np.minimum(1.0, t / 0.004)
    dec = 0.55 * np.exp(-4.8 * t) + 0.45 * np.exp(-2.6 * t)
    sig = np.zeros(n_len, dtype=np.float64)
    for ratio, h_amp, h_dec in [(1.0, 1.0, 0.0), (2.0, 0.30, 3.8), (2.998, 0.11, 7.5), (4.006, 0.08, 10.2), (5.42, 0.03, 15.0)]:
        fk = hz * ratio
        if fk < nyq:
            sig += h_amp * np.sin(math.tau * fk * t) * np.exp(-h_dec * t)

    nm = min(n_len, int(round(0.012 * sr)))
    if nm >= 12:
        tm = t[:nm]
        sig[:nm] += _fast_noise_bp(nm, sr, 1800.0, 5400.0, rng) * np.exp(-280.0 * tm) * 0.18

    pan = max(0.14, min(0.46, 0.24 + (midi_note - 78.0) * 0.012))
    _mix_wrap(buf, n0, sig * att * dec * (amp * 0.85), pan=pan)


def _add_strings(buf, start_s, dur_s, midi_notes, amp=0.11, sr=BGM_SR):
    """Lush 7-voice micro-detuned bowed string ensemble: saw/triangle hybrid, slow LFO vibrato & warm low-pass bloom."""
    n0 = int(round(start_s * sr))
    tail_s = dur_s + 0.52
    n_len = max(1, int(round(tail_s * sr)))
    t = np.arange(n_len, dtype=np.float64) / float(sr)
    rng = np.random.default_rng((int(round(start_s * 1000.0)) * 37 + sum(midi_notes) * 13 + 505) & 0xFFFFFFFF)

    # Smooth bowed-attack S-curve & expressive swell
    att_s = min(0.38, max(0.18, dur_s * 0.24))
    att = 0.5 - 0.5 * np.cos(math.pi * np.clip(t / att_s, 0.0, 1.0))
    rel = np.where(t < dur_s, 1.0, np.clip(1.0 - (t - dur_s) / 0.52, 0.0, 1.0))
    rel = rel * rel * (3.0 - 2.0 * rel)
    env = att * rel * (amp * 0.88 / max(1, len(midi_notes)))

    # 7 micro-detuned voices (in cents) spread across the stereo ensemble
    detunes_cents = (-13.0, -8.2, -3.6, 0.0, 4.0, 8.6, 13.5)
    voice_pans = (-0.72, 0.68, -0.38, 0.0, 0.36, -0.58, 0.62)
    vib_onset = np.clip((t - 0.16) / 0.28, 0.0, 1.0)
    nyq = 0.45 * float(sr)

    acc_l = np.zeros(n_len, dtype=np.float64)
    acc_r = np.zeros(n_len, dtype=np.float64)

    for m_idx, m in enumerate(midi_notes):
        base_hz = _midi_hz(m)
        # Warm filter cutoff (lower for cellos, brighter for violins)
        fc = 1850.0 if base_hz < 220.0 else (2600.0 if base_hz < 440.0 else 3100.0)
        v_note_l = np.zeros(n_len, dtype=np.float64)
        v_note_r = np.zeros(n_len, dtype=np.float64)
        for v_i, (cents, vpan) in enumerate(zip(detunes_cents, voice_pans)):
            hz = base_hz * (2.0 ** (cents / 1200.0))
            v_rate = 4.65 + 0.19 * v_i + float(rng.uniform(-0.15, 0.15))
            v_ph0 = float(rng.uniform(0.0, math.tau))
            v_depth = (0.0030 + 0.0004 * (v_i % 3)) * vib_onset
            ph_vib = -(v_depth / (math.tau * v_rate)) * (np.cos(math.tau * v_rate * t + v_ph0) - math.cos(v_ph0))
            phase = math.tau * hz * (t + ph_vib) + float(rng.uniform(0.0, math.tau))
            # Band-limited saw/triangle hybrid with warm wooden body formant & LPF rolloff
            voice = np.zeros(n_len, dtype=np.float64)
            for k in range(1, 8):
                fk = hz * k
                if fk >= nyq or fk > fc * 2.8:
                    break
                # Saw/triangle blend: odd harmonics slightly richer, smooth 2-pole LPF at fc
                saw_w = 1.0 / float(k)
                tri_w = (1.0 / float(k * k)) if (k % 2 == 1) else 0.0
                w_k = 0.62 * saw_w + 0.38 * tri_w
                w_k /= math.sqrt(1.0 + (fk / fc) ** 4)
                # Subtle violin/cello wooden body warmth near 420 Hz & 1350 Hz
                w_k *= 1.0 + 0.22 * math.exp(-((math.log2(max(40.0, fk) / 420.0)) / 0.85) ** 2)
                voice += w_k * np.sin(k * phase)
            angle = (vpan + 1.0) * (math.pi * 0.25)
            v_note_l += voice * math.cos(angle)
            v_note_r += voice * math.sin(angle)
        scale_v = 1.0 / math.sqrt(float(len(detunes_cents)))
        acc_l += v_note_l * scale_v
        acc_r += v_note_r * scale_v

    # Delicate bow-hair rosin whisper for organic orchestral air
    rosin = _fast_noise_bp(n_len, sr, 1300.0, 3900.0, rng) * 0.022
    acc_l = (acc_l + rosin) * env
    acc_r = (acc_r - rosin * 0.7) * env
    _mix_wrap_stereo(buf, n0, acc_l, acc_r)


def _add_timpani(buf, start_s, midi_note, amp=0.20, sr=BGM_SR):
    """Resonant orchestral timpani kettle-drum hit with circular-membrane modes & felt-mallet thump."""
    hz = _midi_hz(midi_note)
    n0 = int(round(start_s * sr))
    n_len = max(1, int(round(0.68 * sr)))
    t = np.arange(n_len, dtype=np.float64) / float(sr)
    rng = np.random.default_rng((int(round(start_s * 1000.0)) * 61 + int(midi_note) * 31 + 606) & 0xFFFFFFFF)

    att = np.minimum(1.0, t / 0.005)
    # Realistic pitch drop on stretched calfskin head
    phase = math.tau * hz * (t + (0.15 / 26.0) * (1.0 - np.exp(-26.0 * t)))
    sig = (
        0.95 * np.sin(phase) * np.exp(-5.4 * t)
        + 0.34 * np.sin(1.504 * phase) * np.exp(-7.8 * t)
        + 0.16 * np.sin(1.98 * phase) * np.exp(-11.5 * t)
        + 0.07 * np.sin(2.44 * phase) * np.exp(-16.0 * t)
    )
    nm = min(n_len, int(round(0.032 * sr)))
    if nm >= 16:
        tm = t[:nm]
        sig[:nm] += _fast_noise_bp(nm, sr, 55.0, 360.0, rng) * np.exp(-110.0 * tm) * 0.36
    _mix_wrap(buf, n0, sig * att * (amp * 0.92), pan=0.0)


def _apply_seamless_hall_reverb(buf, sr=BGM_SR):
    """Light seamless early-reflection room glue (preserving mono or stereo 2D shape; full 2.0s hall is in spatialize_orchestral_stereo)."""
    arr = np.asarray(buf, dtype=np.float64)
    if arr.ndim == 2 and arr.shape[0] == 2:
        out = arr.copy()
        for ch, taps in enumerate([
            [(0.031, 0.09), (0.067, 0.06)],
            [(0.037, 0.09), (0.073, 0.06)],
        ]):
            for delay_s, gain in taps:
                out[ch] += np.roll(arr[ch], int(round(delay_s * sr))) * gain
            out[ch] -= float(np.mean(out[ch]))
        return out
    out = arr.copy()
    for delay_s, gain in [(0.031, 0.09), (0.067, 0.06), (0.113, 0.04)]:
        out += np.roll(arr, int(round(delay_s * sr))) * gain
    out -= float(np.mean(out))
    return out


def gen_bgm_ghibli_menu():
    """Cozy Joe Hisaishi-inspired 3/4 Waltz (44.1 kHz, 40 bars @ 120 BPM = 60.0s, A->A'->Bridge->Return->Coda)."""
    beat = 0.50
    bar = beat * 3.0
    total_bars = 40
    buf = np.zeros((2, int(round(bar * total_bars * BGM_SR))), dtype=np.float64)

    chords_a = [
        (53, [60, 64, 69]),  # Fmaj7
        (55, [62, 67, 71]),  # G6
        (52, [59, 64, 67]),  # Em7
        (57, [60, 64, 69]),  # Am7
        (50, [57, 62, 65]),  # Dm7
        (55, [60, 62, 67]),  # G7sus4
        (48, [60, 64, 67, 74]),  # Cmaj9
        (48, [60, 64, 67, 71]),  # Cmaj7
    ]
    chords_bridge = [
        (57, [60, 64, 69]),  # Am7
        (53, [60, 64, 69]),  # Fmaj7
        (50, [57, 62, 65]),  # Dm7
        (52, [59, 64, 68]),  # E7 (nostalgic Ghibli lift!)
        (57, [60, 64, 69]),  # Am7
        (50, [57, 62, 66]),  # D7
        (50, [57, 62, 65]),  # Dm7
        (55, [59, 62, 67]),  # G7
    ]
    chords_coda = [
        (53, [60, 64, 69]),  # Fmaj7
        (55, [62, 67, 71]),  # G6
        (52, [59, 64, 67]),  # Em7
        (57, [60, 64, 69]),  # Am7
        (50, [57, 62, 65]),  # Dm7
        (55, [60, 62, 67]),  # G9sus4
        (48, [60, 64, 67, 74]),  # Cmaj9
        (48, [60, 64, 67, 72]),  # Cmaj
    ]

    mel_a = [
        (0.0, 1.5, 76), (1.5, 0.5, 79), (2.0, 1.0, 81),
        (3.0, 2.0, 79), (5.0, 1.0, 76),
        (6.0, 1.5, 74), (7.5, 0.5, 76), (8.0, 1.0, 79),
        (9.0, 2.5, 76),
        (12.0, 1.5, 77), (13.5, 0.5, 76), (14.0, 1.0, 74),
        (15.0, 1.5, 72), (16.5, 0.5, 74), (17.0, 1.0, 76),
        (18.0, 2.5, 79), (21.0, 2.5, 76),
    ]
    mel_bridge = [
        (0.0, 1.5, 81), (1.5, 0.5, 83), (2.0, 1.0, 84),
        (3.0, 2.0, 81), (5.0, 1.0, 76),
        (6.0, 1.5, 77), (7.5, 0.5, 79), (8.0, 1.0, 81),
        (9.0, 2.5, 80),
        (12.0, 1.5, 81), (13.5, 0.5, 84), (14.0, 1.0, 86),
        (15.0, 2.0, 84), (17.0, 1.0, 81),
        (18.0, 1.5, 79), (19.5, 0.5, 77), (20.0, 1.0, 76),
        (21.0, 2.5, 74),
    ]
    mel_return = [
        (0.0, 1.5, 76), (1.5, 0.5, 79), (2.0, 1.0, 81),
        (3.0, 1.5, 83), (4.5, 0.5, 81), (5.0, 1.0, 79),
        (6.0, 1.5, 76), (7.5, 0.5, 79), (8.0, 1.0, 84),
        (9.0, 2.5, 81),
        (12.0, 1.5, 84), (13.5, 0.5, 83), (14.0, 1.0, 81),
        (15.0, 1.5, 79), (16.5, 0.5, 76), (17.0, 1.0, 74),
        (18.0, 2.5, 79), (21.0, 2.6, 84),
    ]

    sections = [
        ("intro", chords_a, None),
        ("theme", chords_a, mel_a),
        ("bridge", chords_bridge, mel_bridge),
        ("return", chords_a, mel_return),
        ("coda", chords_coda, mel_a),
    ]

    for sec_i, (sec_name, ch_list, mel) in enumerate(sections):
        sec_bar0 = sec_i * 8
        for bi, (bass, triad) in enumerate(ch_list):
            t0 = (sec_bar0 + bi) * bar
            # Plucked pizzicato bass on beat 1 (and gentle pickup on beat 3 in bridge/return)
            _add_pizzicato_bass(buf, t0, beat * 1.4, bass - 12, 0.20 if sec_name != "intro" else 0.14)
            if sec_name in ("bridge", "return"):
                _add_pizzicato_bass(buf, t0 + beat * 2.0, beat * 0.8, bass - 5, 0.12)
            # Warm felt piano rolling 3/4 arpeggio
            _add_felt_piano(buf, t0, beat * 2.6, bass, 0.20)
            arp_seq = [triad[0], triad[1], triad[2], triad[1], triad[-1]]
            for step_i, mn in enumerate(arp_seq):
                _add_felt_piano(buf, t0 + (0.5 + step_i * 0.5) * beat, beat * 0.95, mn, 0.13 if step_i % 2 == 0 else 0.10)
            # Chamber strings enter warmly after intro
            if sec_name != "intro":
                str_amp = 0.12 if sec_name in ("bridge", "return") else 0.085
                _add_strings(buf, t0, bar, [bass + 12] + triad[:3], str_amp)
            # Delicate celesta sparkles
            _add_celesta(buf, t0 + beat * 1.5, 0.70, triad[-1] + 12, 0.09 if sec_name != "return" else 0.11)
        if mel is not None:
            flute_amp = 0.20 if sec_name == "return" else (0.18 if sec_name in ("theme", "bridge") else 0.14)
            for b_pos, b_dur, mn in mel:
                t_note = (sec_bar0 * 3.0 + b_pos) * beat
                _add_ocarina_flute(buf, t_note, b_dur * beat, mn, flute_amp)
                if sec_name in ("return", "coda"):
                    _add_celesta(buf, t_note, 0.55, mn + 12, 0.055)

    return _apply_seamless_hall_reverb(buf)


def gen_bgm_ghibli_meadow():
    """Bright pastoral Ghibli Meadow Adventure (44.1 kHz, 32 bars @ 128 BPM = 60.0s, G Major)."""
    beat = 60.0 / 128.0
    bar = beat * 4.0
    total_bars = 32
    buf = np.zeros((2, int(round(bar * total_bars * BGM_SR))), dtype=np.float64)

    chords_a = [
        (55, [59, 62, 67]),  # G
        (54, [57, 62, 66]),  # D/F#
        (52, [59, 64, 67]),  # Em7
        (59, [62, 66, 71]),  # Bm7
        (48, [60, 64, 67]),  # Cmaj7
        (59, [62, 67, 71]),  # G/B
        (57, [60, 64, 69]),  # Am7
        (50, [57, 62, 66]),  # D
    ]
    chords_bridge = [
        (48, [60, 64, 67]),  # Cmaj7
        (50, [57, 62, 66]),  # D6
        (59, [62, 66, 71]),  # Bm7
        (52, [59, 64, 67]),  # Em7
        (48, [60, 64, 67]),  # Cmaj7
        (57, [60, 64, 69]),  # Am7
        (50, [57, 62, 67]),  # Dsus4
        (50, [57, 62, 66]),  # D7
    ]

    mel_a = [
        (0.0, 1.0, 79), (1.0, 0.5, 81), (1.5, 0.5, 83), (2.0, 1.5, 86), (3.5, 0.5, 83),
        (4.0, 1.5, 81), (5.5, 0.5, 79), (6.0, 2.0, 78),
        (8.0, 1.0, 76), (9.0, 0.5, 79), (9.5, 0.5, 83), (10.0, 1.5, 81), (11.5, 0.5, 79),
        (12.0, 3.0, 78),
        (16.0, 1.0, 79), (17.0, 0.5, 76), (17.5, 0.5, 79), (18.0, 1.5, 84), (19.5, 0.5, 83),
        (20.0, 1.0, 81), (21.0, 1.0, 79), (22.0, 2.0, 76),
        (24.0, 1.0, 79), (25.0, 1.0, 81), (26.0, 1.0, 83), (27.0, 1.0, 81),
        (28.0, 3.5, 79),
    ]
    mel_a2 = [
        (0.0, 1.0, 83), (1.0, 0.5, 81), (1.5, 0.5, 83), (2.0, 1.5, 86), (3.5, 0.5, 88),
        (4.0, 1.5, 86), (5.5, 0.5, 83), (6.0, 2.0, 81),
        (8.0, 1.0, 79), (9.0, 0.5, 81), (9.5, 0.5, 83), (10.0, 1.5, 86), (11.5, 0.5, 83),
        (12.0, 3.0, 81),
        (16.0, 1.0, 84), (17.0, 0.5, 83), (17.5, 0.5, 81), (18.0, 1.5, 84), (19.5, 0.5, 86),
        (20.0, 1.0, 83), (21.0, 1.0, 81), (22.0, 2.0, 79),
        (24.0, 1.0, 81), (25.0, 1.0, 83), (26.0, 1.0, 86), (27.0, 1.0, 83),
        (28.0, 3.5, 79),
    ]
    mel_bridge = [
        (0.0, 1.5, 84), (1.5, 0.5, 83), (2.0, 1.0, 81), (3.0, 1.0, 79),
        (4.0, 1.5, 81), (5.5, 0.5, 83), (6.0, 2.0, 86),
        (8.0, 1.5, 83), (9.5, 0.5, 81), (10.0, 1.0, 79), (11.0, 1.0, 78),
        (12.0, 3.0, 76),
        (16.0, 1.0, 79), (17.0, 0.5, 81), (17.5, 0.5, 83), (18.0, 1.5, 84), (19.5, 0.5, 83),
        (20.0, 1.5, 81), (21.5, 0.5, 79), (22.0, 2.0, 76),
        (24.0, 1.5, 79), (25.5, 0.5, 81), (26.0, 2.0, 83),
        (28.0, 3.5, 81),
    ]

    sections = [
        ("a1", chords_a, mel_a),
        ("a2", chords_a, mel_a2),
        ("bridge", chords_bridge, mel_bridge),
        ("finale", chords_a, mel_a2),
    ]

    for sec_i, (sec_name, ch_list, mel) in enumerate(sections):
        sec_bar0 = sec_i * 8
        for bi, (bass, triad) in enumerate(ch_list):
            t0 = (sec_bar0 + bi) * bar
            # Buoyant pizzicato bass on beats 1 and 3
            _add_pizzicato_bass(buf, t0, beat * 1.1, bass - 12, 0.21)
            _add_pizzicato_bass(buf, t0 + beat * 2.0, beat * 1.1, bass - 5, 0.16)
            if sec_name in ("bridge", "finale"):
                _add_pizzicato_bass(buf, t0 + beat * 3.5, beat * 0.45, bass - 12, 0.13)
            # Rolling warm felt piano arpeggios
            arp = [bass, triad[0], triad[1], triad[2], triad[1], triad[2], triad[0] + 12, triad[1]]
            for step, mn in enumerate(arp):
                _add_felt_piano(buf, t0 + step * beat * 0.5, beat * 0.80, mn, 0.14 if step % 2 == 0 else 0.10)
            # Warm strings pad blooms across sections
            str_amp = 0.085 if sec_name == "a1" else (0.125 if sec_name == "finale" else 0.105)
            _add_strings(buf, t0, bar, [bass + 12] + triad, str_amp)
            if sec_name in ("a2", "bridge", "finale"):
                _add_celesta(buf, t0 + beat * 1.5, 0.55, triad[-1] + 12, 0.085)
                _add_celesta(buf, t0 + beat * 3.5, 0.55, triad[1] + 12, 0.070)
        flute_amp = 0.20 if sec_name == "finale" else 0.18
        for b_pos, b_dur, mn in mel:
            t_note = (sec_bar0 * 4.0 + b_pos) * beat
            _add_ocarina_flute(buf, t_note, b_dur * beat, mn, flute_amp)
            if sec_name == "finale":
                _add_celesta(buf, t_note, 0.45, mn + 12, 0.05)

    return _apply_seamless_hall_reverb(buf)


def gen_bgm_ghibli_battle():
    """Spirited Ghibli Sky-Chase Combat (44.1 kHz, 36 bars @ 144 BPM = 60.0s, D Minor + Heroic F Major Bridge)."""
    beat = 60.0 / 144.0
    bar = beat * 4.0
    total_bars = 36
    buf = np.zeros((2, int(round(bar * total_bars * BGM_SR))), dtype=np.float64)

    chords_a = [
        (50, [57, 62, 65]),  # Dm
        (46, [53, 58, 62]),  # Bb
        (48, [55, 60, 64]),  # C
        (45, [57, 60, 64]),  # Am
        (46, [58, 62, 65]),  # Bb
        (48, [60, 64, 67]),  # C
        (50, [57, 62, 65]),  # Dm
        (45, [57, 61, 64]),  # A7
    ]
    chords_bridge = [
        (53, [60, 65, 69]),  # F
        (52, [60, 64, 67]),  # C/E
        (50, [57, 62, 65]),  # Dm
        (45, [57, 60, 64]),  # Am
        (46, [58, 62, 65]),  # Bb
        (53, [57, 60, 65]),  # F/A
        (43, [55, 58, 62]),  # Gm7
        (45, [57, 61, 64]),  # A7
    ]
    chords_turn = [
        (50, [57, 62, 65]),  # Dm
        (46, [58, 62, 65]),  # Bb
        (43, [55, 58, 62]),  # Gm
        (45, [57, 61, 64]),  # A7
    ]

    mel_a = [
        (0.0, 0.75, 74), (0.75, 0.25, 76), (1.0, 0.5, 77), (1.5, 0.5, 81), (2.0, 1.5, 79), (3.5, 0.5, 77),
        (4.0, 1.0, 77), (5.0, 0.5, 76), (5.5, 0.5, 74), (6.0, 2.0, 77),
        (8.0, 0.75, 79), (8.75, 0.25, 81), (9.0, 1.0, 84), (10.0, 1.0, 81), (11.0, 1.0, 79),
        (12.0, 3.0, 76),
        (16.0, 0.75, 77), (16.75, 0.25, 79), (17.0, 1.0, 81), (18.0, 1.0, 86), (19.0, 1.0, 84),
        (20.0, 1.0, 84), (21.0, 1.0, 81), (22.0, 2.0, 79),
        (24.0, 0.75, 81), (24.75, 0.25, 79), (25.0, 1.0, 77), (26.0, 1.0, 76), (27.0, 1.0, 74),
        (28.0, 2.0, 76), (30.0, 1.5, 73),
    ]
    mel_bridge = [
        (0.0, 1.5, 81), (1.5, 0.5, 84), (2.0, 1.5, 86), (3.5, 0.5, 84),
        (4.0, 1.5, 84), (5.5, 0.5, 81), (6.0, 2.0, 79),
        (8.0, 1.5, 81), (9.5, 0.5, 79), (10.0, 1.0, 77), (11.0, 1.0, 76),
        (12.0, 3.0, 76),
        (16.0, 1.0, 77), (17.0, 0.5, 79), (17.5, 0.5, 81), (18.0, 1.5, 82), (19.5, 0.5, 81),
        (20.0, 1.5, 81), (21.5, 0.5, 79), (22.0, 2.0, 77),
        (24.0, 1.0, 79), (25.0, 1.0, 82), (26.0, 1.0, 81), (27.0, 1.0, 79),
        (28.0, 2.0, 81), (30.0, 1.5, 76),
    ]
    mel_turn = [
        (0.0, 1.0, 86), (1.0, 1.0, 84), (2.0, 1.0, 81), (3.0, 1.0, 79),
        (4.0, 1.5, 82), (5.5, 0.5, 81), (6.0, 2.0, 79),
        (8.0, 1.0, 79), (9.0, 1.0, 77), (10.0, 1.0, 76), (11.0, 1.0, 74),
        (12.0, 2.0, 76), (14.0, 1.6, 73),
    ]

    sections = [
        (0, "a1", chords_a, mel_a),
        (8, "a2", chords_a, mel_a),
        (16, "bridge", chords_bridge, mel_bridge),
        (24, "climax", chords_a, mel_a),
        (32, "turn", chords_turn, mel_turn),
    ]

    for bar0, sec_name, ch_list, mel in sections:
        for bi, (bass, triad) in enumerate(ch_list):
            t0 = (bar0 + bi) * bar
            str_amp = 0.135 if sec_name in ("climax", "bridge") else 0.11
            _add_strings(buf, t0, bar, [bass + 12] + triad, str_amp)
            # Punchy pizzicato bass + timpani drive
            _add_pizzicato_bass(buf, t0, beat * 0.9, bass - 12, 0.22)
            _add_pizzicato_bass(buf, t0 + beat * 1.5, beat * 0.7, bass - 5, 0.15)
            _add_pizzicato_bass(buf, t0 + beat * 2.5, beat * 0.9, bass - 12, 0.19)
            _add_timpani(buf, t0, bass - 12, 0.22)
            _add_timpani(buf, t0 + beat * 2.5, bass - 12, 0.16)
            if sec_name in ("climax", "turn"):
                _add_timpani(buf, t0 + beat * 3.5, bass - 12, 0.14)
            # Driving felt piano 8th-note ostinato
            for st in range(8):
                note = bass if st % 4 == 0 else triad[st % 3]
                _add_felt_piano(buf, t0 + st * beat * 0.5, beat * 0.45, note, 0.155 if st % 2 == 0 else 0.105)
        oct_shift = 0 if sec_name != "climax" else 0
        for b_pos, b_dur, mn in mel:
            t_note = (bar0 * 4.0 + b_pos) * beat
            _add_ocarina_flute(buf, t_note, b_dur * beat, mn + oct_shift, 0.20 if sec_name == "climax" else 0.185)
            if sec_name in ("a2", "bridge", "climax"):
                _add_celesta(buf, t_note, 0.38, mn + 12, 0.06 if sec_name == "climax" else 0.045)

    return _apply_seamless_hall_reverb(buf)


def gen_bgm_ghibli_victory():
    """Jubilant Storybook Victory Fanfare Loop (44.1 kHz, 16 bars @ 120 BPM = 32.0s, C Major)."""
    beat = 0.50
    bar = beat * 4.0
    buf = np.zeros((2, int(round(bar * 16.0 * BGM_SR))), dtype=np.float64)
    chords = [
        (48, [60, 64, 67, 72]),  # C
        (55, [59, 62, 67, 71]),  # G/B
        (57, [60, 64, 69, 72]),  # Am7
        (52, [59, 64, 67, 71]),  # Em7
        (53, [60, 65, 69, 72]),  # Fmaj7
        (48, [60, 64, 67, 72]),  # C/E
        (50, [57, 62, 65, 69]),  # Dm7
        (55, [62, 65, 67, 71]),  # G7
    ]
    mel1 = [
        (0.0, 0.5, 72), (0.5, 0.5, 76), (1.0, 1.0, 79), (2.0, 2.0, 84),
        (4.0, 1.0, 83), (5.0, 1.0, 81), (6.0, 2.0, 79),
        (8.0, 1.0, 81), (9.0, 1.0, 84), (10.0, 1.0, 83), (11.0, 1.0, 79),
        (12.0, 2.0, 76), (14.0, 2.0, 79),
        (16.0, 1.5, 81), (17.5, 0.5, 83), (18.0, 2.0, 84),
        (20.0, 1.0, 79), (21.0, 1.0, 76), (22.0, 2.0, 79),
        (24.0, 1.0, 77), (25.0, 1.0, 79), (26.0, 2.0, 81),
        (28.0, 3.6, 83),
    ]
    mel2 = [
        (0.0, 0.5, 76), (0.5, 0.5, 79), (1.0, 1.0, 84), (2.0, 2.0, 88),
        (4.0, 1.0, 86), (5.0, 1.0, 84), (6.0, 2.0, 83),
        (8.0, 1.0, 84), (9.0, 1.0, 88), (10.0, 1.0, 86), (11.0, 1.0, 83),
        (12.0, 2.0, 79), (14.0, 2.0, 83),
        (16.0, 1.5, 84), (17.5, 0.5, 86), (18.0, 2.0, 88),
        (20.0, 1.0, 86), (21.0, 1.0, 84), (22.0, 2.0, 79),
        (24.0, 1.0, 81), (25.0, 1.0, 83), (26.0, 2.0, 86),
        (28.0, 3.8, 84),
    ]
    for sec_i, mel in enumerate([mel1, mel2]):
        bar0 = sec_i * 8
        for bi, (bass, triad) in enumerate(chords):
            t0 = (bar0 + bi) * bar
            _add_strings(buf, t0, bar, [bass + 12] + triad[:3], 0.13)
            _add_pizzicato_bass(buf, t0, beat * 1.5, bass - 12, 0.20)
            _add_pizzicato_bass(buf, t0 + beat * 2.0, beat * 1.5, bass - 5, 0.16)
            _add_felt_piano(buf, t0, beat * 3.5, bass, 0.20)
            for k, mn in enumerate(triad):
                _add_celesta(buf, t0 + k * 0.14, 0.90, mn + 12, 0.10)
                _add_felt_piano(buf, t0 + k * beat, beat * 1.2, mn, 0.14)
        for b_pos, b_dur, mn in mel:
            _add_ocarina_flute(buf, (bar0 * 4.0 + b_pos) * beat, b_dur * beat, mn, 0.20)
    return _apply_seamless_hall_reverb(buf)


def gen_bgm_ghibli_boss():
    """Dramatic Mononoke/Laputa Orchestral World-Boss Clash (44.1 kHz, 36 bars @ 144 BPM = 60.0s, D Phrygian/Minor)."""
    beat = 60.0 / 144.0
    bar = beat * 4.0
    total_bars = 36
    buf = np.zeros((2, int(round(bar * total_bars * BGM_SR))), dtype=np.float64)

    chords_a = [
        (38, [50, 57, 62, 65]),  # Dm
        (39, [51, 58, 63, 67]),  # Eb (Phrygian tension!)
        (38, [50, 57, 62, 65]),  # Dm
        (43, [55, 62, 67, 70]),  # Gm
        (46, [58, 62, 65, 70]),  # Bb
        (45, [57, 61, 64, 69]),  # A7
        (41, [53, 57, 60, 65]),  # F
        (45, [57, 61, 64, 69]),  # A7
    ]
    chords_bridge = [
        (43, [55, 58, 62, 67]),  # Gm
        (41, [53, 57, 60, 65]),  # F
        (39, [51, 55, 58, 63]),  # Eb
        (38, [50, 57, 62, 65]),  # Dm
        (46, [58, 62, 65, 70]),  # Bb
        (48, [60, 64, 67, 72]),  # C
        (39, [51, 58, 63, 67]),  # Eb
        (45, [57, 61, 64, 69]),  # A7
    ]
    chords_turn = [
        (38, [50, 57, 62, 65]),
        (39, [51, 58, 63, 67]),
        (46, [58, 62, 65, 70]),
        (45, [57, 61, 64, 69]),
    ]

    mel_a = [
        (0.0, 0.75, 74), (0.75, 0.25, 75), (1.0, 1.0, 77), (2.0, 1.0, 81), (3.0, 1.0, 79),
        (4.0, 1.5, 79), (5.5, 0.5, 77), (6.0, 2.0, 75),
        (8.0, 0.75, 74), (8.75, 0.25, 77), (9.0, 1.0, 81), (10.0, 1.0, 82), (11.0, 1.0, 81),
        (12.0, 1.5, 79), (13.5, 0.5, 77), (14.0, 2.0, 79),
        (16.0, 0.75, 82), (16.75, 0.25, 81), (17.0, 1.0, 79), (18.0, 1.0, 86), (19.0, 1.0, 84),
        (20.0, 1.5, 81), (21.5, 0.5, 79), (22.0, 2.0, 77),
        (24.0, 0.75, 77), (24.75, 0.25, 79), (25.0, 1.0, 81), (26.0, 1.0, 84), (27.0, 1.0, 81),
        (28.0, 2.0, 79), (30.0, 1.8, 76),
    ]
    mel_bridge = [
        (0.0, 1.5, 79), (1.5, 0.5, 82), (2.0, 2.0, 86),
        (4.0, 1.5, 84), (5.5, 0.5, 81), (6.0, 2.0, 81),
        (8.0, 1.5, 82), (9.5, 0.5, 79), (10.0, 2.0, 79),
        (12.0, 1.5, 77), (13.5, 0.5, 76), (14.0, 2.0, 74),
        (16.0, 1.0, 82), (17.0, 1.0, 84), (18.0, 2.0, 86),
        (20.0, 1.0, 84), (21.0, 1.0, 82), (22.0, 2.0, 79),
        (24.0, 1.5, 79), (25.5, 0.5, 77), (26.0, 2.0, 75),
        (28.0, 2.0, 76), (30.0, 1.8, 73),
    ]
    mel_turn = [
        (0.0, 1.0, 86), (1.0, 1.0, 82), (2.0, 1.0, 81), (3.0, 1.0, 77),
        (4.0, 1.5, 79), (5.5, 0.5, 77), (6.0, 2.0, 75),
        (8.0, 1.0, 82), (9.0, 1.0, 81), (10.0, 1.0, 79), (11.0, 1.0, 77),
        (12.0, 2.0, 76), (14.0, 1.8, 73),
    ]

    sections = [
        (0, "a1", chords_a, mel_a),
        (8, "a2", chords_a, mel_a),
        (16, "bridge", chords_bridge, mel_bridge),
        (24, "climax", chords_a, mel_a),
        (32, "turn", chords_turn, mel_turn),
    ]

    for bar0, sec_name, ch_list, mel in sections:
        for bi, (bass, triad) in enumerate(ch_list):
            t0 = (bar0 + bi) * bar
            _add_strings(buf, t0, bar, triad, 0.145 if sec_name == "climax" else 0.125)
            for st in range(4):
                _add_timpani(buf, t0 + st * beat, bass, 0.22 if st % 2 == 0 else 0.15)
                if st % 2 == 0:
                    _add_pizzicato_bass(buf, t0 + st * beat, beat * 0.85, bass, 0.20)
            for eighth in range(8):
                note = (bass + 12) if eighth % 2 == 0 else triad[eighth % len(triad)]
                _add_felt_piano(buf, t0 + eighth * beat * 0.5, beat * 0.45, note, 0.165 if eighth % 4 == 0 else 0.115)
        for b_pos, b_dur, mn in mel:
            t_note = (bar0 * 4.0 + b_pos) * beat
            _add_ocarina_flute(buf, t_note, b_dur * beat, mn, 0.20)
            _add_celesta(buf, t_note, 0.30, mn + 12, 0.065 if sec_name == "climax" else 0.05)

    return _apply_seamless_hall_reverb(buf)


# ---------------------------------------------------------------------------
# ROUND 78: LIVING 6-BIOME BGM MOODS & SPATIAL SOUNDSCAPE LOOPS (295/295 WAV)
# ---------------------------------------------------------------------------
def gen_bgm_ghibli_twilight_forest():
    """Nocturnal Ghibli Forest & Starlight Twilight Piano/Ocarina Suite (44.1 kHz, 16 bars @ 84 BPM = 45.7s, D Dorian)."""
    beat = 60.0 / 84.0
    bar = beat * 4.0
    total_bars = 16
    buf = np.zeros((2, int(round(bar * total_bars * BGM_SR))), dtype=np.float64)
    chords = [
        (38, [50, 57, 62, 65]),  # Dm7
        (43, [55, 59, 62, 67]),  # G
        (41, [53, 57, 60, 64]),  # Fmaj7
        (45, [57, 60, 64, 67]),  # Am7
        (46, [58, 62, 65, 69]),  # Bbmaj7
        (48, [60, 64, 67, 71]),  # Cmaj7
        (38, [50, 57, 62, 65]),  # Dm7
        (45, [57, 60, 64, 69]),  # Am
    ]
    mel_a = [
        (0.0, 1.5, 74), (1.5, 0.5, 76), (2.0, 2.0, 77),
        (4.0, 1.5, 79), (5.5, 0.5, 77), (6.0, 2.0, 76),
        (8.0, 1.5, 72), (9.5, 0.5, 74), (10.0, 2.0, 76),
        (12.0, 2.0, 74), (14.0, 2.0, 69),
        (16.0, 1.5, 77), (17.5, 0.5, 79), (18.0, 2.0, 81),
        (20.0, 1.5, 79), (21.5, 0.5, 76), (22.0, 2.0, 74),
        (24.0, 1.5, 74), (25.5, 0.5, 72), (26.0, 2.0, 76),
        (28.0, 3.8, 74),
    ]
    for sec in range(2):
        bar0 = sec * 8
        for bi, (bass, triad) in enumerate(chords):
            t0 = (bar0 + bi) * bar
            _add_strings(buf, t0, bar, triad, 0.11 if sec == 1 else 0.085)
            _add_pizzicato_bass(buf, t0, beat * 1.4, bass, 0.14)
            _add_pizzicato_bass(buf, t0 + 2.0 * beat, beat * 1.2, bass + 7, 0.11)
            for q in range(4):
                _add_felt_piano(buf, t0 + q * beat, beat * 1.15, triad[q % len(triad)], 0.135 if q == 0 else 0.095)
            if sec == 1:
                _add_celesta(buf, t0 + 1.5 * beat, 0.45, triad[2] + 12, 0.06)
                _add_celesta(buf, t0 + 3.5 * beat, 0.45, triad[3] + 12, 0.055)
        for b_pos, b_dur, mn in mel_a:
            t_note = (bar0 * 4.0 + b_pos) * beat
            if sec == 0:
                _add_felt_piano(buf, t_note, b_dur * beat, mn, 0.155)
                _add_celesta(buf, t_note, 0.35, mn + 12, 0.045)
            else:
                _add_ocarina_flute(buf, t_note, b_dur * beat, mn, 0.16)
    return _apply_seamless_hall_reverb(buf)


def gen_bgm_ghibli_desert_autumn():
    """Warm Golden Autumn & Oasis Wind Ghibli Pastoral Suite (44.1 kHz, 16 bars @ 96 BPM = 40.0s, G Major / E Dorian)."""
    beat = 60.0 / 96.0
    bar = beat * 4.0
    total_bars = 16
    buf = np.zeros((2, int(round(bar * total_bars * BGM_SR))), dtype=np.float64)
    chords = [
        (43, [55, 59, 62, 66]),  # Gmaj7
        (40, [52, 55, 59, 62]),  # Em7
        (48, [60, 64, 67, 71]),  # Cmaj7
        (45, [57, 62, 66, 69]),  # D/A
        (47, [59, 62, 66, 69]),  # Bm7
        (40, [52, 57, 59, 64]),  # Esus4/Em
        (48, [60, 64, 67, 74]),  # Cadd9
        (50, [62, 66, 69, 72]),  # D7
    ]
    mel = [
        (0.0, 1.0, 74), (1.0, 0.5, 76), (1.5, 0.5, 79), (2.0, 2.0, 78),
        (4.0, 1.5, 76), (5.5, 0.5, 74), (6.0, 2.0, 71),
        (8.0, 1.0, 72), (9.0, 1.0, 74), (10.0, 2.0, 76),
        (12.0, 1.5, 74), (13.5, 0.5, 71), (14.0, 2.0, 69),
        (16.0, 1.0, 71), (17.0, 1.0, 74), (18.0, 2.0, 78),
        (20.0, 1.5, 79), (21.5, 0.5, 76), (22.0, 2.0, 74),
        (24.0, 1.0, 76), (25.0, 1.0, 74), (26.0, 1.0, 72), (27.0, 1.0, 71),
        (28.0, 3.8, 74),
    ]
    for sec in range(2):
        bar0 = sec * 8
        for bi, (bass, triad) in enumerate(chords):
            t0 = (bar0 + bi) * bar
            _add_strings(buf, t0, bar, triad, 0.105 if sec == 1 else 0.08)
            _add_pizzicato_bass(buf, t0, beat * 0.9, bass, 0.16)
            _add_pizzicato_bass(buf, t0 + 1.5 * beat, beat * 0.7, bass + 7, 0.12)
            _add_pizzicato_bass(buf, t0 + 3.0 * beat, beat * 0.9, bass + 12, 0.11)
            for e in range(4):
                _add_felt_piano(buf, t0 + e * beat, beat * 0.95, triad[e % len(triad)], 0.13 if e == 0 else 0.09)
        for b_pos, b_dur, mn in mel:
            t_note = (bar0 * 4.0 + b_pos) * beat
            _add_ocarina_flute(buf, t_note, b_dur * beat, mn, 0.165 if sec == 1 else 0.125)
            if sec == 1:
                _add_celesta(buf, t_note, 0.30, mn + 12, 0.05)
    return _apply_seamless_hall_reverb(buf)


def gen_ambient_autumn_rustle(dur=3.5, sr=BGM_SR):
    """Seamless 44.1 kHz warm golden autumn maple-leaf rustle & soft breeze loop."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(7801)
    white = rng.standard_normal(n)
    # Periodic moving-average band shaping so start & end wrap cleanly
    k_lo = np.hanning(95); k_lo /= k_lo.sum()
    k_hi = np.hanning(19); k_hi /= k_hi.sum()
    pad = np.concatenate([white[-100:], white, white[:100]])
    breeze = np.convolve(pad, k_lo, mode="same")[100:-100]
    crisp = np.convolve(pad, k_hi, mode="same")[100:-100] - breeze
    swell = 0.55 + 0.45 * np.sin(math.tau * t / dur)
    gust2 = 0.65 + 0.35 * np.sin(math.tau * 2.0 * t / dur + 1.2)
    # Subtle warm harmonic chime shimmer in the autumn wind
    chime = (
        np.sin(math.tau * 587.33 * t) * 0.012
        + np.sin(math.tau * 880.0 * t) * 0.009
    ) * (0.5 + 0.5 * np.sin(math.tau * t / dur + 0.7))
    out = breeze * 0.32 * swell + crisp * 0.24 * gust2 + chime
    out -= float(np.mean(out))
    peak = float(np.max(np.abs(out))) + 1e-9
    return (out / peak) * 0.42


def gen_glider_wind_loop(dur=3.2, sr=BGM_SR):
    """Seamless 44.1 kHz continuous Nausicaa glider altitude rush & canvas sail flutter loop."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(7802)
    white = rng.standard_normal(n)
    pad = np.concatenate([white[-120:], white, white[:120]])
    k_body = np.hanning(71); k_body /= k_body.sum()
    k_air = np.hanning(17); k_air /= k_air.sum()
    body = np.convolve(pad, k_body, mode="same")[120:-120]
    air = np.convolve(pad, k_air, mode="same")[120:-120] - body
    sail_flutter = 0.82 + 0.18 * np.sin(math.tau * 5.0 * t / dur)
    whoosh_mod = 0.78 + 0.22 * np.sin(math.tau * 1.0 * t / dur + 0.5)
    whistle = np.sin(math.tau * 420.0 * t + 1.5 * np.sin(math.tau * t / dur)) * 0.025
    out = (body * 0.52 * sail_flutter + air * 0.28) * whoosh_mod + whistle
    out -= float(np.mean(out))
    peak = float(np.max(np.abs(out))) + 1e-9
    return (out / peak) * 0.48


def gen_zipline_pulley_loop(dur=2.4, sr=BGM_SR):
    """Seamless 44.1 kHz continuous brass pulley whir & taut steel cable hum loop."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(7803)
    white = rng.standard_normal(n)
    pad = np.concatenate([white[-60:], white, white[:60]])
    k_s = np.hanning(25); k_s /= k_s.sum()
    friction = np.convolve(pad, k_s, mode="same")[60:-60]
    # Periodic integer-cycle frequencies so loop wrap has zero click
    f1 = round(260.0 * dur) / dur
    f2 = round(520.0 * dur) / dur
    f_spin = round(14.0 * dur) / dur
    cable_hum = (
        np.sin(math.tau * f1 * t) * 0.16
        + np.sin(math.tau * f2 * t) * 0.09
    ) * (0.80 + 0.20 * np.sin(math.tau * f_spin * t))
    whir = friction * 0.34 * (0.75 + 0.25 * np.sin(math.tau * f_spin * t))
    out = cable_hum + whir
    out -= float(np.mean(out))
    peak = float(np.max(np.abs(out))) + 1e-9
    return (out / peak) * 0.46


# ---------------------------------------------------------------------------
# ROUND 79 44.1 kHz PHASE EVENT DIRECTOR, SHARD SINKS & BOSS PvPvE (300 WAV MILESTONE!)
# ---------------------------------------------------------------------------
def gen_boss_core_weakpoint_crit(dur=0.48, sr=BGM_SR):
    """Crisp crystalline core shatter + bright resonant crit overtone ping (~0.48s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(7901)
    punch = np.sin(math.tau * (260.0 - 165.0 * np.clip(t / 0.08, 0.0, 1.0)) * t) * np.exp(-32.0 * t) * 0.48
    crack = (_one_pole_lp(rng.standard_normal(n), 0.55) - _one_pole_lp(rng.standard_normal(n), 0.14)) * np.exp(-26.0 * t) * 0.34
    out = punch + crack
    for st, freq, amp, dec in [(0.004, 1174.66, 0.34, 9.5), (0.022, 1760.00, 0.32, 8.2), (0.048, 2349.32, 0.24, 7.6)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.002) * np.exp(-dec * ts)
            ring = 0.68 * np.sin(math.tau * freq * ts) + 0.22 * np.sin(math.tau * (freq * 1.498) * ts) + 0.10 * np.sin(math.tau * (freq * 2.0) * ts)
            out[s0:] += ring * env * amp
    out = np.tanh(out * 1.08)
    out *= np.where(t > dur - 0.05, np.clip((dur - t) / 0.05, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_crystal_quake_telegraph_charge(dur=0.98, sr=BGM_SR):
    """Rising seismic bass rumble + harmonic crystal tension warning (~0.98s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(7902)
    p = np.clip(t / dur, 0.0, 1.0)
    # Rising seismic sub-bass & mid-rumble
    f_sub = 58.0 + 96.0 * (p ** 1.4)
    ph_sub = np.cumsum(f_sub) * (math.tau / float(sr))
    rumble = np.sin(ph_sub) * (0.28 + 0.34 * p)
    gravel = _one_pole_lp(rng.standard_normal(n), 0.14) * (0.22 + 0.28 * p)
    # Escalating crystal resonance pulse telegraphing imminent slam
    f_crys = 392.0 + 392.0 * (p ** 1.6)
    ph_crys = np.cumsum(f_crys) * (math.tau / float(sr))
    pulse = 0.55 + 0.45 * np.sin(math.tau * (4.0 + 8.0 * p) * t)
    crystal = (0.65 * np.sin(ph_crys) + 0.35 * np.sin(ph_crys * 1.5)) * pulse * (0.14 + 0.28 * (p ** 1.3))
    env = np.minimum(1.0, t / 0.05) * np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out = np.tanh((rumble + gravel + crystal) * env * 1.05)
    out -= float(np.mean(out))
    return out


def gen_field_anvil_deploy_clang(dur=0.58, sr=BGM_SR):
    """Heavy portable blacksmith anvil drop thump + resonant bronze clang + ember sizzle (~0.58s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(7903)
    thump = np.sin(math.tau * (120.0 - 70.0 * np.clip(t / 0.09, 0.0, 1.0)) * t) * np.exp(-24.0 * t) * 0.52
    sizzle = (_one_pole_lp(rng.standard_normal(n), 0.48) - _one_pole_lp(rng.standard_normal(n), 0.18)) * np.minimum(1.0, t / 0.015) * np.exp(-7.5 * t) * 0.20
    clang = np.zeros(n, dtype=np.float64)
    for ratio, amp, dec in [(1.0, 0.34, 6.2), (1.414, 0.24, 7.5), (2.12, 0.18, 9.2), (3.02, 0.12, 12.0)]:
        freq = 620.0 * ratio
        clang += np.sin(math.tau * freq * t) * np.minimum(1.0, t / 0.002) * np.exp(-dec * t) * amp
    out = np.tanh((thump + clang + sizzle) * 1.06)
    out *= np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_storm_ward_elixir_shimmer(dur=0.62, sr=BGM_SR):
    """Crisp elixir flask shimmer + ascending cyan-gold arcane ward chime (~0.62s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(7904)
    shimmer = (_one_pole_lp(rng.standard_normal(n), 0.52) - _one_pole_lp(rng.standard_normal(n), 0.20)) * np.minimum(1.0, t / 0.04) * np.exp(-5.5 * t) * 0.18
    out = shimmer.copy()
    notes = [(0.008, 523.25, 0.24), (0.075, 659.25, 0.25), (0.145, 783.99, 0.27), (0.220, 1046.50, 0.30), (0.310, 1318.51, 0.24)]
    for st, freq, amp in notes:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.008) * np.exp(-6.8 * ts)
            tone = 0.70 * np.sin(math.tau * freq * ts) + 0.20 * np.sin(math.tau * (freq * 2.0) * ts) + 0.10 * np.sin(math.tau * (freq * 3.0) * ts) * np.exp(-12.0 * ts)
            out[s0:] += tone * env * amp
    out = np.tanh(out * 1.04)
    out *= np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_event_director_phase_fanfare(dur=0.92, sr=BGM_SR):
    """Warm Studio Ghibli brass & harp 3-note phase event proclamation motif (~0.92s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    # Warm French-horn triad + celesta sparkle (G4 -> D5 -> G5)
    brass_notes = [(0.01, 392.00, 0.24, 0.34), (0.20, 587.33, 0.26, 0.36), (0.40, 783.99, 0.32, 0.34)]
    for st, freq, dur_n, amp in brass_notes:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        ts = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, ts / 0.025) * np.exp(-3.4 * np.maximum(0.0, ts - dur_n * 0.45))
        horn = (
            0.56 * np.sin(math.tau * freq * ts)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * ts)
            + 0.12 * np.sin(math.tau * (freq * 3.0) * ts) * np.exp(-4.0 * ts)
            + 0.06 * np.sin(math.tau * (freq * 0.5) * ts)
        )
        out[s0:] += horn * env * amp
    # Harp arpeggio sparkle under final G5 chord
    for st, freq in [(0.42, 783.99), (0.48, 987.77), (0.54, 1174.66), (0.60, 1567.98)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.003) * np.exp(-7.5 * ts)
            out[s0:] += (0.75 * np.sin(math.tau * freq * ts) + 0.25 * np.sin(math.tau * (freq * 2.0) * ts)) * env * 0.16
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 80 44.1 kHz META RETENTION 2.0 & ACCESSIBILITY SYNTHS (305 WAV MILESTONE!)
# ---------------------------------------------------------------------------
def gen_pantheon_title_fanfare(dur=1.45, sr=BGM_SR):
    """Grand Studio Ghibli 5-Boss Pantheon orchestral brass + celesta crown fanfare (~1.45s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    # Triumphant rising brass fanfare (D4 -> A4 -> D5 -> F#5 -> A5)
    for st, freq, dur_n, amp in [
        (0.01, 293.66, 0.24, 0.28),
        (0.16, 440.00, 0.26, 0.30),
        (0.32, 587.33, 0.30, 0.32),
        (0.48, 739.99, 0.42, 0.30),
        (0.62, 880.00, 0.65, 0.34),
    ]:
        s0 = int(round(st * sr))
        if s0 >= n:
            continue
        ts = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, ts / 0.022) * np.exp(-2.6 * np.maximum(0.0, ts - dur_n * 0.45))
        horn = (
            0.54 * np.sin(math.tau * freq * ts)
            + 0.26 * np.sin(math.tau * (freq * 2.0) * ts)
            + 0.13 * np.sin(math.tau * (freq * 3.0) * ts) * np.exp(-3.5 * ts)
            + 0.07 * np.sin(math.tau * (freq * 0.5) * ts)
        )
        out[s0:] += horn * env * amp
    # Celestial harp + glockenspiel crown shimmer
    for idx, freq in enumerate([587.33, 739.99, 880.00, 1174.66, 1479.98, 1760.00, 2349.32]):
        s0 = int(round((0.52 + idx * 0.055) * sr))
        if s0 >= n:
            break
        ts = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, ts / 0.003) * np.exp(-4.4 * ts)
        bell = 0.68 * np.sin(math.tau * freq * ts) + 0.22 * np.sin(math.tau * (freq * 2.0) * ts) + 0.10 * np.sin(math.tau * (freq * 2.756) * ts) * np.exp(-10.0 * ts)
        out[s0:] += bell * env * 0.18
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_mastery_tier_ascend(dur=1.05, sr=BGM_SR):
    """Ascending crystal harp + gilded emblem bell for Class Mastery Lv.5/Lv.10 ascension (~1.05s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    # Warm rising E-major9 harp + chime bloom
    for idx, freq in enumerate([329.63, 493.88, 659.25, 830.61, 987.77, 1318.51, 1661.22]):
        s0 = int(round((0.02 + idx * 0.068) * sr))
        if s0 >= n:
            break
        ts = np.arange(n - s0, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, ts / 0.004) * np.exp(-(3.4 + 0.22 * idx) * ts)
        sig = 0.66 * np.sin(math.tau * freq * ts) + 0.24 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-6.0 * ts) + 0.10 * np.sin(math.tau * (freq * 3.0) * ts) * np.exp(-9.0 * ts)
        out[s0:] += sig * env * 0.24
    # Gilded prestige bell crest at t=0.44s
    s_b = int(round(0.44 * sr))
    if s_b < n:
        tb = np.arange(n - s_b, dtype=np.float64) / float(sr)
        b_env = np.minimum(1.0, tb / 0.003) * np.exp(-3.8 * tb)
        out[s_b:] += (0.60 * np.sin(math.tau * 1318.51 * tb) + 0.28 * np.sin(math.tau * 1975.53 * tb) + 0.12 * np.sin(math.tau * 2637.02 * tb)) * b_env * 0.34
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_contract_slot_complete(dur=0.72, sr=BGM_SR):
    """Crisp royal parchment wax-seal stamp + joyful 3-note contract completion chime (~0.72s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8003)
    # Soft parchment rustle + wooden wax-seal stamp thud
    stamp = np.sin(math.tau * (165.0 - 75.0 * np.clip(t / 0.06, 0.0, 1.0)) * t) * np.exp(-32.0 * t) * 0.38
    rustle = (_one_pole_lp(rng.standard_normal(n), 0.36) - _one_pole_lp(rng.standard_normal(n), 0.10)) * np.minimum(1.0, t / 0.01) * np.exp(-16.0 * t) * 0.20
    out = stamp + rustle
    for st, freq, amp in [(0.04, 659.25, 0.26), (0.12, 880.00, 0.28), (0.21, 1318.51, 0.34)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.003) * np.exp(-6.2 * ts)
            out[s0:] += (0.72 * np.sin(math.tau * freq * ts) + 0.28 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-9.0 * ts)) * env * amp
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_keybind_rebind_confirm(dur=0.32, sr=BGM_SR):
    """Tactile mechanical brass key-click + bright warm confirmation ping (~0.32s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8004)
    click = (_one_pole_lp(rng.standard_normal(n), 0.50) - _one_pole_lp(rng.standard_normal(n), 0.16)) * np.exp(-68.0 * t) * 0.42
    out = click.copy()
    for st, freq, amp in [(0.005, 880.00, 0.28), (0.055, 1318.51, 0.32)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.002) * np.exp(-15.0 * ts)
            out[s0:] += (0.76 * np.sin(math.tau * freq * ts) + 0.24 * np.sin(math.tau * (freq * 2.0) * ts)) * env * amp
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.04, np.clip((dur - t) / 0.04, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_accessibility_palette_chime(dur=0.46, sr=BGM_SR):
    """Soft prismatic crystal glass harmonic chord for Colorblind Palette / Language switch (~0.46s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.005, 587.33, 0.22), (0.045, 739.99, 0.24), (0.095, 1174.66, 0.28), (0.145, 1479.98, 0.20)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.005) * np.exp(-8.5 * ts)
            out[s0:] += (0.74 * np.sin(math.tau * freq * ts) + 0.26 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-12.0 * ts)) * env * amp
    out = np.tanh(out * 1.04)
    out *= np.where(t > dur - 0.05, np.clip((dur - t) / 0.05, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 81 44.1 kHz COMBAT, BOSS CORE & ENDGAME SINKS SYNTHS (310 WAV MILESTONE!)
# ---------------------------------------------------------------------------
def gen_boss_core_shatter_burst(dur=0.68, sr=BGM_SR):
    """Radiant crystal core fracture + harmonic sparkle burst on 1.30x BossCore Crit (~0.68s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8101)
    crack = (_one_pole_lp(rng.standard_normal(n), 0.72) - _one_pole_lp(rng.standard_normal(n), 0.25)) * np.exp(-26.0 * t) * 0.44
    punch = np.sin(math.tau * (240.0 * np.exp(-9.0 * t) + 75.0) * t) * np.exp(-16.0 * t) * 0.36
    out = crack + punch
    for st, freq, amp in [(0.004, 1174.66, 0.28), (0.04, 1760.00, 0.26), (0.09, 2349.32, 0.22), (0.15, 2959.96, 0.18)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.002) * np.exp(-7.2 * ts)
            out[s0:] += (0.70 * np.sin(math.tau * freq * ts) + 0.30 * np.sin(math.tau * (freq * 1.5) * ts) * np.exp(-11.0 * ts)) * env * amp
    out = np.tanh(out * 1.08)
    out *= np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_crouch_cover_ricochet(dur=0.30, sr=BGM_SR):
    """Tactile timber/stone cover grazing thud + subtle short metallic zip (~0.30s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8102)
    wood_thud = np.sin(math.tau * (210.0 * np.exp(-18.0 * t) + 88.0) * t) * np.exp(-28.0 * t) * 0.42
    zip_f = 1850.0 * np.exp(-7.5 * t) + 620.0
    phase = math.tau * np.cumsum(zip_f) / float(sr)
    zip_sig = np.sin(phase) * np.minimum(1.0, t / 0.004) * np.exp(-18.0 * t) * 0.22
    dust = (_one_pole_lp(rng.standard_normal(n), 0.48) - _one_pole_lp(rng.standard_normal(n), 0.15)) * np.exp(-34.0 * t) * 0.28
    out = np.tanh((wood_thud + zip_sig + dust) * 1.05)
    out *= np.where(t > dur - 0.04, np.clip((dur - t) / 0.04, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_scroll_ascension_empower(dur=0.88, sr=BGM_SR):
    """Ascending Ghibli celesta + golden harp harmonic flourish for Spirit Scroll Lv.1-3 (~0.88s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for idx, (st, freq) in enumerate([(0.01, 523.25), (0.09, 659.25), (0.17, 783.99), (0.26, 1046.50), (0.36, 1318.51), (0.46, 1567.98)]):
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.004) * np.exp(-(4.5 + 0.25 * idx) * ts)
            sig = 0.68 * np.sin(math.tau * freq * ts) + 0.22 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-7.5 * ts) + 0.10 * np.sin(math.tau * (freq * 3.0) * ts) * np.exp(-11.0 * ts)
            out[s0:] += sig * env * 0.25
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.09, np.clip((dur - t) / 0.09, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_rune_overclock_hum(dur=0.76, sr=BGM_SR):
    """Resonant arcane crystal spin-up + bright overclock lock-in chime (~0.76s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    f_sweep = 220.0 + 440.0 * (np.clip(t / 0.42, 0.0, 1.0) ** 1.4)
    ph = math.tau * np.cumsum(f_sweep) / float(sr)
    spin = (0.62 * np.sin(ph) + 0.26 * np.sin(ph * 2.0) + 0.12 * np.sin(ph * 3.0)) * np.minimum(1.0, t / 0.04) * np.exp(-3.2 * np.maximum(0.0, t - 0.38)) * 0.30
    out = spin.copy()
    s_lk = int(round(0.36 * sr))
    if s_lk < n:
        tl = np.arange(n - s_lk, dtype=np.float64) / float(sr)
        env = np.minimum(1.0, tl / 0.003) * np.exp(-6.5 * tl)
        out[s_lk:] += (0.65 * np.sin(math.tau * 880.0 * tl) + 0.35 * np.sin(math.tau * 1318.51 * tl)) * env * 0.34
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_mount_shield_absorb(dur=0.42, sr=BGM_SR):
    """Warm leather-and-brass saddle buckler shrug + resonant shield bell (~0.42s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8105)
    thump = np.sin(math.tau * (185.0 * np.exp(-14.0 * t) + 78.0) * t) * np.exp(-18.0 * t) * 0.40
    ring = (0.60 * np.sin(math.tau * 740.0 * t) + 0.40 * np.sin(math.tau * 1108.73 * t)) * np.minimum(1.0, t / 0.003) * np.exp(-11.0 * t) * 0.32
    leather = (_one_pole_lp(rng.standard_normal(n), 0.32) - _one_pole_lp(rng.standard_normal(n), 0.10)) * np.exp(-26.0 * t) * 0.24
    out = np.tanh((thump + ring + leather) * 1.05)
    out *= np.where(t > dur - 0.05, np.clip((dur - t) / 0.05, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 82 44.1 kHz LAN 2P PARITY, DUEL SWAP & DUO SYNC SYNTHS (315 WAV!)
# ---------------------------------------------------------------------------
def gen_lan_anvil_sync_ring(dur=0.56, sr=BGM_SR):
    """Crisp crystalline blacksmith anvil ring synced across LAN peers (~0.56s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for freq, dec, amp in [(987.77, 8.5, 0.34), (1975.53, 12.0, 0.24), (2963.30, 17.0, 0.14), (493.88, 9.5, 0.20)]:
        out += np.sin(math.tau * freq * t) * np.minimum(1.0, t / 0.002) * np.exp(-dec * t) * amp
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.06, np.clip((dur - t) / 0.06, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_duel_loadout_swap_click(dur=0.32, sr=BGM_SR):
    """Tactile brass duel loadout switch click + bright confirmation fifth (~0.32s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8202)
    clk = (_one_pole_lp(rng.standard_normal(n), 0.56) - _one_pole_lp(rng.standard_normal(n), 0.18)) * np.exp(-72.0 * t) * 0.40
    out = clk.copy()
    for st, freq, amp in [(0.005, 783.99, 0.26), (0.055, 1174.66, 0.30)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.002) * np.exp(-15.5 * ts)
            out[s0:] += (0.74 * np.sin(math.tau * freq * ts) + 0.26 * np.sin(math.tau * (freq * 2.0) * ts)) * env * amp
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.04, np.clip((dur - t) / 0.04, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_duel_round_reset_gong(dur=1.10, sr=BGM_SR):
    """Warm resonant bronze arena reset gong with shimmering upper partials (~1.10s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for freq, dec, amp in [(146.83, 2.6, 0.34), (293.66, 3.2, 0.28), (440.00, 4.4, 0.20), (659.25, 5.8, 0.14), (1046.50, 8.2, 0.09)]:
        shimmer = 1.0 + 0.07 * np.sin(math.tau * 5.2 * t)
        out += np.sin(math.tau * freq * t) * shimmer * np.minimum(1.0, t / 0.008) * np.exp(-dec * t) * amp
    out = np.tanh(out * 1.08)
    out *= np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_duo_squad_regroup_horn(dur=0.86, sr=BGM_SR):
    """Warm Studio Ghibli brass duo rally horn (G4 -> D5 -> G5, ~0.86s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for st, freq, dur_n, amp in [(0.02, 392.00, 0.22, 0.28), (0.20, 587.33, 0.24, 0.30), (0.38, 783.99, 0.44, 0.34)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.020) * np.exp(-3.6 * np.maximum(0.0, ts - dur_n * 0.45))
            sig = 0.56 * np.sin(math.tau * freq * ts) + 0.28 * np.sin(math.tau * (freq * 2.0) * ts) + 0.16 * np.sin(math.tau * (freq * 3.0) * ts)
            out[s0:] += sig * env * amp
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.09, np.clip((dur - t) / 0.09, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_storm_ward_cap_pulse(dur=0.62, sr=BGM_SR):
    """Protective frost-and-aether ward harmonic pulse at the 0.50x mitigation cap (~0.62s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.01, 523.25, 0.24), (0.06, 659.25, 0.24), (0.12, 987.77, 0.26), (0.18, 1318.51, 0.22)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.008) * np.exp(-6.2 * ts)
            out[s0:] += (0.72 * np.sin(math.tau * freq * ts) + 0.28 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-9.0 * ts)) * env * amp
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 83 (WAVE B-1): SPATIAL STEREO AUDIO & BIOME SOUNDSCAPE (320 WAV MILESTONE!)
# ---------------------------------------------------------------------------
def _make_seamless_loop(arr, fade_sec=0.18, sr=BGM_SR):
    n = arr.size
    fn = min(int(round(fade_sec * sr)), n // 4)
    if fn <= 4:
        return arr
    ramp = np.linspace(0.0, 1.0, fn, dtype=np.float64)
    out = arr.copy()
    out[:fn] = out[:fn] * ramp + out[-fn:] * (1.0 - ramp)
    out = out[:-fn]
    out -= float(np.mean(out))
    return out


def gen_river_cascade_stereo(dur=4.0, sr=BGM_SR):
    """True Stereo 2-Ch 44.1 kHz Studio Ghibli sparkling river & stone-arch cascade loop (~4.0s)."""
    n = int(round((dur + 0.22) * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng_l = np.random.default_rng(8301)
    rng_r = np.random.default_rng(8302)
    # Independent decorrelated left/right water rush + gentle brook burble
    def _water_ch(rng, ph_off):
        w = rng.standard_normal(n)
        rush = (_one_pole_lp(w, 0.24) - _one_pole_lp(w, 0.045)) * 0.42
        spray = (_one_pole_lp(rng.standard_normal(n), 0.56) - _one_pole_lp(rng.standard_normal(n), 0.22)) * 0.16
        sw = 0.72 + 0.28 * np.sin(math.tau * 0.50 * t + ph_off)
        ch = (rush + spray) * sw
        # Sparkling pebble/bubble water plinks
        for bi in range(18):
            st = (bi * 0.21 + (0.07 if ph_off > 0.0 else 0.0)) % (dur - 0.1)
            s0 = int(round(st * sr))
            if s0 < n - 800:
                bl = min(1400, n - s0)
                tb = np.arange(bl, dtype=np.float64) / float(sr)
                f0 = 620.0 + ((bi * 173 + int(ph_off * 100)) % 680)
                ch[s0:s0 + bl] += np.sin(math.tau * (f0 + 420.0 * tb) * tb) * np.exp(-38.0 * tb) * 0.06
        return _make_seamless_loop(np.tanh(ch * 1.15), 0.22, sr)
    return _water_ch(rng_l, 0.0), _water_ch(rng_r, 1.57)


def gen_mill_wheel_oak_creak(dur=3.6, sr=BGM_SR):
    """44.1 kHz rhythmic oak waterwheel paddle splash & warm wooden axle turn loop (~3.6s)."""
    n = int(round((dur + 0.18) * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8303)
    w = rng.standard_normal(n)
    flow = (_one_pole_lp(w, 0.20) - _one_pole_lp(w, 0.04)) * 0.30
    # 6 rhythmic wooden paddle splashes across 3.6s (every 0.6s)
    pulse = 0.58 + 0.42 * np.maximum(0.0, np.sin(math.tau * (1.0 / 0.60) * t)) ** 2
    out = flow * pulse
    for k in range(6):
        s0 = int(round((k * 0.60 + 0.08) * sr))
        if s0 < n - 4000:
            cl = min(7500, n - s0)
            tc = np.arange(cl, dtype=np.float64) / float(sr)
            # Warm wooden timber groan + splash thump
            creak = (np.sin(math.tau * (148.0 + 18.0 * np.sin(math.tau * 7.0 * tc)) * tc) * 0.14
                     + np.sin(math.tau * 296.0 * tc) * 0.07) * np.minimum(1.0, tc / 0.025) * np.exp(-9.5 * tc)
            splash = (_one_pole_lp(rng.standard_normal(cl), 0.38) - _one_pole_lp(rng.standard_normal(cl), 0.10)) * np.exp(-11.0 * tc) * 0.24
            out[s0:s0 + cl] += creak + splash
    return _make_seamless_loop(np.tanh(out * 1.10), 0.18, sr)


def gen_alpine_pine_breeze(dur=4.0, sr=BGM_SR):
    """44.1 kHz crisp mountain pine needle wind + delicate frost crystal shimmer loop (~4.0s)."""
    n = int(round((dur + 0.20) * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8304)
    w = rng.standard_normal(n)
    wind = (_one_pole_lp(w, 0.12) - _one_pole_lp(w, 0.025)) * (0.34 + 0.16 * np.sin(math.tau * 0.50 * t))
    needles = (_one_pole_lp(rng.standard_normal(n), 0.44) - _one_pole_lp(rng.standard_normal(n), 0.18)) * (0.12 + 0.08 * np.cos(math.tau * 0.75 * t))
    out = wind + needles
    for st, freq in [(0.45, 1318.51), (1.35, 1567.98), (2.40, 1760.00), (3.25, 2093.00)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            out[s0:] += np.sin(math.tau * freq * ts) * np.minimum(1.0, ts / 0.02) * np.exp(-4.2 * ts) * 0.08
    return _make_seamless_loop(np.tanh(out * 1.05), 0.20, sr)


def gen_desert_oasis_harp(dur=4.0, sr=BGM_SR):
    """44.1 kHz warm desert breeze + gentle sunlit pentatonic oasis harp shimmer loop (~4.0s)."""
    n = int(round((dur + 0.20) * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8305)
    breeze = (_one_pole_lp(rng.standard_normal(n), 0.09) - _one_pole_lp(rng.standard_normal(n), 0.02)) * (0.28 + 0.12 * np.sin(math.tau * 0.5 * t))
    out = breeze.copy()
    for st, freq in [(0.25, 392.00), (0.80, 493.88), (1.45, 587.33), (2.10, 783.99), (2.85, 659.25), (3.45, 587.33)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            harp = (0.72 * np.sin(math.tau * freq * ts) + 0.22 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-3.0 * ts))
            out[s0:] += harp * np.minimum(1.0, ts / 0.005) * np.exp(-3.8 * ts) * 0.12
    return _make_seamless_loop(np.tanh(out * 1.05), 0.20, sr)


def gen_cozy_meadow_birds(dur=4.0, sr=BGM_SR):
    """44.1 kHz peaceful Studio Ghibli morning meadow breeze & soft songbird chirps loop (~4.0s)."""
    n = int(round((dur + 0.20) * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8306)
    breeze = (_one_pole_lp(rng.standard_normal(n), 0.08) - _one_pole_lp(rng.standard_normal(n), 0.018)) * 0.22
    out = breeze.copy()
    chirps = [
        (0.32, 2450.0, 3150.0, 0.11),
        (0.48, 2800.0, 2350.0, 0.09),
        (1.55, 2200.0, 2950.0, 0.13),
        (1.74, 2950.0, 3420.0, 0.10),
        (2.82, 2600.0, 2150.0, 0.12),
        (3.05, 2400.0, 3180.0, 0.11),
    ]
    for st, f0, f1, cdur in chirps:
        s0 = int(round(st * sr))
        cl = int(round(cdur * sr))
        if s0 + cl < n:
            tc = np.arange(cl, dtype=np.float64) / float(sr)
            p = tc / cdur
            f_inst = f0 + (f1 - f0) * np.sin(math.pi * p)
            ph = np.cumsum(f_inst) * (math.tau / float(sr))
            env = np.sin(math.pi * p) ** 1.4
            out[s0:s0 + cl] += (0.82 * np.sin(ph) + 0.18 * np.sin(ph * 2.0)) * env * 0.16
    return _make_seamless_loop(np.tanh(out * 1.06), 0.20, sr)


# ---------------------------------------------------------------------------
# ROUND 84 (WAVE B-2): ACCESSIBILITY, KEYBIND & COMPACT HUD AUDIO (325 WAV MILESTONE!)
# ---------------------------------------------------------------------------
def gen_keybind_conflict_swap(dur=0.26, sr=BGM_SR):
    """Tactile mechanical dual-key auto-swap double-clack + harmonic chime (~0.26s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8401)
    out = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.004, 587.33, 0.26), (0.072, 880.00, 0.30)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            clack = (_one_pole_lp(rng.standard_normal(n - s0), 0.60) - _one_pole_lp(rng.standard_normal(n - s0), 0.22)) * np.exp(-85.0 * ts) * 0.34
            bell = (0.76 * np.sin(math.tau * freq * ts) + 0.24 * np.sin(math.tau * (freq * 2.0) * ts)) * np.minimum(1.0, ts / 0.002) * np.exp(-16.0 * ts) * amp
            out[s0:] += clack + bell
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.035, np.clip((dur - t) / 0.035, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_language_switch_chime(dur=0.34, sr=BGM_SR):
    """Airy storybook page-turn swoosh + bright celesta arpeggio chime (~0.34s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8402)
    swoosh = (_one_pole_lp(rng.standard_normal(n), 0.42) - _one_pole_lp(rng.standard_normal(n), 0.14)) * np.minimum(1.0, t / 0.018) * np.exp(-18.0 * t) * 0.24
    out = swoosh.copy()
    for st, freq, amp in [(0.015, 783.99, 0.22), (0.068, 1046.50, 0.24), (0.125, 1318.51, 0.26)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.003) * np.exp(-11.5 * ts)
            sig = 0.72 * np.sin(math.tau * freq * ts) + 0.22 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-14.0 * ts) + 0.06 * np.sin(math.tau * (freq * 3.0) * ts)
            out[s0:] += sig * env * amp
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.045, np.clip((dur - t) / 0.045, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_pause_a11y_open(dur=0.30, sr=BGM_SR):
    """Warm brass hinge click + gentle Studio Ghibli harp triad (~0.30s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8403)
    hinge = (_one_pole_lp(rng.standard_normal(n), 0.48) - _one_pole_lp(rng.standard_normal(n), 0.16)) * np.exp(-65.0 * t) * 0.28
    out = hinge.copy()
    for st, freq, amp in [(0.012, 523.25, 0.22), (0.045, 659.25, 0.22), (0.080, 783.99, 0.24)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.004) * np.exp(-11.0 * ts)
            harp = 0.76 * np.sin(math.tau * freq * ts) + 0.24 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-8.0 * ts)
            out[s0:] += harp * env * amp
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.04, np.clip((dur - t) / 0.04, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_buff_tray_expire_tick(dur=0.13, sr=BGM_SR):
    """Subtle soft woodblock & glass pocket-watch tick for expiring buffs (~0.13s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8404)
    tap = (_one_pole_lp(rng.standard_normal(n), 0.62) - _one_pole_lp(rng.standard_normal(n), 0.25)) * np.exp(-110.0 * t) * 0.28
    wood = np.sin(math.tau * 1174.66 * t) * np.minimum(1.0, t / 0.0015) * np.exp(-36.0 * t) * 0.30
    glass = np.sin(math.tau * 2349.32 * t) * np.minimum(1.0, t / 0.0015) * np.exp(-44.0 * t) * 0.14
    out = np.tanh((tap + wood + glass) * 1.05)
    out *= np.where(t > dur - 0.02, np.clip((dur - t) / 0.02, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_career_dropdown_select(dur=0.24, sr=BGM_SR):
    """Warm parchment slide + golden seal marimba pluck (~0.24s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8405)
    paper = (_one_pole_lp(rng.standard_normal(n), 0.36) - _one_pole_lp(rng.standard_normal(n), 0.12)) * np.exp(-38.0 * t) * 0.22
    out = paper.copy()
    for st, freq, amp in [(0.008, 659.25, 0.26), (0.052, 987.77, 0.28)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.002) * np.exp(-17.0 * ts)
            marimba = 0.80 * np.sin(math.tau * freq * ts) + 0.20 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-24.0 * ts)
            out[s0:] += marimba * env * amp
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.03, np.clip((dur - t) / 0.03, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 85 (WAVE C FINALE): STAMP BOOK, SCENIC CATBUS, GLIDER DIVE & PRESTIGE (330 / 330 WAV STUDIO MILESTONE!)
# ---------------------------------------------------------------------------
def gen_stamp_book_ink_press(dur=0.34, sr=BGM_SR):
    """44.1 kHz tactile wooden ink-stamp press on parchment + joyful celesta glint (~0.34s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8501)
    # 1. Warm wooden stamp press thud (t=0.006s)
    f_thud = 88.0 + 130.0 * np.exp(-42.0 * t)
    ph_t = np.cumsum(math.tau * f_thud / float(sr))
    thud = np.sin(ph_t) * np.minimum(1.0, t / 0.0025) * np.exp(-26.0 * t) * 0.42
    # 2. Crisp parchment ink-pad suction rustle
    ink_pad = (_one_pole_lp(rng.standard_normal(n), 0.48) - _one_pole_lp(rng.standard_normal(n), 0.14)) * np.exp(-32.0 * t) * 0.26
    out = thud + ink_pad
    # 3. Bright celesta seal confirmation chime (A5 -> E6)
    for st, freq, amp in [(0.048, 880.00, 0.24), (0.112, 1318.51, 0.28)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.0025) * np.exp(-12.5 * ts)
            cel = 0.72 * np.sin(math.tau * freq * ts) + 0.22 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-16.0 * ts) + 0.06 * np.sin(math.tau * (freq * 3.0) * ts)
            out[s0:] += cel * env * amp
    out = np.tanh(out * 1.05)
    out *= np.where(t > dur - 0.04, np.clip((dur - t) / 0.04, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_catbus_scenic_gallop(dur=1.25, sr=BGM_SR):
    """44.1 kHz whimsical 12-paw Catbus meadow gallop + warm purr swell + golden breeze (~1.25s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8502)
    # 1. Airy meadow rush swell
    wind = (_one_pole_lp(rng.standard_normal(n), 0.24) - _one_pole_lp(rng.standard_normal(n), 0.04)) * np.sin(math.pi * t / dur) ** 0.8 * 0.30
    # 2. Warm feline purr-hum chord (130.8 Hz + 196.0 Hz with 22 Hz purr AM)
    purr_mod = 0.72 + 0.28 * np.sin(math.tau * 22.0 * t)
    purr = (0.55 * np.sin(math.tau * 130.81 * t) + 0.35 * np.sin(math.tau * 196.00 * t)) * purr_mod * np.sin(math.pi * t / dur) * 0.22
    out = wind + purr
    # 3. 8 nimble multi-paw soft meadow bounds
    for k in range(8):
        st = 0.04 + k * 0.135
        s0 = int(round(st * sr))
        if s0 < n - 1200:
            bl = min(4400, n - s0)
            tb = np.arange(bl, dtype=np.float64) / float(sr)
            bf = (74.0 + (k % 3) * 14.0) + 90.0 * np.exp(-36.0 * tb)
            bph = np.cumsum(math.tau * bf / float(sr))
            paw = np.sin(bph) * np.minimum(1.0, tb / 0.003) * np.exp(-20.0 * tb) * 0.34
            grass = (_one_pole_lp(rng.standard_normal(bl), 0.42) - _one_pole_lp(rng.standard_normal(bl), 0.14)) * np.exp(-26.0 * tb) * 0.16
            out[s0:s0 + bl] += paw + grass
    # 4. Playful wooden flute glint at lift-off
    for st, freq, amp in [(0.18, 659.25, 0.14), (0.34, 783.99, 0.16), (0.52, 987.77, 0.18)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            out[s0:] += np.sin(math.tau * freq * ts) * np.minimum(1.0, ts / 0.015) * np.exp(-6.5 * ts) * amp
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.09, np.clip((dur - t) / 0.09, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_glider_dive_whoosh(dur=0.62, sr=BGM_SR):
    """44.1 kHz crisp aerodynamic pitch-dive wind rush & taut Mehve wing sail flutter (~0.62s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    p = t / max(0.01, dur)
    rng = np.random.default_rng(8503)
    w = rng.standard_normal(n)
    low_rush = _one_pole_lp(w, 0.16) - _one_pole_lp(w, 0.03)
    hi_rush = _one_pole_lp(w, 0.54) - _one_pole_lp(w, 0.20)
    env = np.minimum(1.0, t / 0.08) * np.exp(-3.2 * np.maximum(0.0, t - 0.14))
    # Pitch-dive Doppler sweep tone + sail flutter modulation
    flutter = 0.78 + 0.22 * np.sin(math.tau * (16.0 + 14.0 * p) * t)
    f_air = 280.0 + 460.0 * np.sin(math.pi * p) ** 1.2
    ph_a = np.cumsum(math.tau * f_air / float(sr))
    whistle = np.sin(ph_a) * np.sin(math.pi * p) ** 1.5 * 0.14
    out = (low_rush * 0.42 + hi_rush * 0.34 * flutter + whistle) * env
    out = np.tanh(out * 1.08)
    out *= np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_weekly_contract_seal(dur=0.72, sr=BGM_SR):
    """44.1 kHz royal wax-seal stamp + radiant Ghibli harp & golden bell triad (~0.72s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8504)
    # 1. Warm brass wax-seal thump
    seal_f = 95.0 + 140.0 * np.exp(-38.0 * t)
    seal = np.sin(np.cumsum(math.tau * seal_f / float(sr))) * np.minimum(1.0, t / 0.003) * np.exp(-22.0 * t) * 0.38
    crisp = (_one_pole_lp(rng.standard_normal(n), 0.52) - _one_pole_lp(rng.standard_normal(n), 0.18)) * np.exp(-52.0 * t) * 0.20
    out = seal + crisp
    # 2. Ascending radiant G-major9 harp arpeggio + golden bell crown
    notes = [(0.030, 392.00, 0.22), (0.095, 493.88, 0.24), (0.160, 587.33, 0.25), (0.225, 783.99, 0.28), (0.295, 880.00, 0.30)]
    for st, freq, amp in notes:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.004) * np.exp(-6.4 * ts)
            sig = 0.68 * np.sin(math.tau * freq * ts) + 0.24 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-9.0 * ts) + 0.08 * np.sin(math.tau * (freq * 3.0) * ts)
            out[s0:] += sig * env * amp
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_prestige_rank_ascend(dur=1.15, sr=BGM_SR):
    """44.1 kHz noble Studio Ghibli orchestral horn, harp sweep & shimmering royal bell promotion fanfare (~1.15s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    # 1. Warm French-horn climbing motif (C4 -> G4 -> C5 -> E5)
    horns = [(0.015, 0.22, 261.63, 0.24), (0.165, 0.24, 392.00, 0.28), (0.330, 0.72, 523.25, 0.34), (0.350, 0.70, 659.25, 0.26)]
    for st, hdur, freq, amp in horns:
        s0 = int(round(st * sr))
        if s0 < n:
            hl = min(n - s0, int(round((hdur + 0.14) * sr)))
            th = np.arange(hl, dtype=np.float64) / float(sr)
            att = np.minimum(1.0, th / 0.028)
            rel = np.exp(-3.4 * np.maximum(0.0, th - hdur * 0.55))
            horn = 0.56 * np.sin(math.tau * freq * th) + 0.26 * np.sin(math.tau * (freq * 2.0) * th) + 0.12 * np.sin(math.tau * (freq * 3.0) * th) + 0.06 * np.sin(math.tau * (freq * 4.0) * th)
            out[s0:s0 + hl] += horn * att * rel * amp
    # 2. Shimmering golden harp & crown bell arpeggio
    bells = [(0.12, 523.25, 0.16), (0.20, 659.25, 0.18), (0.28, 783.99, 0.20), (0.36, 1046.50, 0.26), (0.44, 1318.51, 0.24), (0.52, 1567.98, 0.22)]
    for st, freq, amp in bells:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.003) * np.exp(-4.6 * ts)
            sig = 0.62 * np.sin(math.tau * freq * ts) + 0.26 * np.sin(math.tau * (freq * 2.0) * ts) * np.exp(-6.5 * ts) + 0.12 * np.sin(math.tau * (freq * 3.0) * ts) * np.exp(-9.5 * ts)
            out[s0:] += sig * env * amp
    out = np.tanh(out * 1.07)
    out *= np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# ROUND 86 STUDIO AUDIO (+5 WAVs -> 335 / 335 Audio Studio Milestone!)
# ---------------------------------------------------------------------------

def gen_glider_flare_whoosh(dur=0.54, sr=BGM_SR):
    """44.1 kHz silky canvas upward flare lift & airy glide recovery whoosh (~0.54s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8601)
    noise = rng.standard_normal(n)
    lp1 = _one_pole_lp(noise, min(0.95, math.tau * 480.0 / float(sr)))
    lp2 = _one_pole_lp(noise, min(0.95, math.tau * 1850.0 / float(sr)))
    band = lp2 - lp1
    env = np.sin(math.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.35
    f_sweep = 260.0 + 420.0 * (t / dur) ** 1.25
    ph = np.cumsum(math.tau * f_sweep / float(sr))
    sail_billow = 0.24 * np.sin(ph) * np.exp(-3.4 * np.maximum(0.0, t - 0.08)) * np.minimum(1.0, t / 0.04)
    shimmer = 0.08 * np.sin(math.tau * 783.99 * t) * np.exp(-6.2 * t)
    out = band * env * 0.55 + sail_billow + shimmer
    out = np.tanh(out * 1.15)
    out *= np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_headshot_kill_crunch(dur=0.38, sr=BGM_SR):
    """44.1 kHz crisp crystalline headshot-elimination confirm crunch & bell glint (~0.38s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8602)
    # 1. Punchy transient body thump
    f_thump = 165.0 * np.exp(-26.0 * t) + 58.0
    thump = np.sin(np.cumsum(math.tau * f_thump / float(sr))) * np.exp(-19.0 * t) * 0.44
    # 2. Crisp crystalline crack noise burst
    crack = (_one_pole_lp(rng.standard_normal(n), min(0.95, math.tau * 4600.0 / float(sr))) - _one_pole_lp(rng.standard_normal(n), min(0.95, math.tau * 1100.0 / float(sr)))) * np.exp(-42.0 * t) * 0.48
    # 3. High confirm bell sparkle (E6 -> B6)
    bell = np.zeros(n, dtype=np.float64)
    for st, freq, amp in [(0.004, 1318.51, 0.30), (0.048, 1975.53, 0.28), (0.085, 2637.02, 0.18)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            bell[s0:] += np.sin(math.tau * freq * ts) * np.minimum(1.0, ts / 0.0018) * np.exp(-13.5 * ts) * amp
    out = np.tanh((thump + crack + bell) * 1.18)
    out *= np.where(t > dur - 0.05, np.clip((dur - t) / 0.05, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_duel_match_point_drum(dur=0.96, sr=BGM_SR):
    """44.1 kHz dramatic Ghibli taiko double-hit & warm brass match-point sting (~0.96s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(8603)
    out = np.zeros(n, dtype=np.float64)
    # Two booming taiko strikes (t=0.01s, t=0.25s)
    for st, base_f, amp in [(0.012, 74.0, 0.56), (0.255, 68.0, 0.68)]:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            f_d = base_f + 95.0 * np.exp(-24.0 * ts)
            skin = np.sin(np.cumsum(math.tau * f_d / float(sr))) * np.minimum(1.0, ts / 0.004) * np.exp(-5.4 * ts)
            slap = _one_pole_lp(rng.standard_normal(n - s0), min(0.95, math.tau * 1800.0 / float(sr))) * np.exp(-36.0 * ts) * 0.24
            out[s0:] += (skin + slap) * amp
    # Warm low brass tension chord (D3 + A3 + F4)
    s_b = int(round(0.24 * sr))
    tb = np.arange(n - s_b, dtype=np.float64) / float(sr)
    b_env = np.minimum(1.0, tb / 0.05) * np.exp(-2.8 * tb)
    for freq, amp in [(146.83, 0.20), (220.00, 0.18), (349.23, 0.14)]:
        out[s_b:] += (0.62 * np.sin(math.tau * freq * tb) + 0.26 * np.sin(math.tau * freq * 2.0 * tb) + 0.12 * np.sin(math.tau * freq * 3.0 * tb)) * b_env * amp
    out = np.tanh(out * 1.12)
    out *= np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_rematch_ready_chime(dur=0.58, sr=BGM_SR):
    """44.1 kHz warm Ghibli harp triad & subtle forged-anvil spark for instant rematch (~0.58s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    notes = [(0.008, 392.00, 0.28), (0.068, 493.88, 0.28), (0.128, 587.33, 0.30), (0.188, 783.99, 0.34)]
    for st, freq, amp in notes:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.003) * np.exp(-6.4 * ts)
            sig = 0.65 * np.sin(math.tau * freq * ts) + 0.24 * np.sin(math.tau * freq * 2.0 * ts) * np.exp(-8.5 * ts) + 0.11 * np.sin(math.tau * freq * 3.0 * ts) * np.exp(-12.0 * ts)
            out[s0:] += sig * env * amp
    # Tiny bright anvil ping at peak
    s_p = int(round(0.19 * sr))
    tp = np.arange(n - s_p, dtype=np.float64) / float(sr)
    out[s_p:] += (np.sin(math.tau * 2349.32 * tp) * 0.14 + np.sin(math.tau * 3520.0 * tp) * 0.08) * np.exp(-16.0 * tp)
    out = np.tanh(out * 1.10)
    out *= np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


def gen_stamp_book_complete_fanfare(dur=1.28, sr=BGM_SR):
    """44.1 kHz joyful Ghibli flute, celesta & warm brass fanfare for 14/14 Explorer Stamps (~1.28s)."""
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    out = np.zeros(n, dtype=np.float64)
    # 1. Celebratory celesta & flute ascending run (G4 -> B4 -> D5 -> F#5 -> G5 -> B5)
    chimes = [(0.015, 392.00, 0.22), (0.095, 493.88, 0.24), (0.175, 587.33, 0.26), (0.255, 739.99, 0.26), (0.340, 783.99, 0.34), (0.440, 987.77, 0.30), (0.540, 1174.66, 0.26)]
    for st, freq, amp in chimes:
        s0 = int(round(st * sr))
        if s0 < n:
            ts = np.arange(n - s0, dtype=np.float64) / float(sr)
            env = np.minimum(1.0, ts / 0.004) * np.exp(-4.0 * ts)
            sig = 0.64 * np.sin(math.tau * freq * ts) + 0.24 * np.sin(math.tau * freq * 2.0 * ts) * np.exp(-6.0 * ts) + 0.12 * np.sin(math.tau * freq * 3.0 * ts) * np.exp(-9.0 * ts)
            out[s0:] += sig * env * amp
    # 2. Warm G-major brass/woodwind sustain chord underneath
    s_ch = int(round(0.32 * sr))
    tc = np.arange(n - s_ch, dtype=np.float64) / float(sr)
    c_env = np.minimum(1.0, tc / 0.06) * np.exp(-2.6 * tc)
    for freq, amp in [(196.00, 0.18), (293.66, 0.16), (392.00, 0.18), (493.88, 0.14)]:
        out[s_ch:] += (0.62 * np.sin(math.tau * freq * tc) + 0.26 * np.sin(math.tau * freq * 2.0 * tc) + 0.12 * np.sin(math.tau * freq * 3.0 * tc)) * c_env * amp
    out = np.tanh(out * 1.06)
    out *= np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    out -= float(np.mean(out))
    return out


# ---------------------------------------------------------------------------
# STUDIO FOLEY UPGRADE (44 Core Gameplay SFX + 2 Ambient Loops @ 44.1 kHz)
# Multi-layered procedural DSP: Karplus-Strong, modal metallic rings,
# formant-filtered vocal clucks, shaped noise transients & short room tails.
# ---------------------------------------------------------------------------
def _karplus_strong(dur, freq, sr=44100, decay=0.992, brightness=0.55, seed=1):
    """Fast block-vectorized Karplus-Strong plucked string synthesis."""
    n = max(16, int(round(dur * sr)))
    delay = max(4, int(round(float(sr) / max(30.0, float(freq)))))
    rng = np.random.default_rng(seed)
    out = np.zeros(n + delay, dtype=np.float64)
    burst = rng.standard_normal(delay)
    burst = _fft_filter(burst, sr=sr, lp_hz=1200.0 + 6200.0 * brightness, hp_hz=90.0, order=1, is_loop=True)
    burst -= float(np.mean(burst))
    out[:delay] = burst
    a = max(0.05, min(0.95, 0.5 * brightness + 0.25))
    b = 1.0 - a
    pos = delay
    while pos < n:
        step = min(delay, n - pos)
        prev = out[pos - delay:pos - delay + step]
        prev1 = np.empty_like(prev)
        prev1[0] = out[pos - delay - 1] if (pos - delay - 1) >= 0 else prev[0]
        if step > 1:
            prev1[1:] = prev[:-1]
        out[pos:pos + step] = decay * (a * prev + b * prev1)
        pos += step
    return out[:n]


def _modal_ring(dur, base_hz, ratios, amps, decays, sr=44100):
    """Inharmonic modal metallic resonator (anvil, axe edge, coins, shield, bells)."""
    n = max(16, int(round(dur * sr)))
    t = np.arange(n, dtype=np.float64) / float(sr)
    nyq = 0.46 * float(sr)
    out = np.zeros(n, dtype=np.float64)
    for r, a, d in zip(ratios, amps, decays):
        f = float(base_hz) * float(r)
        if f < nyq:
            out += float(a) * np.sin(math.tau * f * t) * np.exp(-float(d) * t)
    return out * np.minimum(1.0, t / 0.0015)


def _short_room(sig, sr=44100, rt60=0.24, wet=0.18, lp_hz=5200.0, seed=11):
    """Natural short room ambience via zero-padded FFT convolution (keeps original buffer length)."""
    x = np.asarray(sig, dtype=np.float64)
    n = x.size
    if n < 64 or wet <= 1e-4:
        return x.copy()
    n_ir = max(64, int(round(rt60 * sr)))
    t = np.arange(n_ir, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(seed)
    ir = rng.standard_normal(n_ir) * np.exp(-6.9078 * t / max(0.03, rt60))
    for d_s, g in [(0.007, 0.55), (0.013, 0.38), (0.021, 0.26), (0.033, 0.16)]:
        idx = int(round(d_s * sr))
        if idx < n_ir:
            ir[idx] += g
    ir = _fft_filter(ir, sr=sr, lp_hz=lp_hz, hp_hz=120.0, order=1, is_loop=True)
    ir /= max(1e-8, float(np.sqrt(np.sum(ir * ir))))
    n_fft = _next_pow2(n + n_ir)
    rev = np.fft.irfft(np.fft.rfft(x, n=n_fft) * np.fft.rfft(ir, n=n_fft), n=n_fft)[:n]
    return x * (1.0 - wet * 0.25) + rev * wet


def _formant_filter(sig, sr, formants):
    """Parallel resonant formant filter in FFT domain for organic vocal/cluck/brass timbres.
    formants: list of (center_hz, bandwidth_hz, gain).
    """
    x = np.asarray(sig, dtype=np.float64)
    n = x.size
    n_fft = _next_pow2(n + 1024)
    X = np.fft.rfft(x, n=n_fft)
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / float(sr))
    H = np.zeros_like(freqs)
    for fc, bw, g in formants:
        bw_s = max(25.0, float(bw))
        H += float(g) / np.sqrt(1.0 + ((freqs - float(fc)) / (0.5 * bw_s)) ** 2)
    return np.fft.irfft(X * H, n=n_fft)[:n]


def _swept_bp_noise(dur, sr, f_lo_arr, f_hi_arr, seed=1):
    """Time-varying bandpass noise created by crossfading 4 fixed spectral bands (fast, smooth, vectorized)."""
    n = max(16, int(round(dur * sr)))
    rng = np.random.default_rng(seed)
    w = rng.standard_normal(n)
    centers = [280.0, 720.0, 1850.0, 4600.0]
    bands = [
        _fft_filter(w, sr=sr, hp_hz=c * 0.48, lp_hz=c * 1.95, order=2, is_loop=False)
        for c in centers
    ]
    fc = 0.5 * (np.asarray(f_lo_arr) + np.asarray(f_hi_arr))
    out = np.zeros(n, dtype=np.float64)
    w_sum = np.full(n, 1e-6, dtype=np.float64)
    for c, b in zip(centers, bands):
        wt = np.exp(-0.5 * (np.log2(np.maximum(80.0, fc) / c) / 0.85) ** 2)
        out += b * wt
        w_sum += wt
    return out / w_sum


def _pitch_sweep_sine(dur, f_arr, sr=44100):
    ph = np.cumsum(math.tau * np.asarray(f_arr, dtype=np.float64) / float(sr))
    return np.sin(ph)


# --- Weapons (10) ---
def _core_bow_shoot(sr=44100):
    dur = 0.24
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1001)
    twang = _karplus_strong(dur, 185.0, sr, decay=0.986, brightness=0.62, seed=1001) * np.exp(-13.0 * t) * 0.72
    wood = _pitch_sweep_sine(dur, 125.0 + 190.0 * np.exp(-65.0 * t), sr) * np.exp(-34.0 * t) * 0.52
    zip_n = _swept_bp_noise(dur, sr, 900.0 + 1800.0 * np.exp(-18.0 * t), 2200.0 + 3800.0 * np.exp(-18.0 * t), seed=1002)
    zip_env = np.minimum(1.0, t / 0.008) * np.exp(-22.0 * np.maximum(0.0, t - 0.015))
    snap = _fft_filter(rng.standard_normal(n), sr, hp_hz=1400.0, lp_hz=6200.0) * np.exp(-140.0 * t) * 0.45
    return _short_room(twang + wood + zip_n * zip_env * 0.58 + snap, sr, rt60=0.16, wet=0.12, seed=1003)


def _core_hunter_longshot_twang(sr=44100):
    dur = 0.34
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1011)
    tw1 = _karplus_strong(dur, 138.0, sr, decay=0.991, brightness=0.72, seed=1011) * np.exp(-8.5 * t) * 0.78
    tw2 = _karplus_strong(dur, 276.0, sr, decay=0.985, brightness=0.55, seed=1012) * np.exp(-14.0 * t) * 0.34
    wood = _pitch_sweep_sine(dur, 92.0 + 170.0 * np.exp(-52.0 * t), sr) * np.exp(-24.0 * t) * 0.55
    whoosh = _swept_bp_noise(dur, sr, 600.0 + 2400.0 * np.exp(-14.0 * t), 1600.0 + 4800.0 * np.exp(-14.0 * t), seed=1013)
    w_env = np.minimum(1.0, t / 0.010) * np.exp(-15.0 * np.maximum(0.0, t - 0.02))
    snap = _fft_filter(rng.standard_normal(n), sr, hp_hz=1800.0, lp_hz=7600.0) * np.exp(-120.0 * t) * 0.48
    return _short_room(tw1 + tw2 + wood + whoosh * w_env * 0.52 + snap, sr, rt60=0.22, wet=0.16, seed=1014)


def _core_power_shot(sr=44100):
    dur = 0.40
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    tw = _karplus_strong(dur, 152.0, sr, decay=0.992, brightness=0.80, seed=1021) * np.exp(-7.5 * t) * 0.75
    sub = _pitch_sweep_sine(dur, 64.0 + 210.0 * np.exp(-42.0 * t), sr) * np.exp(-12.0 * t) * 0.65
    crack = _fft_filter(np.random.default_rng(1022).standard_normal(n), sr, hp_hz=1200.0, lp_hz=8500.0) * np.exp(-58.0 * t) * 0.62
    ring = _modal_ring(dur, 660.0, [1.0, 1.5, 2.01, 3.02], [0.24, 0.14, 0.10, 0.05], [10.0, 13.0, 16.0, 22.0], sr)
    return _short_room(tw + sub + crack + ring, sr, rt60=0.26, wet=0.20, seed=1023)


def _core_sniper_shot(sr=44100):
    dur = 0.48
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1031)
    # Explosive muzzle crack + supersonic whip + deep chest punch + crisp mechanical ring
    crack = _fft_filter(rng.standard_normal(n), sr, hp_hz=700.0, lp_hz=9200.0) * np.exp(-44.0 * t) * 1.15
    punch = _pitch_sweep_sine(dur, 48.0 + 260.0 * np.exp(-54.0 * t), sr) * np.exp(-14.0 * t) * 0.95
    roar = _fft_filter(rng.standard_normal(n), sr, hp_hz=90.0, lp_hz=1100.0) * np.exp(-11.0 * np.maximum(0.0, t - 0.012)) * 0.65
    whip = _pitch_sweep_sine(dur, 320.0 + 2400.0 * np.exp(-75.0 * t), sr) * np.exp(-48.0 * t) * 0.35
    bolt = np.zeros(n)
    b0 = int(round(0.19 * sr))
    if b0 < n - 800:
        bl = n - b0
        tb = np.arange(bl) / float(sr)
        bolt[b0:] = _modal_ring(bl / float(sr), 1850.0, [1.0, 1.82, 2.74], [0.16, 0.11, 0.07], [48.0, 62.0, 80.0], sr)
        bolt[b0:] += _fft_filter(rng.standard_normal(bl), sr, hp_hz=2200.0, lp_hz=7000.0) * np.exp(-95.0 * tb) * 0.14
    raw = np.tanh((crack + punch + roar + whip) * 1.35) + bolt
    return _short_room(raw, sr, rt60=0.38, wet=0.28, lp_hz=4400.0, seed=1032)


def _core_axe_swing(sr=44100):
    dur = 0.28
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    p = t / dur
    env = (np.sin(math.pi * p) ** 1.15) * np.exp(-2.8 * np.maximum(0.0, p - 0.35))
    # Doppler low->high->low air sweep
    fc = 260.0 + 1150.0 * np.sin(math.pi * p) ** 1.6
    whoosh = _swept_bp_noise(dur, sr, fc * 0.55, fc * 1.65, seed=1041) * env * 0.92
    body = _pitch_sweep_sine(dur, 185.0 * (1.0 - 0.52 * p), sr) * env * 0.28
    edge = _modal_ring(dur, 920.0, [1.0, 1.48, 2.31], [0.09, 0.05, 0.03], [16.0, 22.0, 28.0], sr) * np.minimum(1.0, t / 0.04)
    return _short_room(whoosh + body + edge, sr, rt60=0.16, wet=0.12, seed=1042)


def _core_warrior_melee_cleave(sr=44100):
    dur = 0.34
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    p = t / dur
    env = (np.sin(math.pi * p) ** 0.95) * np.exp(-3.2 * np.maximum(0.0, p - 0.32))
    fc = 190.0 + 1450.0 * np.sin(math.pi * p) ** 1.4
    shear = _swept_bp_noise(dur, sr, fc * 0.5, fc * 1.8, seed=1051) * env * 0.95
    sub = _pitch_sweep_sine(dur, 130.0 - 62.0 * p, sr) * env * 0.42
    steel = _modal_ring(dur, 1180.0, [1.0, 1.71, 2.63], [0.14, 0.09, 0.05], [13.0, 18.0, 25.0], sr) * np.minimum(1.0, t / 0.03)
    return _short_room(shear + sub + steel, sr, rt60=0.20, wet=0.16, seed=1052)


def _core_fireball_cast(sr=44100):
    dur = 0.38
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    p = t / dur
    rng = np.random.default_rng(1061)
    env = np.minimum(1.0, t / 0.028) * np.exp(-4.8 * np.maximum(0.0, t - 0.06))
    roar = _fft_filter(rng.standard_normal(n), sr, hp_hz=90.0, lp_hz=850.0) * env * 0.85
    whoosh = _swept_bp_noise(dur, sr, 240.0 + 1300.0 * p, 620.0 + 2600.0 * p, seed=1062) * env * 0.72
    # Crisp flame crackle impulses
    imp = (rng.random(n) < 0.0022).astype(np.float64) * rng.uniform(0.4, 1.0, n)
    crackle = _fft_filter(imp, sr, hp_hz=2200.0, lp_hz=7800.0) * env * 2.8
    bass = _pitch_sweep_sine(dur, 95.0 + 140.0 * p, sr) * env * 0.34
    return _short_room(roar + whoosh + crackle + bass, sr, rt60=0.24, wet=0.18, seed=1063)


def _core_fireball_explode(sr=44100):
    dur = 0.62
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1071)
    boom = _pitch_sweep_sine(dur, 38.0 + 165.0 * np.exp(-26.0 * t), sr) * np.exp(-6.2 * t) * 1.05
    roar = _fft_filter(rng.standard_normal(n), sr, hp_hz=55.0, lp_hz=780.0) * np.minimum(1.0, t / 0.012) * np.exp(-5.4 * t) * 0.95
    mid = _swept_bp_noise(dur, sr, 300.0 + 1600.0 * np.exp(-12.0 * t), 900.0 + 3600.0 * np.exp(-12.0 * t), seed=1072) * np.exp(-9.5 * t) * 0.75
    imp = (rng.random(n) < 0.0028).astype(np.float64) * rng.uniform(0.3, 1.0, n)
    debris = _fft_filter(imp, sr, hp_hz=1800.0, lp_hz=7500.0) * np.exp(-6.0 * t) * 2.6
    return _short_room(np.tanh((boom + roar + mid + debris) * 1.25), sr, rt60=0.38, wet=0.26, lp_hz=3800.0, seed=1073)


def _core_warrior_slam_shield(sr=44100):
    dur = 0.50
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1081)
    thud = _pitch_sweep_sine(dur, 52.0 + 195.0 * np.exp(-38.0 * t), sr) * np.exp(-9.5 * t) * 0.95
    clang = _modal_ring(dur, 340.0, [1.0, 1.62, 2.38, 3.41, 4.76], [0.42, 0.30, 0.22, 0.14, 0.08], [8.0, 11.0, 15.0, 21.0, 28.0], sr)
    grit = _fft_filter(rng.standard_normal(n), sr, hp_hz=140.0, lp_hz=2600.0) * np.exp(-18.0 * t) * 0.52
    return _short_room(np.tanh((thud + clang + grit) * 1.2), sr, rt60=0.30, wet=0.22, seed=1082)


def _core_mage_soar_gust(sr=44100):
    dur = 0.42
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    p = t / dur
    env = np.minimum(1.0, t / 0.045) * np.exp(-4.0 * np.maximum(0.0, t - 0.10))
    gust = _swept_bp_noise(dur, sr, 320.0 + 1100.0 * np.sin(math.pi * p), 900.0 + 2800.0 * np.sin(math.pi * p), seed=1091) * env * 0.80
    chime = _modal_ring(dur, 587.33, [1.0, 1.5, 2.0, 2.5], [0.22, 0.16, 0.11, 0.06], [6.5, 8.0, 10.0, 14.0], sr) * np.minimum(1.0, t / 0.05)
    return _short_room(gust + chime, sr, rt60=0.28, wet=0.22, seed=1092)


# --- Hits & Combat Feedback (7) ---
def _core_hit_marker(sr=44100):
    dur = 0.095
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1101)
    # Crisp tactile bone/wood snap transient (zero piercing sine beep!)
    click = _fft_filter(rng.standard_normal(n), sr, hp_hz=1400.0, lp_hz=6800.0) * np.exp(-155.0 * t) * 0.90
    body = _pitch_sweep_sine(dur, 340.0 + 820.0 * np.exp(-130.0 * t), sr) * np.exp(-68.0 * t) * 0.65
    tick2 = np.zeros(n)
    i2 = int(round(0.014 * sr))
    if i2 < n:
        t2 = np.arange(n - i2) / float(sr)
        tick2[i2:] = _pitch_sweep_sine((n - i2) / float(sr), 1120.0 + 480.0 * np.exp(-140.0 * t2), sr) * np.exp(-88.0 * t2) * 0.36
    return click + body + tick2


def _core_crit_hit(sr=44100):
    dur = 0.28
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1111)
    snap = _fft_filter(rng.standard_normal(n), sr, hp_hz=1600.0, lp_hz=8200.0) * np.exp(-130.0 * t) * 0.82
    punch = _pitch_sweep_sine(dur, 180.0 + 520.0 * np.exp(-90.0 * t), sr) * np.exp(-42.0 * t) * 0.62
    ring = _modal_ring(dur, 1046.5, [1.0, 1.5, 2.0, 2.52, 3.01], [0.40, 0.30, 0.24, 0.14, 0.09], [11.0, 13.0, 15.0, 19.0, 24.0], sr)
    return _short_room(snap + punch + ring, sr, rt60=0.22, wet=0.18, seed=1112)


def _core_armor_break(sr=44100):
    dur = 0.38
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1121)
    crack = _pitch_sweep_sine(dur, 240.0 + 1350.0 * np.exp(-52.0 * t), sr) * np.exp(-26.0 * t) * 0.62
    shatter = _fft_filter(rng.standard_normal(n), sr, hp_hz=1800.0, lp_hz=9200.0) * np.exp(-16.0 * t) * 0.72
    shards = np.zeros(n)
    for k in range(7):
        s0 = int(round(rng.uniform(0.0, 0.11) * sr))
        if s0 < n - 400:
            sl = (n - s0) / float(sr)
            shards[s0:] += _modal_ring(sl, rng.uniform(1150.0, 2900.0), [1.0, 1.73, 2.68], [0.22, 0.14, 0.08], [26.0, 34.0, 44.0], sr)
    return _short_room(crack + shatter + shards, sr, rt60=0.26, wet=0.22, seed=1122)


def _core_rune_shield(sr=44100):
    dur = 0.48
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    env = np.minimum(1.0, t / 0.04) * np.exp(-4.2 * np.maximum(0.0, t - 0.12))
    aura = _modal_ring(dur, 293.66, [1.0, 1.5, 2.0, 3.0, 4.0], [0.36, 0.28, 0.22, 0.14, 0.08], [4.5, 5.5, 7.0, 9.5, 13.0], sr)
    shimmer = _swept_bp_noise(dur, sr, 800.0 + 1800.0 * t / dur, 2200.0 + 3600.0 * t / dur, seed=1131) * env * 0.34
    sub = np.sin(math.tau * 146.83 * t) * env * 0.32
    return _short_room(aura + shimmer + sub, sr, rt60=0.30, wet=0.22, seed=1132)


def _core_disenchant(sr=44100):
    dur = 0.32
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    p = t / dur
    env = np.minimum(1.0, t / 0.015) * np.exp(-6.5 * t)
    sweep = _swept_bp_noise(dur, sr, 2400.0 - 1800.0 * p, 5200.0 - 3800.0 * p, seed=1141) * env * 0.52
    out = sweep.copy()
    for idx, f in enumerate([1318.5, 987.77, 783.99, 587.33]):
        s0 = int(round(idx * 0.042 * sr))
        if s0 < n:
            out[s0:] += _modal_ring((n - s0) / float(sr), f, [1.0, 2.0, 3.01], [0.24, 0.12, 0.06], [16.0, 22.0, 30.0], sr)
    return _short_room(out, sr, rt60=0.22, wet=0.18, seed=1142)


def _core_ability_dash(sr=44100):
    dur = 0.26
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    p = t / dur
    env = np.minimum(1.0, t / 0.018) * np.exp(-6.2 * np.maximum(0.0, t - 0.04))
    zip_n = _swept_bp_noise(dur, sr, 360.0 + 1900.0 * p, 1100.0 + 4200.0 * p, seed=1151) * env * 0.90
    punch = _pitch_sweep_sine(dur, 140.0 + 260.0 * np.exp(-28.0 * t), sr) * np.exp(-24.0 * t) * 0.36
    return _short_room(zip_n + punch, sr, rt60=0.16, wet=0.12, seed=1152)


def _oneshot_render(dur, sr, build_fn):
    """Render a one-shot SFX using padded buffer so _add_* instrument tails never wrap into t=0."""
    n = max(16, int(round(dur * sr)))
    pad = int(round(1.5 * sr))
    buf = np.zeros(n + pad, dtype=np.float64)
    build_fn(buf, n)
    out = buf[:n].copy()
    ft = min(n // 4, int(round(0.045 * sr)))
    if ft > 8:
        out[-ft:] *= 0.5 + 0.5 * np.cos(math.pi * np.arange(ft, dtype=np.float64) / float(ft))
    return out


def _core_kill_streak(sr=44100):
    def _build(buf, n):
        _add_timpani(buf, 0.0, 45, 0.34, sr=sr)
        for st, mn in [(0.0, 69), (0.075, 73), (0.15, 76), (0.23, 81)]:
            _add_felt_piano(buf, st, 0.38, mn, 0.24, sr=sr)
            _add_celesta(buf, st + 0.01, 0.42, mn + 12, 0.14, sr=sr)
    return _short_room(_oneshot_render(0.95, sr, _build), sr, rt60=0.36, wet=0.26, seed=1161)


# --- Footsteps & Movement (8) ---
def _core_footstep_grass(sr=44100):
    dur = 0.14
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1201)
    thump = _pitch_sweep_sine(dur, 58.0 + 75.0 * np.exp(-72.0 * t), sr) * np.exp(-42.0 * t) * 0.68
    rustle = _fft_filter(rng.standard_normal(n), sr, hp_hz=950.0, lp_hz=4400.0) * np.minimum(1.0, t / 0.012) * np.exp(-26.0 * t) * 0.62
    return thump + rustle


def _core_footstep_stone(sr=44100):
    dur = 0.12
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1211)
    tap = _fft_filter(rng.standard_normal(n), sr, hp_hz=1100.0, lp_hz=5600.0) * np.exp(-125.0 * t) * 0.85
    stone = _modal_ring(dur, 480.0, [1.0, 1.84, 2.92], [0.34, 0.22, 0.12], [65.0, 88.0, 120.0], sr)
    grit = _fft_filter(rng.standard_normal(n), sr, hp_hz=2400.0, lp_hz=7200.0) * np.minimum(1.0, t / 0.008) * np.exp(-52.0 * t) * 0.22
    return _short_room(tap + stone + grit, sr, rt60=0.11, wet=0.16, seed=1212)


def _core_indoor_wood_step(sr=44100):
    dur = 0.24
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1221)
    plank = _modal_ring(dur, 162.0, [1.0, 2.08, 3.74], [0.58, 0.30, 0.14], [28.0, 42.0, 66.0], sr)
    heel = _fft_filter(rng.standard_normal(n), sr, hp_hz=420.0, lp_hz=2800.0) * np.exp(-110.0 * t) * 0.56
    return _short_room(plank + heel, sr, rt60=0.18, wet=0.20, lp_hz=3600.0, seed=1222)


def _core_footstep_water(sr=44100):
    dur = 0.24
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1231)
    splash = _swept_bp_noise(dur, sr, 600.0 + 1800.0 * np.exp(-18.0 * t), 2200.0 + 4400.0 * np.exp(-16.0 * t), seed=1231)
    splash *= np.minimum(1.0, t / 0.009) * np.exp(-15.0 * t) * 0.72
    plinks = np.zeros(n)
    for k in range(5):
        s0 = int(round(rng.uniform(0.015, 0.13) * sr))
        if s0 < n - 300:
            tl = np.arange(n - s0) / float(sr)
            f0 = rng.uniform(520.0, 1450.0)
            plinks[s0:] += _pitch_sweep_sine((n - s0) / float(sr), f0 * (1.0 + 1.45 * (1.0 - np.exp(-55.0 * tl))), sr) * np.exp(-48.0 * tl) * 0.22
    return splash + plinks


def _core_snow_crunch_step(sr=44100):
    dur = 0.18
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1241)
    env = np.minimum(1.0, t / 0.018) * np.exp(-16.0 * np.maximum(0.0, t - 0.03))
    grains = (rng.random(n) < 0.025).astype(np.float64) * rng.standard_normal(n)
    crunch = _fft_filter(grains + rng.standard_normal(n) * 0.28, sr, hp_hz=1900.0, lp_hz=6800.0) * env * 1.15
    thud = _pitch_sweep_sine(dur, 62.0 + 48.0 * np.exp(-55.0 * t), sr) * np.exp(-38.0 * t) * 0.36
    return crunch + thud


def _core_desert_sand_step(sr=44100):
    dur = 0.18
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1251)
    env = np.minimum(1.0, t / 0.022) * np.exp(-15.0 * np.maximum(0.0, t - 0.04))
    sand = _fft_filter(rng.standard_normal(n), sr, hp_hz=1200.0, lp_hz=4900.0) * env * 0.78
    thud = _pitch_sweep_sine(dur, 55.0 + 45.0 * np.exp(-50.0 * t), sr) * np.exp(-35.0 * t) * 0.38
    return sand + thud


def _core_jump_pad(sr=44100):
    dur = 0.56
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    p = t / dur
    thump = _pitch_sweep_sine(dur, 72.0 + 260.0 * np.exp(-32.0 * t), sr) * np.exp(-16.0 * t) * 0.62
    rush = _swept_bp_noise(dur, sr, 240.0 + 1800.0 * p, 700.0 + 4200.0 * p, seed=1261) * np.minimum(1.0, t / 0.02) * np.exp(-5.0 * t) * 0.62
    def _build(buf, _n):
        for idx, mn in enumerate([72, 79, 84, 91]):
            _add_celesta(buf, idx * 0.048, 0.28, mn, 0.18, sr=sr)
    return _short_room(thump + rush + _oneshot_render(dur, sr, _build), sr, rt60=0.28, wet=0.22, seed=1262)


def _core_wing_flap(sr=44100):
    dur = 0.28
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    p = t / dur
    env = np.sin(math.pi * p) ** 1.1
    cup = _pitch_sweep_sine(dur, 125.0 - 52.0 * p, sr) * env * 0.45
    feathers = _swept_bp_noise(dur, sr, 220.0 + 520.0 * np.sin(math.pi * p), 780.0 + 1650.0 * np.sin(math.pi * p), seed=1271) * env * 0.78
    return cup + feathers


# --- UI & Fanfare (5) ---
def _core_ui_click(sr=44100):
    dur = 0.068
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1301)
    # Warm crisp tactile mechanical wood/parchment press + subtle micro-release
    press = _fft_filter(rng.standard_normal(n), sr, hp_hz=1200.0, lp_hz=5800.0) * np.exp(-210.0 * t) * 0.72
    wood = _modal_ring(dur, 720.0, [1.0, 2.04], [0.44, 0.18], [95.0, 145.0], sr)
    rel = np.zeros(n)
    r0 = int(round(0.016 * sr))
    if r0 < n:
        tr = np.arange(n - r0) / float(sr)
        rel[r0:] = _fft_filter(rng.standard_normal(n - r0), sr, hp_hz=1600.0, lp_hz=6400.0) * np.exp(-240.0 * tr) * 0.22
    return press + wood + rel


def _core_countdown_tick(sr=44100):
    dur = 0.14
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1311)
    tick = _fft_filter(rng.standard_normal(n), sr, hp_hz=1800.0, lp_hz=6800.0) * np.exp(-190.0 * t) * 0.56
    ping = _modal_ring(dur, 1174.66, [1.0, 2.0, 3.0], [0.46, 0.16, 0.06], [24.0, 36.0, 52.0], sr)
    return _short_room(tick + ping, sr, rt60=0.14, wet=0.14, seed=1312)


def _core_ping_beacon(sr=44100):
    def _build(buf, _n):
        _add_celesta(buf, 0.0, 0.22, 84, 0.22, sr=sr)
        _add_celesta(buf, 0.055, 0.26, 91, 0.20, sr=sr)
    return _short_room(_oneshot_render(0.44, sr, _build), sr, rt60=0.28, wet=0.24, seed=1321)


def _core_match_start(sr=44100):
    def _build(buf, _n):
        _add_timpani(buf, 0.0, 36, 0.34, sr=sr)
        _add_timpani(buf, 0.19, 36, 0.42, sr=sr)
        _add_strings(buf, 0.24, 0.72, [48, 55, 60, 64], 0.26, sr=sr)
        _add_felt_piano(buf, 0.25, 0.75, 60, 0.20, sr=sr)
        _add_felt_piano(buf, 0.25, 0.75, 67, 0.18, sr=sr)
    return _short_room(_oneshot_render(1.42, sr, _build), sr, rt60=0.52, wet=0.30, seed=1331)


def _core_victory_fanfare(sr=44100):
    def _build(buf, _n):
        _add_timpani(buf, 0.0, 48, 0.26, sr=sr)
        _add_timpani(buf, 0.36, 48, 0.30, sr=sr)
        _add_strings(buf, 0.0, 1.05, [48, 55, 60, 64, 67], 0.22, sr=sr)
        for st, mn in [(0.0, 72), (0.11, 76), (0.22, 79), (0.34, 84), (0.48, 79), (0.60, 84), (0.74, 88)]:
            _add_felt_piano(buf, st, 0.42, mn, 0.20, sr=sr)
            _add_celesta(buf, st, 0.48, mn, 0.13, sr=sr)
    return _short_room(_oneshot_render(1.68, sr, _build), sr, rt60=0.55, wet=0.30, seed=1341)


# --- Forge, Loot & Mount (8) ---
def _core_forge_hammer_clink(sr=44100):
    dur = 0.46
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1401)
    # Authentic inharmonic steel anvil modes + sharp hammer strike impulse
    impact = _fft_filter(rng.standard_normal(n), sr, hp_hz=1800.0, lp_hz=9600.0) * np.exp(-210.0 * t) * 0.92
    anvil = _modal_ring(dur, 1080.0, [1.0, 2.32, 3.87, 5.61, 7.48], [0.58, 0.36, 0.22, 0.13, 0.07], [6.2, 8.8, 13.0, 19.0, 28.0], sr)
    body = _pitch_sweep_sine(dur, 180.0 + 340.0 * np.exp(-95.0 * t), sr) * np.exp(-42.0 * t) * 0.34
    return _short_room(impact + anvil + body, sr, rt60=0.34, wet=0.26, seed=1402)


def _core_forge_start(sr=44100):
    dur = 0.48
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1411)
    bellows = _swept_bp_noise(dur, sr, 180.0 + 620.0 * np.sin(math.pi * t / dur), 520.0 + 1800.0 * np.sin(math.pi * t / dur), seed=1411)
    bellows *= np.minimum(1.0, t / 0.04) * np.exp(-4.0 * np.maximum(0.0, t - 0.12)) * 0.72
    anvil = _modal_ring(dur, 640.0, [1.0, 2.31, 3.84], [0.34, 0.18, 0.09], [8.5, 13.0, 19.0], sr)
    fire = _fft_filter(rng.standard_normal(n), sr, hp_hz=65.0, lp_hz=420.0) * np.exp(-5.0 * t) * 0.50
    return _short_room(bellows + anvil + fire, sr, rt60=0.30, wet=0.22, seed=1412)


def _core_forge_complete(sr=44100):
    dur = 1.08
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1421)
    anvil = _modal_ring(dur, 1046.5, [1.0, 2.32, 3.85], [0.34, 0.18, 0.08], [6.5, 10.0, 16.0], sr)
    steam = _fft_filter(rng.standard_normal(n), sr, hp_hz=2600.0, lp_hz=8800.0) * np.minimum(1.0, t / 0.025) * np.exp(-7.5 * t) * 0.28
    def _build(buf, _n):
        for idx, mn in enumerate([72, 76, 79, 84, 88]):
            _add_celesta(buf, 0.06 + idx * 0.075, 0.52, mn, 0.18, sr=sr)
            _add_felt_piano(buf, 0.06 + idx * 0.075, 0.52, mn - 12, 0.16, sr=sr)
    return _short_room(anvil + steam + _oneshot_render(dur, sr, _build), sr, rt60=0.45, wet=0.28, seed=1422)


def _core_quick_craft(sr=44100):
    dur = 0.36
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1431)
    tap = _modal_ring(dur, 1280.0, [1.0, 2.34, 3.9], [0.38, 0.20, 0.10], [14.0, 22.0, 32.0], sr)
    spark = _fft_filter(rng.standard_normal(n), sr, hp_hz=3200.0, lp_hz=9000.0) * np.exp(-42.0 * t) * 0.24
    chime = _oneshot_render(dur, sr, lambda b, _n: _add_celesta(b, 0.06, 0.20, 86, 0.18, sr=sr))
    return _short_room(tap + spark + chime, sr, rt60=0.20, wet=0.18, seed=1432)


def _core_chest_open(sr=44100):
    dur = 0.62
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1441)
    latch = _fft_filter(rng.standard_normal(n), sr, hp_hz=900.0, lp_hz=4200.0) * np.exp(-160.0 * t) * 0.55
    wood = _modal_ring(dur, 240.0, [1.0, 2.1, 3.4], [0.28, 0.15, 0.07], [28.0, 42.0, 60.0], sr)
    def _build(buf, _n):
        for idx, mn in enumerate([72, 76, 79, 84]):
            _add_celesta(buf, 0.045 + idx * 0.062, 0.34, mn, 0.18, sr=sr)
    return _short_room(latch + wood + _oneshot_render(dur, sr, _build), sr, rt60=0.28, wet=0.22, seed=1442)


def _core_pickup_loot(sr=44100):
    dur = 0.30
    ring = _modal_ring(dur, 1760.0, [1.0, 1.5, 2.02], [0.34, 0.20, 0.11], [22.0, 28.0, 38.0], sr)
    chime = _oneshot_render(dur, sr, lambda b, _n: _add_celesta(b, 0.045, 0.16, 91, 0.20, sr=sr))
    return _short_room(ring + chime, sr, rt60=0.18, wet=0.18, seed=1451)


def _core_potion_drink(sr=44100):
    dur = 0.44
    n = int(round(dur * sr))
    buf = np.zeros(n, dtype=np.float64)
    # Soft cork pop + 3 bubbly liquid glugs + tiny heal sparkle
    for st, f0, f1, a in [(0.0, 220.0, 580.0, 0.42), (0.065, 280.0, 720.0, 0.48), (0.155, 320.0, 820.0, 0.46), (0.245, 360.0, 920.0, 0.40)]:
        s0 = int(round(st * sr))
        gl = min(n - s0, int(round(0.085 * sr)))
        if gl > 16:
            tg = np.arange(gl) / float(sr)
            fg = f0 + (f1 - f0) * (1.0 - np.exp(-38.0 * tg))
            buf[s0:s0 + gl] += _pitch_sweep_sine(gl / float(sr), fg, sr) * np.minimum(1.0, tg / 0.006) * np.exp(-28.0 * tg) * a
    buf += _oneshot_render(dur, sr, lambda b, _n: _add_celesta(b, 0.22, 0.16, 88, 0.14, sr=sr))
    return _short_room(buf, sr, rt60=0.18, wet=0.14, seed=1461)


def _core_horse_gallop(sr=44100):
    dur = 0.14
    n = int(round(dur * sr))
    rng = np.random.default_rng(1471)
    buf = np.zeros(n, dtype=np.float64)
    for st, pitch, a in [(0.0, 145.0, 0.72), (0.052, 172.0, 0.54)]:
        s0 = int(round(st * sr))
        hl = min(n - s0, int(round(0.08 * sr)))
        if hl > 16:
            th = np.arange(hl) / float(sr)
            thud = _pitch_sweep_sine(hl / float(sr), pitch * 0.42 + pitch * np.exp(-75.0 * th), sr) * np.exp(-44.0 * th)
            grit = _fft_filter(rng.standard_normal(hl), sr, hp_hz=500.0, lp_hz=3200.0) * np.exp(-68.0 * th) * 0.45
            buf[s0:s0 + hl] += (thud + grit) * a
    return buf


# --- Chicken & Mount (6) ---
def _glottal_cluck_syllable(dur, f_arr, sr=44100, formants=((720.0, 180.0, 1.0), (1550.0, 260.0, 0.75), (2750.0, 380.0, 0.35))):
    n = max(16, int(round(dur * sr)))
    t = np.arange(n) / float(sr)
    ph = np.cumsum(math.tau * np.asarray(f_arr, dtype=np.float64) / float(sr))
    # Warm rich glottal-pulse-like sawtooth sum (first 8 harmonics)
    src = sum((1.0 / k) * np.sin(k * ph) for k in range(1, 9))
    vox = _formant_filter(src, sr, formants)
    env = np.minimum(1.0, t / 0.008) * np.exp(-22.0 * np.maximum(0.0, t - dur * 0.25))
    return vox * env


def _hen_syllable(dur, f_arr, sr=44100, rasp=0.55, breath=0.05, seed=0,
                  formants=((1050.0, 260.0, 1.0), (2250.0, 380.0, 0.85), (3450.0, 520.0, 0.42))):
    """Harsh hen-like syllable: bright pulse train + subharmonic rasp + jitter + breath, through beak formants."""
    n = max(16, int(round(dur * sr)))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(seed)
    f = np.asarray(f_arr, dtype=np.float64) * (1.0 + 0.018 * _fft_filter(rng.standard_normal(n), sr, lp_hz=60.0) / 0.12)
    ph = np.cumsum(math.tau * f / float(sr))
    src = sum((1.0 / k ** 0.8) * np.sin(k * ph) for k in range(1, 22))
    src *= 1.0 + rasp * np.sin(0.5 * ph)  # period-doubling "squawk" roughness
    src += breath * _fft_filter(rng.standard_normal(n), sr, hp_hz=900.0, lp_hz=5200.0) * 3.0
    vox = _formant_filter(src, sr, formants)
    env = np.minimum(1.0, t / 0.006) * np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.035))
    return vox * env


def _core_chicken_cluck(sr=44100):
    # R143b: recognisable hen call "buk-buk ba-GAWK!" (0.58s). The old 0.26s soft double-boop was not heard as a chicken.
    dur = 0.58
    n = int(round(dur * sr))
    buf = np.zeros(n, dtype=np.float64)
    parts = [
        # start, len, f0 curve (a->b->c), amp, rasp
        (0.000, 0.060, (430.0, 470.0, 360.0), 0.55, 0.45),   # buk
        (0.105, 0.060, (440.0, 480.0, 370.0), 0.58, 0.45),   # buk
        (0.215, 0.055, (470.0, 540.0, 500.0), 0.62, 0.35),   # ba-
        (0.285, 0.285, (640.0, 860.0, 520.0), 1.00, 0.70),   # GAWK!
    ]
    for i, (st, d, (fa, fb, fc), a, rasp) in enumerate(parts):
        s0 = int(round(st * sr))
        nl = min(n - s0, int(round(d * sr)))
        p = np.linspace(0.0, 1.0, nl)
        f_arr = np.where(p < 0.3, fa + (fb - fa) * (p / 0.3), fb + (fc - fb) * (np.maximum(0.0, p - 0.3) / 0.7) ** 1.3)
        syl = _hen_syllable(nl / float(sr), f_arr, sr, rasp=rasp, seed=1501 + i)
        if i == 3:
            q = np.linspace(0.0, 1.0, nl)
            syl *= 0.55 + 0.45 * np.minimum(1.0, q / 0.12) * np.exp(-1.6 * np.maximum(0.0, q - 0.35))
        buf[s0:s0 + nl] += syl * a
    return _short_room(buf, sr, rt60=0.12, wet=0.08, seed=1501)


def _core_chicken_transform(sr=44100):
    dur = 0.42
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1511)
    poof = _fft_filter(rng.standard_normal(n), sr, hp_hz=260.0, lp_hz=2800.0) * np.minimum(1.0, t / 0.012) * np.exp(-16.0 * t) * 0.65
    buf = poof.copy()
    for st, d, f0, f1, a in [(0.04, 0.11, 280.0, 560.0, 0.72), (0.16, 0.14, 520.0, 340.0, 0.68)]:
        s0 = int(round(st * sr))
        nl = min(n - s0, int(round(d * sr)))
        f_arr = np.linspace(f0, f1, nl)
        buf[s0:s0 + nl] += _glottal_cluck_syllable(nl / float(sr), f_arr, sr) * a
    buf += _oneshot_render(dur, sr, lambda b, _n: _add_celesta(b, 0.02, 0.24, 84, 0.14, sr=sr))
    return _short_room(buf, sr, rt60=0.22, wet=0.16, seed=1512)


def _core_chicken_revive(sr=44100):
    dur = 0.66
    n = int(round(dur * sr))
    buf = _core_wing_flap(sr)
    if buf.size < n:
        buf = np.pad(buf, (0, n - buf.size)) * 0.55
    else:
        buf = buf[:n] * 0.55
    def _build(b, _n):
        for idx, mn in enumerate([69, 73, 76, 81]):
            _add_celesta(b, 0.04 + idx * 0.07, 0.36, mn, 0.18, sr=sr)
            _add_felt_piano(b, 0.04 + idx * 0.07, 0.36, mn - 12, 0.14, sr=sr)
    return _short_room(buf + _oneshot_render(dur, sr, _build), sr, rt60=0.32, wet=0.24, seed=1521)


def _core_chicken_flutter_dash(sr=44100):
    dur = 0.28
    n = int(round(dur * sr))
    t = np.arange(n) / float(sr)
    rng = np.random.default_rng(1531)
    flutter = (0.5 + 0.5 * np.sin(math.tau * 18.0 * t)) * np.minimum(1.0, t / 0.015) * np.exp(-6.5 * t)
    wind = _fft_filter(rng.standard_normal(n), sr, hp_hz=450.0, lp_hz=3600.0) * flutter * 0.85
    chirp = np.zeros(n)
    cl = int(round(0.09 * sr))
    chirp[:cl] = _glottal_cluck_syllable(cl / float(sr), np.linspace(380.0, 620.0, cl), sr) * 0.42
    return wind + chirp


def _core_chicken_customize(sr=44100):
    dur = 0.38
    n = int(round(dur * sr))
    buf = np.zeros(n, dtype=np.float64)
    cl = int(round(0.08 * sr))
    buf[:cl] = _glottal_cluck_syllable(cl / float(sr), np.linspace(410.0, 590.0, cl), sr) * 0.38
    def _build(b, _n):
        for idx, mn in enumerate([76, 83, 88]):
            _add_celesta(b, 0.04 + idx * 0.052, 0.20, mn, 0.16, sr=sr)
    return _short_room(buf + _oneshot_render(dur, sr, _build), sr, rt60=0.20, wet=0.18, seed=1541)


def _core_horse_summon(sr=44100):
    dur = 0.62
    def _build(b, _n):
        _add_strings(b, 0.0, 0.36, [55, 62, 67], 0.20, sr=sr)
        for idx, mn in enumerate([62, 67, 71, 74]):
            _add_ocarina_flute(b, idx * 0.055, 0.20, mn, 0.16, sr=sr)
    buf = _oneshot_render(dur, sr, _build)
    hoof = _core_horse_gallop(sr)
    buf[:hoof.size] += hoof * 0.50
    return _short_room(buf, sr, rt60=0.28, wet=0.22, seed=1551)


# --- Upgraded Seamless 44.1 kHz Core Ambient Loops (2) ---
def _core_ambient_meadow_wind(sr=44100):
    dur = 6.0
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(202601)
    w = rng.standard_normal(n)
    lo = _fft_filter(w, sr, hp_hz=45.0, lp_hz=340.0, order=2, is_loop=True)
    mid = _fft_filter(w, sr, hp_hz=280.0, lp_hz=1250.0, order=2, is_loop=True)
    hi = _fft_filter(w, sr, hp_hz=1400.0, lp_hz=4200.0, order=2, is_loop=True)
    sw1 = 0.58 + 0.30 * np.sin(math.tau * 1.0 * t / dur) + 0.12 * np.sin(math.tau * 2.0 * t / dur + 1.1)
    sw2 = 0.55 + 0.45 * np.sin(math.tau * 2.0 * t / dur + 2.3)
    return lo * sw1 * 0.72 + mid * sw2 * 0.38 + hi * (sw1 * sw2) * 0.14


def _core_ambient_forge_fire(sr=44100):
    dur = 4.0
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    rng = np.random.default_rng(202602)
    w = rng.standard_normal(n)
    rumble = _fft_filter(w, sr, hp_hz=38.0, lp_hz=280.0, order=2, is_loop=True)
    flame = _fft_filter(rng.standard_normal(n), sr, hp_hz=220.0, lp_hz=1100.0, order=2, is_loop=True)
    flicker = 0.72 + 0.18 * np.sin(math.tau * 3.0 * t / dur) + 0.10 * np.sin(math.tau * 5.0 * t / dur + 0.9)
    imp = (rng.random(n) < 0.00055).astype(np.float64) * rng.uniform(0.35, 1.0, n)
    crackle = _fft_filter(imp, sr, hp_hz=2000.0, lp_hz=7600.0, order=2, is_loop=True) * 4.5
    hum = (0.14 * np.sin(math.tau * 55.0 * t) + 0.07 * np.sin(math.tau * 110.0 * t)) * flicker
    return (rumble * 0.95 + flame * 0.48 + hum) * flicker + crackle * 0.32


CORE_FOLEY_UPGRADES = {
    "bow_shoot.wav": _core_bow_shoot,
    "hunter_longshot_twang.wav": _core_hunter_longshot_twang,
    "power_shot.wav": _core_power_shot,
    "sniper_shot.wav": _core_sniper_shot,
    "axe_swing.wav": _core_axe_swing,
    "warrior_melee_cleave.wav": _core_warrior_melee_cleave,
    "fireball_cast.wav": _core_fireball_cast,
    "fireball_explode.wav": _core_fireball_explode,
    "warrior_slam_shield.wav": _core_warrior_slam_shield,
    "mage_soar_gust.wav": _core_mage_soar_gust,
    "hit_marker.wav": _core_hit_marker,
    "crit_hit.wav": _core_crit_hit,
    "armor_break.wav": _core_armor_break,
    "rune_shield.wav": _core_rune_shield,
    "disenchant.wav": _core_disenchant,
    "ability_dash.wav": _core_ability_dash,
    "kill_streak.wav": _core_kill_streak,
    "footstep_grass.wav": _core_footstep_grass,
    "footstep_stone.wav": _core_footstep_stone,
    "indoor_wood_step.wav": _core_indoor_wood_step,
    "footstep_water.wav": _core_footstep_water,
    "snow_crunch_step.wav": _core_snow_crunch_step,
    "desert_sand_step.wav": _core_desert_sand_step,
    "jump_pad.wav": _core_jump_pad,
    "wing_flap.wav": _core_wing_flap,
    "ui_click.wav": _core_ui_click,
    "countdown_tick.wav": _core_countdown_tick,
    "ping_beacon.wav": _core_ping_beacon,
    "match_start.wav": _core_match_start,
    "victory_fanfare.wav": _core_victory_fanfare,
    "forge_hammer_clink.wav": _core_forge_hammer_clink,
    "forge_start.wav": _core_forge_start,
    "forge_complete.wav": _core_forge_complete,
    "quick_craft.wav": _core_quick_craft,
    "chest_open.wav": _core_chest_open,
    "pickup_loot.wav": _core_pickup_loot,
    "potion_drink.wav": _core_potion_drink,
    "horse_gallop.wav": _core_horse_gallop,
    "chicken_cluck.wav": _core_chicken_cluck,
    "chicken_transform.wav": _core_chicken_transform,
    "chicken_revive.wav": _core_chicken_revive,
    "chicken_flutter_dash.wav": _core_chicken_flutter_dash,
    "chicken_customize.wav": _core_chicken_customize,
    "horse_summon.wav": _core_horse_summon,
    "ambient_meadow_wind.wav": _core_ambient_meadow_wind,
    "ambient_forge_fire.wav": _core_ambient_forge_fire,
}


def run_core_foley_upgrades():
    """Synthesize and save all 44 upgraded core gameplay SFX + 2 ambient loops at 44.1 kHz."""
    for fname, fn in CORE_FOLEY_UPGRADES.items():
        save_wav(fname, fn(SR), sr=SR)
    return list(CORE_FOLEY_UPGRADES.keys())


def run_bgm_upgrades():
    """Synthesize and master all 7 Studio Ghibli BGMs as True Stereo 44.1 kHz seamless loops."""
    specs = [
        ("bgm_ghibli_menu.wav", gen_bgm_ghibli_menu, 11.5, 27.0, 0.56),
        ("bgm_ghibli_meadow.wav", gen_bgm_ghibli_meadow, 11.5, 27.0, 0.58),
        ("bgm_ghibli_battle.wav", gen_bgm_ghibli_battle, 12.0, 29.0, 0.60),
        ("bgm_ghibli_victory.wav", gen_bgm_ghibli_victory, 11.5, 28.0, 0.58),
        ("bgm_ghibli_boss.wav", gen_bgm_ghibli_boss, 13.0, 31.0, 0.62),
        ("bgm_ghibli_twilight_forest.wav", gen_bgm_ghibli_twilight_forest, 12.5, 32.0, 0.62),
        ("bgm_ghibli_desert_autumn.wav", gen_bgm_ghibli_desert_autumn, 11.5, 28.0, 0.58),
    ]
    out_names = []
    for bgm_name, bgm_fn, sp_ms, h_ms, wd in specs:
        bl, br = spatialize_orchestral_stereo(bgm_fn(), sr=BGM_SR, spread_ms=sp_ms, hall_ms=h_ms, width=wd)
        save_wav_stereo(bgm_name, bl, br, sr=BGM_SR, target_rms_db=-15.0)
        out_names.append(bgm_name)
    return out_names


def _resample_fft_1d(arr, old_sr, new_sr, is_loop=False):
    """Bandlimited FFT/sinc upsampling/resampling (circular for loops, zero-padded for one-shots)."""
    x = np.asarray(arr, dtype=np.float64)
    n_old = x.size
    if n_old == 0 or int(old_sr) == int(new_sr):
        return x.copy()
    n_new = max(1, int(round(n_old * float(new_sr) / float(old_sr))))
    if is_loop:
        X = np.fft.rfft(x, n=n_old)
        Y = np.zeros(n_new // 2 + 1, dtype=np.complex128)
        m = min(X.size, Y.size)
        Y[:m] = X[:m]
        if n_old % 2 == 0 and m == X.size and n_new > n_old:
            Y[m - 1] *= 0.5
        return np.fft.irfft(Y, n=n_new) * (float(n_new) / float(n_old))
    pad = min(2048, max(256, n_old // 2))
    xp = np.pad(x, (pad, pad), mode="constant")
    np_old = xp.size
    np_new = max(1, int(round(np_old * float(new_sr) / float(old_sr))))
    X = np.fft.rfft(xp, n=np_old)
    Y = np.zeros(np_new // 2 + 1, dtype=np.complex128)
    m = min(X.size, Y.size)
    Y[:m] = X[:m]
    if np_old % 2 == 0 and m == X.size and np_new > np_old:
        Y[m - 1] *= 0.5
    yp = np.fft.irfft(Y, n=np_new) * (float(np_new) / float(np_old))
    pad_new = int(round(pad * float(new_sr) / float(old_sr)))
    return yp[pad_new:pad_new + n_new]


def upgrade_remaining_wavs_to_44k(skip_names=None):
    """Resample every remaining <44.1 kHz WAV to 44.1 kHz via FFT/sinc & gently master RMS outliers."""
    skip = set(skip_names or ())
    resampled_cnt = 0
    remastered_cnt = 0
    for fname in sorted(os.listdir(OUT_DIR)):
        if not fname.endswith(".wav") or fname in skip:
            continue
        path = os.path.join(OUT_DIR, fname)
        with wave.open(path, "rb") as wf:
            ch = wf.getnchannels()
            sw = wf.getsampwidth()
            sr = wf.getframerate()
            nf = wf.getnframes()
            raw = wf.readframes(nf)
        if sw != 2 or nf == 0:
            continue
        data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
        channels = [data[c::ch] for c in range(ch)]
        is_loop = _is_loop_file(fname)
        rms = float(np.sqrt(np.mean(data * data)))
        rms_db = 20.0 * math.log10(rms) if rms > 1e-12 else -120.0
        dc_off = max(abs(float(np.mean(c))) for c in channels)

        if sr != 44100:
            channels = [_resample_fft_1d(c, sr, 44100, is_loop=is_loop) for c in channels]
            target_db = -15.5 if is_loop else -13.5
            if ch == 2:
                save_wav_stereo(fname, channels[0], channels[1], sr=44100, target_rms_db=target_db)
            else:
                save_wav(fname, channels[0], sr=44100, target_rms_db=target_db)
            resampled_cnt += 1
        elif rms_db < -17.5 or rms_db > -10.5 or dc_off > 0.01:
            target_db = -15.5 if is_loop else -13.5
            if ch == 2:
                save_wav_stereo(fname, channels[0], channels[1], sr=44100, target_rms_db=target_db)
            else:
                save_wav(fname, channels[0], sr=44100, target_rms_db=target_db)
            remastered_cnt += 1
    return resampled_cnt, remastered_cnt


def gen_bush_rustle_meadow(dur=0.36, sr=BGM_SR):
    n = int(dur * sr)
    rng = np.random.default_rng(8701)
    t = np.linspace(0.0, dur, n, endpoint=False)
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.35 * (0.72 + 0.28 * np.sin(2.0 * np.pi * 11.5 * t))
    raw = rng.normal(0.0, 1.0, n)
    lp_hi = _one_pole_lp(raw, min(0.95, 2.0 * np.pi * 3800.0 / sr))
    lp_lo = _one_pole_lp(raw, min(0.95, 2.0 * np.pi * 780.0 / sr))
    bp = lp_hi - lp_lo
    shimmer = 0.08 * np.sin(2.0 * np.pi * 1420.0 * t) * np.exp(-t * 14.0)
    return np.clip((bp * 0.62 + shimmer) * env, -0.95, 0.95)


def gen_snow_holly_crunch(dur=0.32, sr=BGM_SR):
    n = int(dur * sr)
    rng = np.random.default_rng(8702)
    t = np.linspace(0.0, dur, n, endpoint=False)
    env = (np.exp(-t * 9.5) * 0.85 + 0.32 * np.exp(-((t - 0.11) / 0.045) ** 2))
    raw = rng.normal(0.0, 1.0, n)
    crisp = _one_pole_lp(raw, min(0.95, 2.0 * np.pi * 5400.0 / sr)) - _one_pole_lp(raw, min(0.95, 2.0 * np.pi * 1400.0 / sr))
    frost_bell = 0.12 * np.sin(2.0 * np.pi * 2480.0 * t) * np.exp(-t * 16.0)
    return np.clip((crisp * 0.68 + frost_bell) * env, -0.95, 0.95)


def gen_viaduct_stone_echo(dur=0.72, sr=BGM_SR):
    n = int(dur * sr)
    t = np.linspace(0.0, dur, n, endpoint=False)
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 0.85 * np.exp(-t * 2.6)
    tone = (
        0.48 * np.sin(2.0 * np.pi * 164.81 * t)
        + 0.30 * np.sin(2.0 * np.pi * 246.94 * t)
        + 0.18 * np.sin(2.0 * np.pi * 329.63 * t)
        + 0.10 * np.sin(2.0 * np.pi * 493.88 * t) * np.exp(-t * 4.2)
    )
    return np.clip(tone * env * 0.85, -0.95, 0.95)


def gen_bridge_plank_step(dur=0.22, sr=BGM_SR):
    n = int(dur * sr)
    rng = np.random.default_rng(8704)
    t = np.linspace(0.0, dur, n, endpoint=False)
    env = np.exp(-t * 22.0)
    wood_thump = (
        0.55 * np.sin(2.0 * np.pi * (145.0 - 40.0 * t / dur) * t)
        + 0.32 * np.sin(2.0 * np.pi * 298.0 * t) * np.exp(-t * 28.0)
        + 0.18 * np.sin(2.0 * np.pi * 540.0 * t) * np.exp(-t * 36.0)
    )
    grain = _one_pole_lp(rng.normal(0.0, 1.0, n), min(0.95, 2.0 * np.pi * 1600.0 / sr)) * 0.25 * np.exp(-t * 30.0)
    return np.clip((wood_thump + grain) * env, -0.95, 0.95)


def gen_relic_vault_chime(dur=0.88, sr=BGM_SR):
    n = int(dur * sr)
    t = np.linspace(0.0, dur, n, endpoint=False)
    out = np.zeros(n, dtype=np.float64)
    notes = [(0.00, 587.33), (0.11, 739.99), (0.22, 880.00), (0.34, 1174.66)]
    for t0, freq in notes:
        mask = t >= t0
        dt = t[mask] - t0
        env = (1.0 - np.exp(-dt * 90.0)) * np.exp(-dt * 5.2)
        out[mask] += (0.52 * np.sin(2.0 * np.pi * freq * dt) + 0.22 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 7.5)) * env
    return np.clip(out * 0.72, -0.95, 0.95)


# =============================================================================
# Round 93 — True Stereo 44.1 kHz Seamless Ambient Upgrade (8 Beds) + 5 Gamepad UI SFX (345 / 345)
# =============================================================================
R93_STEREO_AMBIENT_BEDS = [
    ("ambient_meadow_wind.wav", 18.0, 0.56),
    ("ambient_twilight_night.wav", 22.0, 0.60),
    ("ambient_ocean_waves.wav", 26.0, 0.64),
    ("ambient_spirit_forest.wav", 24.0, 0.62),
    ("ambient_autumn_rustle.wav", 20.0, 0.58),
    ("storm_wind_howl.wav", 19.0, 0.60),
    ("final_circle_tension.wav", 15.0, 0.52),
    ("glider_wind_loop.wav", 17.0, 0.58),
]


def upgrade_ambient_bed_to_true_stereo(filename, shift_ms=20.0, width=0.58):
    """Upgrade a seamless 44.1 kHz ambient loop WAV to True Stereo 2-ch PCM with circular phase-safe widening & mono bass (<180 Hz)."""
    path = os.path.join(OUT_DIR, filename)
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype="<i2").astype(np.float64) / 32767.0
    if nch == 2:
        mono = 0.5 * (raw[0::2] + raw[1::2])
    else:
        mono = raw
    n = len(mono)
    if n < 64:
        return False

    # FFT split: keep bass (<180 Hz) centered mono for rock-solid phase, decorrelate mids/highs circularly (zero loop seam!)
    spec = np.fft.rfft(mono)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    bass_mask = 1.0 / (1.0 + (freqs / 180.0) ** 4)
    high_mask = 1.0 - bass_mask
    low_sig = np.fft.irfft(spec * bass_mask, n=n)
    hi_sig = np.fft.irfft(spec * high_mask, n=n)

    # Circular Haas + all-pass-like circular shift + gentle 1-cycle stereo breeze sway (exact integer period -> 0 seam click!)
    d1 = max(1, int(round(sr * (shift_ms / 1000.0))))
    d2 = max(2, int(round(sr * ((shift_ms * 1.63) / 1000.0))))
    side_base = 0.52 * (np.roll(hi_sig, d1) - np.roll(hi_sig, -d2))
    t_cyc = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False)
    pan_lfo = 0.14 * np.sin(t_cyc) + 0.06 * np.cos(2.0 * t_cyc)
    left = low_sig + hi_sig * (1.0 + pan_lfo) + width * side_base
    right = low_sig + hi_sig * (1.0 - pan_lfo) - width * side_base
    save_wav_stereo(filename, left, right, sr=sr)
    return True


def gen_gamepad_connected_chime(dur=0.58, sr=BGM_SR):
    """Warm Studio Ghibli harp & celesta major-9th chime when a controller connects."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    notes = [(0.00, 523.25), (0.065, 659.25), (0.13, 783.99), (0.195, 1174.66)]
    for onset, freq in notes:
        mask = t >= onset
        dt = t[mask] - onset
        env = (1.0 - np.exp(-dt * 120.0)) * np.exp(-dt * 6.8)
        out[mask] += (0.52 * np.sin(2.0 * np.pi * freq * dt) + 0.24 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 10.0)) * env
    return np.clip(out * 0.72, -0.95, 0.95)


def gen_gamepad_focus_tick(dur=0.075, sr=BGM_SR):
    """Crisp soft Ghibli wooden marimba tick for controller UI focus movement."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    env = (1.0 - np.exp(-t * 320.0)) * np.exp(-t * 48.0)
    tone = 0.65 * np.sin(2.0 * np.pi * 680.0 * t) + 0.25 * np.sin(2.0 * np.pi * 1360.0 * t) * np.exp(-t * 65.0)
    return np.clip(tone * env * 0.62, -0.95, 0.95)


def gen_gamepad_tab_swoosh(dur=0.22, sr=BGM_SR):
    """Airy silk page-turn breeze + warm brass fifth for LB/RB controller tab switching."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9303)
    noise = rng.normal(0.0, 1.0, len(t))
    # Smooth band-shaped air puff via moving difference + lowpass
    air = np.convolve(noise, np.hanning(31) / np.sum(np.hanning(31)), mode="same")
    air_env = np.sin(np.pi * (t / dur)) ** 1.4
    chime_env = (1.0 - np.exp(-t * 95.0)) * np.exp(-t * 14.0)
    chime = 0.40 * np.sin(2.0 * np.pi * (587.33 + 140.0 * (t / dur)) * t) + 0.22 * np.sin(2.0 * np.pi * 880.0 * t)
    return np.clip((air * air_env * 0.34 + chime * chime_env * 0.56), -0.95, 0.95)


def gen_gamepad_confirm_click(dur=0.14, sr=BGM_SR):
    """Warm tactile wooden latch + bright celesta ping for controller A confirm."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    click_env = (1.0 - np.exp(-t * 400.0)) * np.exp(-t * 32.0)
    tone = 0.56 * np.sin(2.0 * np.pi * 784.0 * t) + 0.34 * np.sin(2.0 * np.pi * 1174.66 * t) * np.exp(-t * 18.0)
    return np.clip(tone * click_env * 0.70, -0.95, 0.95)


def gen_gamepad_back_whoosh(dur=0.16, sr=BGM_SR):
    """Gentle descending parchment flutter for controller B back/close."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    env = (1.0 - np.exp(-t * 140.0)) * np.exp(-t * 20.0)
    f_sweep = 620.0 - 230.0 * (t / dur)
    phase = 2.0 * np.pi * np.cumsum(f_sweep) / sr
    tone = 0.58 * np.sin(phase) + 0.20 * np.sin(phase * 1.5) * np.exp(-t * 24.0)
    return np.clip(tone * env * 0.64, -0.95, 0.95)


# =============================================================================
# Round 94 — Complete World Stereo Ambience (+8 More Beds -> 16/16!) + 5 Highlight/Spectator/Chest WAVs (350 / 350!)
# =============================================================================
R94_STEREO_AMBIENT_BEDS = [
    ("ambient_forge_fire.wav", 16.0, 0.54),
    ("ambient_arcane_hum.wav", 21.0, 0.60),
    ("volcanic_rumble_ambience.wav", 24.0, 0.52),
    ("tavern_hearth_ambience.wav", 18.0, 0.56),
    ("alpine_pine_breeze.wav", 22.0, 0.60),
    ("desert_oasis_harp.wav", 25.0, 0.62),
    ("cozy_meadow_birds.wav", 20.0, 0.64),
    ("campfire_stew_simmer.wav", 15.0, 0.52),
]


def gen_timeline_highlight_chime(dur=0.52, sr=BGM_SR):
    """Sparkling celesta highlight arpeggio when displaying the Match Combat Timeline."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 659.25), (0.055, 783.99), (0.11, 987.77), (0.165, 1318.51)]:
        mask = t >= onset
        dt = t[mask] - onset
        env = (1.0 - np.exp(-dt * 140.0)) * np.exp(-dt * 7.8)
        out[mask] += (0.50 * np.sin(2.0 * np.pi * freq * dt) + 0.25 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 11.0)) * env
    return np.clip(out * 0.70, -0.95, 0.95)


def gen_spectator_cam_toggle(dur=0.24, sr=BGM_SR):
    """Silky Ghibli breeze-lens swoosh when toggling Follow <-> Free Tactical Drone Cam."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9402)
    air = np.convolve(rng.normal(0.0, 1.0, len(t)), np.hanning(27) / np.sum(np.hanning(27)), mode="same")
    air_env = np.sin(np.pi * (t / dur)) ** 1.3
    f_sw = 440.0 + 340.0 * (t / dur)
    ph = 2.0 * np.pi * np.cumsum(f_sw) / sr
    bell = np.sin(ph) * (1.0 - np.exp(-t * 110.0)) * np.exp(-t * 13.0)
    return np.clip(air * air_env * 0.34 + bell * 0.54, -0.95, 0.95)


def gen_spectator_target_switch(dur=0.11, sr=BGM_SR):
    """Crisp soft brass spyglass tick when cycling spectator targets."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    env = (1.0 - np.exp(-t * 280.0)) * np.exp(-t * 36.0)
    tone = 0.60 * np.sin(2.0 * np.pi * 840.0 * t) + 0.30 * np.sin(2.0 * np.pi * 1260.0 * t) * np.exp(-t * 48.0)
    return np.clip(tone * env * 0.64, -0.95, 0.95)


def gen_chest_royal_creak(dur=0.44, sr=BGM_SR):
    """Rich oak lid creak + brass latch unclick + treasure glint when opening standard/gold chests."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    # Initial brass latch snap
    latch = np.sin(2.0 * np.pi * 1120.0 * t) * (1.0 - np.exp(-t * 450.0)) * np.exp(-t * 55.0) * 0.45
    # Warm timber lid creak sweep
    creak_mask = (t >= 0.04) & (t <= 0.30)
    tc = t[creak_mask] - 0.04
    creak_f = 190.0 + 95.0 * np.sin(tc * 22.0) + 120.0 * (tc / 0.26)
    creak_ph = 2.0 * np.pi * np.cumsum(creak_f) / sr
    out = latch.copy()
    out[creak_mask] += (0.42 * np.sin(creak_ph) + 0.20 * np.sin(creak_ph * 2.1)) * np.sin(np.pi * tc / 0.26)
    # Warm golden sparkle chime tail
    sp_mask = t >= 0.16
    ts = t[sp_mask] - 0.16
    out[sp_mask] += (0.46 * np.sin(2.0 * np.pi * 1046.5 * ts) + 0.28 * np.sin(2.0 * np.pi * 1567.98 * ts)) * (1.0 - np.exp(-ts * 120.0)) * np.exp(-ts * 9.5)
    return np.clip(out * 0.72, -0.95, 0.95)


def gen_timeline_mvp_fanfare(dur=0.76, sr=BGM_SR):
    """Uplifting Studio Ghibli harp & brass mini-fanfare for peak Match Timeline highlights."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 523.25), (0.08, 659.25), (0.16, 783.99), (0.24, 1046.50), (0.34, 1318.51)]:
        mask = t >= onset
        dt = t[mask] - onset
        env = (1.0 - np.exp(-dt * 110.0)) * np.exp(-dt * 5.2)
        out[mask] += (0.46 * np.sin(2.0 * np.pi * freq * dt) + 0.22 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 8.0)) * env
    return np.clip(out * 0.74, -0.95, 0.95)


# =============================================================================
# Round 95 — 100% True-Stereo World Loops (Final 5/5 -> 29/29!) + 5 Practice/Bell/Forest WAVs (355 / 355!)
# =============================================================================
R95_STEREO_FINAL_LOOPS = [
    ("alpine_wind_gust.wav", 23.0, 0.62),
    ("desert_wind_whisper.wav", 26.0, 0.60),
    ("zipline_pulley_loop.wav", 14.0, 0.48),
    ("wind_chime_pavilion.wav", 20.0, 0.64),
    ("mill_wheel_oak_creak.wav", 17.0, 0.54),
]


def gen_practice_dps_milestone(dur=0.62, sr=BGM_SR):
    """Radiant Studio Ghibli celesta & harp triumph chime when hitting 500 / 1000 / 2000 DPS."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 587.33), (0.055, 880.00), (0.11, 1174.66), (0.175, 1479.98), (0.24, 1760.00)]:
        mask = t >= onset
        dt = t[mask] - onset
        env = (1.0 - np.exp(-dt * 150.0)) * np.exp(-dt * 6.5)
        out[mask] += (
            0.50 * np.sin(2.0 * np.pi * freq * dt)
            + 0.26 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 10.5)
            + 0.12 * np.sin(2.0 * np.pi * freq * 3.0 * dt) * np.exp(-dt * 16.0)
        ) * env
    return np.clip(out * 0.72, -0.95, 0.95)


def gen_practice_dps_reset(dur=0.22, sr=BGM_SR):
    """Crisp wooden slate wipe + soft two-note chime when resetting the Practice DPS Meter."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 783.99), (0.065, 523.25)]:
        mask = t >= onset
        dt = t[mask] - onset
        env = (1.0 - np.exp(-dt * 220.0)) * np.exp(-dt * 24.0)
        out[mask] += (0.58 * np.sin(2.0 * np.pi * freq * dt) + 0.24 * np.sin(2.0 * np.pi * freq * 2.0 * dt)) * env
    return np.clip(out * 0.68, -0.95, 0.95)


def gen_bell_tower_toll(dur=1.65, sr=BGM_SR):
    """Resonant European cast-bronze campanile bell toll with warm harmonic shimmer."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    att = 1.0 - np.exp(-t * 240.0)
    # Classic cast bronze bell strike-note + hum + prime + tierce + fifth + nominal partials
    base = 261.63  # C4 campanile strike
    bell = (
        0.24 * np.sin(2.0 * np.pi * (base * 0.50) * t) * np.exp(-1.5 * t)
        + 0.36 * np.sin(2.0 * np.pi * (base * 1.00) * t) * np.exp(-2.1 * t)
        + 0.22 * np.sin(2.0 * np.pi * (base * 1.19) * t) * np.exp(-2.8 * t)
        + 0.16 * np.sin(2.0 * np.pi * (base * 1.50) * t) * np.exp(-3.4 * t)
        + 0.18 * np.sin(2.0 * np.pi * (base * 2.00) * t) * np.exp(-4.2 * t)
        + 0.08 * np.sin(2.0 * np.pi * (base * 2.76) * t) * np.exp(-6.5 * t)
    )
    clapper = np.sin(2.0 * np.pi * 1180.0 * t) * np.exp(-55.0 * t) * 0.30
    fade = np.where(t > dur - 0.20, np.clip((dur - t) / 0.20, 0.0, 1.0), 1.0)
    return np.clip((bell + clapper) * att * fade * 0.78, -0.95, 0.95)


def gen_birch_leaf_whisper(dur=0.68, sr=BGM_SR):
    """Gentle papery silver-birch foliage rustle + bright wood-flute harmonic sigh."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9504)
    wn = rng.normal(0.0, 1.0, len(t))
    leaf = _one_pole_lp(wn, 0.42) - _one_pole_lp(wn, 0.14)
    env = (np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.35) * (0.78 + 0.22 * np.sin(2.0 * np.pi * 5.2 * t))
    flute = (0.14 * np.sin(2.0 * np.pi * 880.0 * t) + 0.09 * np.sin(2.0 * np.pi * 1318.51 * t)) * env
    return np.clip((leaf * env * 0.56 + flute) * 0.78, -0.95, 0.95)


def gen_autumn_maple_breeze(dur=0.74, sr=BGM_SR):
    """Warm crisp amber maple-leaf swirl + golden pentatonic wind-chime shimmer."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9505)
    wn = rng.normal(0.0, 1.0, len(t))
    swirl = _one_pole_lp(wn, 0.32) - _one_pole_lp(wn, 0.09)
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.25
    chime = np.zeros_like(t)
    for onset, freq in [(0.08, 739.99), (0.20, 987.77), (0.34, 1174.66)]:
        mask = t >= onset
        dt = t[mask] - onset
        chime[mask] += np.sin(2.0 * np.pi * freq * dt) * (1.0 - np.exp(-dt * 120.0)) * np.exp(-dt * 8.5) * 0.18
    return np.clip((swirl * env * 0.52 + chime) * 0.80, -0.95, 0.95)


# =============================================================================
# Round 96 — Realm Modifiers & Village Architecture Audio (+5 WAVs -> 360 / 360 Studio Milestone!)
# =============================================================================
def gen_modifier_select_chime(dur=0.28, sr=BGM_SR):
    """Crisp Studio Ghibli crystal-harp triad ping when picking a Realm Match Modifier."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 659.25), (0.045, 880.00), (0.095, 1318.51)]:
        mask = t >= onset
        dt = t[mask] - onset
        env = (1.0 - np.exp(-dt * 180.0)) * np.exp(-dt * 14.0)
        out[mask] += (0.56 * np.sin(2.0 * np.pi * freq * dt) + 0.24 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 18.0)) * env
    return np.clip(out * 0.72, -0.95, 0.95)


def gen_modifier_match_activate(dur=0.82, sr=BGM_SR):
    """Grand Studio Ghibli horn-and-celesta blessing chord when launching with a custom Realm Modifier."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 392.00), (0.06, 493.88), (0.12, 587.33), (0.19, 783.99), (0.28, 1174.66)]:
        mask = t >= onset
        dt = t[mask] - onset
        env = (1.0 - np.exp(-dt * 110.0)) * np.exp(-dt * 4.4)
        out[mask] += (
            0.46 * np.sin(2.0 * np.pi * freq * dt)
            + 0.24 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 7.5)
            + 0.12 * np.sin(2.0 * np.pi * freq * 3.0 * dt) * np.exp(-dt * 12.0)
        ) * env
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.72, -0.95, 0.95)


def gen_sky_leap_whoosh(dur=0.44, sr=BGM_SR):
    """Buoyant airy upward gust + sparkling wind-chime lift for Low-Gravity Sky-Leap jumps."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9603)
    wn = rng.normal(0.0, 1.0, len(t))
    air = _one_pole_lp(wn, 0.36) - _one_pole_lp(wn, 0.08)
    air_env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.15
    f_sw = 340.0 + 620.0 * (t / dur) ** 0.85
    ph = 2.0 * np.pi * np.cumsum(f_sw) / sr
    whistle = np.sin(ph) * (1.0 - np.exp(-t * 95.0)) * np.exp(-t * 7.2) * 0.34
    return np.clip((air * air_env * 0.56 + whistle) * 0.82, -0.95, 0.95)


def gen_smithy_anvil_hammer(dur=0.58, sr=BGM_SR):
    """Warm blacksmith double hammer ring on cast-iron anvil with sparkling overtones."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, base_f, amp in [(0.01, 1046.5, 0.44), (0.18, 1174.66, 0.52)]:
        mask = t >= onset
        dt = t[mask] - onset
        att = 1.0 - np.exp(-dt * 420.0)
        ring = (
            0.46 * np.sin(2.0 * np.pi * base_f * dt) * np.exp(-7.5 * dt)
            + 0.28 * np.sin(2.0 * np.pi * (base_f * 2.12) * dt) * np.exp(-11.0 * dt)
            + 0.16 * np.sin(2.0 * np.pi * (base_f * 3.44) * dt) * np.exp(-17.0 * dt)
            + 0.10 * np.sin(2.0 * np.pi * (base_f * 0.50) * dt) * np.exp(-26.0 * dt)
        )
        out[mask] += ring * att * amp
    return np.clip(out * 0.82, -0.95, 0.95)


def gen_windmill_sail_creak(dur=0.78, sr=BGM_SR):
    """Rustic wooden windmill beam creak + gentle valley canvas sail flutter."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9605)
    wn = rng.normal(0.0, 1.0, len(t))
    canvas = (_one_pole_lp(wn, 0.28) - _one_pole_lp(wn, 0.06)) * (np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.3) * 0.44
    f_crk = 165.0 + 55.0 * np.sin(2.0 * np.pi * 3.2 * t) - 35.0 * (t / dur)
    ph = 2.0 * np.pi * np.cumsum(f_crk) / sr
    wood = (0.36 * np.sin(ph) + 0.16 * np.sin(ph * 2.04)) * (np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.6)
    return np.clip((canvas + wood) * 0.78, -0.95, 0.95)


# =============================================================================
# Round 97 — Nemesis/King-Slayer & Core Interactables Audio (+5 WAVs -> 365 / 365 Studio Milestone!)
# =============================================================================
def gen_nemesis_marked_sting(dur=0.56, sr=BGM_SR):
    """Dramatic warm low cello fifth + bronze bell sting when a Nemesis Rival is marked."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    att = 1.0 - np.exp(-t * 90.0)
    env = att * np.exp(-t * 4.6)
    cello = (
        0.48 * np.sin(2.0 * np.pi * 146.83 * t)
        + 0.28 * np.sin(2.0 * np.pi * 220.00 * t)
        + 0.16 * np.sin(2.0 * np.pi * 293.66 * t)
        + 0.10 * np.sin(2.0 * np.pi * 440.00 * t) * np.exp(-t * 8.0)
    ) * env
    # Tense brass-bell accent at 0.08s
    m = t >= 0.08
    dt = t[m] - 0.08
    cello[m] += (0.34 * np.sin(2.0 * np.pi * 587.33 * dt) + 0.18 * np.sin(2.0 * np.pi * 622.25 * dt)) * (1.0 - np.exp(-dt * 240.0)) * np.exp(-dt * 11.0)
    return np.clip(cello * 0.78, -0.95, 0.95)


def gen_nemesis_avenged_chime(dur=0.72, sr=BGM_SR):
    """Triumphant Studio Ghibli harp & golden bell revenge arpeggio when avenging a Nemesis."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 440.00), (0.06, 554.37), (0.12, 659.25), (0.19, 880.00), (0.27, 1318.51)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 140.0)) * np.exp(-dt * 5.6)
        out[m] += (0.50 * np.sin(2.0 * np.pi * freq * dt) + 0.26 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 9.5)) * env
    return np.clip(out * 0.74, -0.95, 0.95)


def gen_king_slayer_fanfare(dur=0.92, sr=BGM_SR):
    """Regal brass & royal bell cadence when dethroning the Kill Leader."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq, dec in [(0.00, 392.00, 5.2), (0.11, 523.25, 4.8), (0.22, 659.25, 4.2), (0.34, 783.99, 3.4), (0.34, 1046.50, 3.8)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 120.0)) * np.exp(-dt * dec)
        out[m] += (0.44 * np.sin(2.0 * np.pi * freq * dt) + 0.22 * np.sin(2.0 * np.pi * freq * 2.0 * dt) + 0.10 * np.sin(2.0 * np.pi * freq * 3.0 * dt) * np.exp(-dt * 9.0)) * env
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.72, -0.95, 0.95)


def gen_elixir_flask_clink(dur=0.24, sr=BGM_SR):
    """Crisp crystalline emerald glass flask clink & cork pop."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    att = 1.0 - np.exp(-t * 480.0)
    clink = (
        0.52 * np.sin(2.0 * np.pi * 2240.0 * t) * np.exp(-26.0 * t)
        + 0.34 * np.sin(2.0 * np.pi * 3480.0 * t) * np.exp(-34.0 * t)
        + 0.18 * np.sin(2.0 * np.pi * 5120.0 * t) * np.exp(-46.0 * t)
    ) * att
    # Subtle cork pop at 0.055s
    m = t >= 0.055
    dt = t[m] - 0.055
    f_pop = 240.0 + 380.0 * np.exp(-dt * 60.0)
    clink[m] += np.sin(2.0 * np.pi * np.cumsum(f_pop) / sr) * np.exp(-dt * 42.0) * 0.34
    return np.clip(clink * 0.78, -0.95, 0.95)


def gen_relic_coffer_unseal(dur=0.68, sr=BGM_SR):
    """Radiant crystal-gold harmonic unseal when opening Golden Relic or Mythic Dragon Chests."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 587.33), (0.05, 880.00), (0.11, 1174.66), (0.18, 1760.00), (0.25, 2349.32)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 160.0)) * np.exp(-dt * 6.2)
        out[m] += (0.48 * np.sin(2.0 * np.pi * freq * dt) + 0.24 * np.sin(2.0 * np.pi * (freq * 1.5) * dt) * np.exp(-dt * 11.0)) * env
    return np.clip(out * 0.72, -0.95, 0.95)


# =============================================================================
# Round 98 — Outpost, Campfire, Waystone & Sanctuary Audio (+5 WAVs -> 370 / 370 Studio Milestone!)
# =============================================================================
def gen_campfire_warmth_buff(dur=0.72, sr=BGM_SR):
    """Cozy hearth ember swell + warm Ghibli acoustic harp/celesta chord for Hearth Warmth."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9801)
    wn = rng.normal(0.0, 1.0, len(t))
    ember = (_one_pole_lp(wn, 0.22) - _one_pole_lp(wn, 0.04)) * np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) * 0.20
    out = ember.copy()
    for onset, freq in [(0.00, 329.63), (0.055, 440.00), (0.11, 554.37), (0.175, 659.25), (0.24, 880.00)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 120.0)) * np.exp(-dt * 4.8)
        out[m] += (0.48 * np.sin(2.0 * np.pi * freq * dt) + 0.22 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 9.0)) * env
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.76, -0.95, 0.95)


def gen_campfire_stoke_crackle(dur=0.64, sr=BGM_SR):
    """Lively hardwood log toss + Calcifer flame flare whoosh & crisp pine ember pops."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9802)
    wn = rng.normal(0.0, 1.0, len(t))
    whoosh = (_one_pole_lp(wn, 0.26) - _one_pole_lp(wn, 0.035)) * (1.0 - np.exp(-t * 36.0)) * np.exp(-t * 4.2) * 0.62
    out = whoosh.copy()
    # Hardwood thump + warm hearth fifth lift
    out += (0.36 * np.sin(2.0 * np.pi * 155.0 * t) * np.exp(-t * 24.0) + 0.22 * np.sin(2.0 * np.pi * 523.25 * t) * np.exp(-t * 6.5))
    # 7 crisp pine ember crackle pops
    for pop_t, f_pop, amp in [(0.06, 2100.0, 0.34), (0.11, 2850.0, 0.28), (0.17, 1780.0, 0.32), (0.23, 3300.0, 0.26), (0.30, 2450.0, 0.24), (0.38, 3100.0, 0.20), (0.46, 2200.0, 0.18)]:
        m = t >= pop_t
        dt = t[m] - pop_t
        out[m] += np.sin(2.0 * np.pi * f_pop * dt) * np.exp(-dt * 95.0) * amp
    fade = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_waystone_phase_whoosh(dur=0.62, sr=BGM_SR):
    """Shimmering lavender-aqua arcane waystone phase glide with ascending harmonic trail."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9803)
    wn = rng.normal(0.0, 1.0, len(t))
    air = (_one_pole_lp(wn, 0.34) - _one_pole_lp(wn, 0.06)) * (np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.1) * 0.44
    f_sw = 290.0 + 740.0 * (t / dur) ** 0.75
    ph = 2.0 * np.pi * np.cumsum(f_sw) / sr
    glide = (0.40 * np.sin(ph) + 0.22 * np.sin(ph * 1.5)) * (1.0 - np.exp(-t * 70.0)) * np.exp(-t * 4.5)
    chime = np.zeros_like(t)
    for onset, freq in [(0.05, 880.0), (0.13, 1318.51), (0.21, 1760.0)]:
        m = t >= onset
        dt = t[m] - onset
        chime[m] += np.sin(2.0 * np.pi * freq * dt) * (1.0 - np.exp(-dt * 180.0)) * np.exp(-dt * 7.5) * 0.24
    fade = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    return np.clip((air + glide + chime) * fade * 0.80, -0.95, 0.95)


def gen_mana_barrel_crystal_burst(dur=0.58, sr=BGM_SR):
    """Crystalline aqua mana shatter + resonant overcharge surge chime."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9804)
    wn = rng.normal(0.0, 1.0, len(t))
    shatter = (_one_pole_lp(wn, 0.50) - _one_pole_lp(wn, 0.14)) * np.exp(-t * 16.0) * 0.42
    thump_f = 62.0 + 145.0 * np.exp(-t * 28.0)
    thump = np.sin(2.0 * np.pi * np.cumsum(thump_f) / sr) * np.exp(-t * 11.0) * 0.44
    out = shatter + thump
    for onset, freq in [(0.005, 1046.50), (0.04, 1567.98), (0.085, 2093.00), (0.135, 2637.02)]:
        m = t >= onset
        dt = t[m] - onset
        out[m] += (0.36 * np.sin(2.0 * np.pi * freq * dt) + 0.16 * np.sin(2.0 * np.pi * (freq * 1.498) * dt) * np.exp(-dt * 12.0)) * (1.0 - np.exp(-dt * 240.0)) * np.exp(-dt * 8.5)
    fade = np.where(t > dur - 0.07, np.clip((dur - t) / 0.07, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_fountain_sanctuary_chime(dur=0.88, sr=BGM_SR):
    """Serene sunlit crystal fountain water-bell & glass harp cadence."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9805)
    wn = rng.normal(0.0, 1.0, len(t))
    droplets = (_one_pole_lp(wn, 0.30) - _one_pole_lp(wn, 0.09)) * np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) * 0.14
    out = droplets.copy()
    for onset, freq in [(0.00, 659.25), (0.08, 783.99), (0.16, 987.77), (0.25, 1318.51), (0.35, 1567.98)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 130.0)) * np.exp(-dt * 4.2)
        out[m] += (0.44 * np.sin(2.0 * np.pi * freq * dt) + 0.20 * np.sin(2.0 * np.pi * (freq * 2.002) * dt) * np.exp(-dt * 7.5)) * env
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.74, -0.95, 0.95)


# =============================================================================
# Round 99 — Wind Momentum Chain, Realm Events & Ancient Monuments (+5 WAVs -> 375 / 375 Studio Milestone!)
# =============================================================================
def gen_wind_chain_chime(dur=0.58, sr=BGM_SR):
    """Crisp ascending Studio Ghibli flute-and-bell chime with breezy lift for Gale Momentum x1/x2."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9901)
    wn = rng.normal(0.0, 1.0, len(t))
    breeze = (_one_pole_lp(wn, 0.32) - _one_pole_lp(wn, 0.07)) * np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) * 0.26
    out = breeze.copy()
    for onset, freq in [(0.00, 587.33), (0.06, 739.99), (0.12, 880.00), (0.19, 1174.66)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 140.0)) * np.exp(-dt * 6.0)
        out[m] += (0.46 * np.sin(2.0 * np.pi * freq * dt) + 0.20 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 10.0)) * env
    fade = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_gale_chain_max_fanfare(dur=0.92, sr=BGM_SR):
    """Exhilarating Miyazaki sky-wind harp arpeggio & soaring harmonic fanfare for Gale Mastery x3!"""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(9902)
    wn = rng.normal(0.0, 1.0, len(t))
    gust = (_one_pole_lp(wn, 0.36) - _one_pole_lp(wn, 0.06)) * (np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 1.15) * 0.28
    out = gust.copy()
    for onset, freq in [(0.00, 523.25), (0.05, 659.25), (0.10, 783.99), (0.16, 1046.50), (0.22, 1318.51), (0.29, 1567.98)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 150.0)) * np.exp(-dt * 4.2)
        out[m] += (0.44 * np.sin(2.0 * np.pi * freq * dt) + 0.22 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 7.5)) * env
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.76, -0.95, 0.95)


def gen_cursed_vault_unseal_gong(dur=1.05, sr=BGM_SR):
    """Resonant royal golden vault latch release & warm deep bronze ceremonial temple gong."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    att = 1.0 - np.exp(-t * 160.0)
    gong = (
        0.46 * np.sin(2.0 * np.pi * 164.81 * t) * np.exp(-t * 2.6)
        + 0.30 * np.sin(2.0 * np.pi * 246.94 * t) * np.exp(-t * 3.4)
        + 0.20 * np.sin(2.0 * np.pi * 329.63 * t) * np.exp(-t * 4.6)
        + 0.14 * np.sin(2.0 * np.pi * 493.88 * t) * np.exp(-t * 6.5)
    ) * att
    # Golden key-lock shimmer cascade
    for onset, freq in [(0.04, 880.0), (0.11, 1318.51), (0.18, 1760.0)]:
        m = t >= onset
        dt = t[m] - onset
        gong[m] += np.sin(2.0 * np.pi * freq * dt) * (1.0 - np.exp(-dt * 200.0)) * np.exp(-dt * 7.0) * 0.24
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(gong * fade * 0.80, -0.95, 0.95)


def gen_starfall_core_resonance(dur=0.84, sr=BGM_SR):
    """Sparkling crystalline Konpeito starfall meteor chord with glass-bell overtones."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 783.99), (0.045, 1174.66), (0.095, 1567.98), (0.15, 2093.00), (0.21, 2637.02)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 200.0)) * np.exp(-dt * 5.2)
        out[m] += (0.44 * np.sin(2.0 * np.pi * freq * dt) + 0.22 * np.sin(2.0 * np.pi * (freq * 1.498) * dt) * np.exp(-dt * 11.0)) * env
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.74, -0.95, 0.95)


def gen_monument_guardian_chime(dur=0.96, sr=BGM_SR):
    """Serene ancient Laputa stone monument bell & warm pentatonic harmonic hum."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 440.00), (0.10, 587.33), (0.22, 880.00), (0.34, 1174.66)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 95.0)) * np.exp(-dt * 3.6)
        out[m] += (0.42 * np.sin(2.0 * np.pi * freq * dt) + 0.18 * np.sin(2.0 * np.pi * (freq * 2.003) * dt) * np.exp(-dt * 6.8)) * env
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.74, -0.95, 0.95)


def gen_centennial_mastery_fanfare(dur=1.22, sr=BGM_SR):
    """Grand Studio Ghibli orchestral brass + celesta + harp fanfare for Centennial Island Sovereign (Round 100!)."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    # Warm orchestral horn fifth & octave swell
    swell = (1.0 - np.exp(-t * 18.0)) * np.exp(-t * 1.9)
    out += (0.28 * np.sin(2.0 * np.pi * 261.63 * t) + 0.22 * np.sin(2.0 * np.pi * 392.00 * t) + 0.16 * np.sin(2.0 * np.pi * 523.25 * t)) * swell
    # Sparkling ascending Ghibli celesta & harp triumph chord
    for onset, freq in [(0.00, 523.25), (0.06, 659.25), (0.12, 783.99), (0.19, 1046.50), (0.27, 1318.51), (0.36, 1567.98), (0.46, 2093.00)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 160.0)) * np.exp(-dt * 3.4)
        out[m] += (0.36 * np.sin(2.0 * np.pi * freq * dt) + 0.18 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 7.0)) * env
    fade = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_landmark_pilgrimage_chime(dur=0.78, sr=BGM_SR):
    """Sunlit wooden kalimba & crystal wind-chime triad for Island Pilgrimage milestones."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 587.33), (0.075, 739.99), (0.15, 880.00), (0.23, 1174.66)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 180.0)) * np.exp(-dt * 5.2)
        out[m] += (0.44 * np.sin(2.0 * np.pi * freq * dt) + 0.20 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 9.5)) * env
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.76, -0.95, 0.95)


def gen_lighthouse_beacon_horn(dur=1.18, sr=BGM_SR):
    """Warm resonant Koriko seaside brass foghorn with gentle coastal sea shimmer."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10003)
    env = (1.0 - np.exp(-t * 9.0)) * np.exp(-t * 1.8)
    horn = (
        0.48 * np.sin(2.0 * np.pi * 146.83 * t)
        + 0.28 * np.sin(2.0 * np.pi * 220.00 * t)
        + 0.16 * np.sin(2.0 * np.pi * 293.66 * t)
        + 0.09 * np.sin(2.0 * np.pi * 440.00 * t)
    ) * env
    breeze = _one_pole_lp(rng.normal(0.0, 1.0, len(t)), 0.14) * env * 0.12
    fade = np.where(t > dur - 0.18, np.clip((dur - t) / 0.18, 0.0, 1.0), 1.0)
    return np.clip((horn + breeze) * fade * 0.76, -0.95, 0.95)


def gen_clocktower_centennial_toll(dur=1.14, sr=BGM_SR):
    """Deep warm European bronze cathedral clocktower chime (two-tone Westminster toll)."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, base_f in [(0.00, 329.63), (0.34, 261.63)]:
        m = t >= onset
        dt = t[m] - onset
        att = 1.0 - np.exp(-dt * 140.0)
        bell = (
            0.46 * np.sin(2.0 * np.pi * base_f * dt) * np.exp(-dt * 2.5)
            + 0.24 * np.sin(2.0 * np.pi * (base_f * 2.002) * dt) * np.exp(-dt * 4.2)
            + 0.16 * np.sin(2.0 * np.pi * (base_f * 2.996) * dt) * np.exp(-dt * 6.5)
        ) * att
        out[m] += bell
    fade = np.where(t > dur - 0.18, np.clip((dur - t) / 0.18, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_bounty_board_seal_stamp(dur=0.56, sr=BGM_SR):
    """Crisp parchment scroll snap, heavy wax seal stamp thud, and golden bounty coin glint."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10005)
    wn = rng.normal(0.0, 1.0, len(t))
    paper = (_one_pole_lp(wn, 0.55) - _one_pole_lp(wn, 0.18)) * np.exp(-t * 16.0) * 0.28
    thud = np.sin(2.0 * np.pi * (120.0 * np.exp(-t * 12.0) + 52.0) * t) * np.exp(-t * 18.0) * 0.44
    out = paper + thud
    for onset, freq in [(0.11, 1318.51), (0.18, 1760.00)]:
        m = t >= onset
        dt = t[m] - onset
        out[m] += np.sin(2.0 * np.pi * freq * dt) * (1.0 - np.exp(-dt * 220.0)) * np.exp(-dt * 9.0) * 0.34
    fade = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_weapon_flow_warrior_clang(dur=0.66, sr=BGM_SR):
    """Heroic forged damascus battleaxe ring & warm anvil resonance for Warrior Axe Cleave Flow."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    att = 1.0 - np.exp(-t * 280.0)
    ring = (
        0.44 * np.sin(2.0 * np.pi * 493.88 * t) * np.exp(-t * 4.5)
        + 0.30 * np.sin(2.0 * np.pi * 739.99 * t) * np.exp(-t * 6.0)
        + 0.22 * np.sin(2.0 * np.pi * 1108.73 * t) * np.exp(-t * 8.5)
        + 0.18 * np.sin(2.0 * np.pi * 196.00 * t) * np.exp(-t * 9.0)
    ) * att
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(ring * fade * 0.80, -0.95, 0.95)


def gen_weapon_flow_mage_chord(dur=0.76, sr=BGM_SR):
    """Shimmering sapphire astrolabe crystal triad for Mage Arcane Harmony."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 659.25), (0.055, 830.61), (0.11, 987.77), (0.17, 1318.51)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 190.0)) * np.exp(-dt * 5.2)
        out[m] += (0.44 * np.sin(2.0 * np.pi * freq * dt) + 0.20 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 9.0)) * env
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.76, -0.95, 0.95)


def gen_weapon_flow_assassin_ping(dur=0.58, sr=BGM_SR):
    """Razor-crisp starlight brass optic lock ping & harmonic shimmer for Assassin Deadeye Focus."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.00, 1174.66), (0.07, 1760.00), (0.14, 2349.32)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 320.0)) * np.exp(-dt * 7.8)
        out[m] += (0.46 * np.sin(2.0 * np.pi * freq * dt) + 0.16 * np.sin(2.0 * np.pi * freq * 1.5 * dt) * np.exp(-dt * 14.0)) * env
    fade = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.76, -0.95, 0.95)


def gen_weapon_flow_hunter_twang(dur=0.64, sr=BGM_SR):
    """Resonant elven yew bowstring pluck & uplifting emerald gale harmonic for Hunter Windstring Tempo."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10104)
    f_sweep = 220.0 + 110.0 * np.exp(-t * 14.0)
    phase = 2.0 * np.pi * np.cumsum(f_sweep) / sr
    twang = (0.44 * np.sin(phase) + 0.24 * np.sin(2.0 * phase) * np.exp(-t * 7.0)) * (1.0 - np.exp(-t * 240.0)) * np.exp(-t * 4.8)
    breeze = _one_pole_lp(rng.normal(0.0, 1.0, len(t)), 0.30) * np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) * 0.16
    out = twang + breeze
    for onset, freq in [(0.06, 880.0), (0.14, 1174.66)]:
        m = t >= onset
        dt = t[m] - onset
        out[m] += np.sin(2.0 * np.pi * freq * dt) * (1.0 - np.exp(-dt * 200.0)) * np.exp(-dt * 6.5) * 0.24
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_mythic_weapon_unsheathe_ring(dur=0.88, sr=BGM_SR):
    """Ceremonial starforged mythic blade unsheathe shimmer & golden resonance chord."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10105)
    wn = rng.normal(0.0, 1.0, len(t))
    scrape = (_one_pole_lp(wn, 0.72) - _one_pole_lp(wn, 0.26)) * np.exp(-t * 9.5) * 0.22
    out = scrape.copy()
    for onset, freq in [(0.02, 783.99), (0.09, 1046.50), (0.16, 1567.98), (0.24, 2093.00)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 220.0)) * np.exp(-dt * 4.4)
        out[m] += (0.40 * np.sin(2.0 * np.pi * freq * dt) + 0.18 * np.sin(2.0 * np.pi * freq * 1.5 * dt) * np.exp(-dt * 8.0)) * env
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_boss_core_shatter_break(dur=0.92, sr=BGM_SR):
    """Laputa Volucite crystal core shatter + resonant stagger bell & sub-impact."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10201)
    wn = rng.normal(0.0, 1.0, len(t))
    sub = np.sin(2.0 * np.pi * (112.0 * np.exp(-t * 7.5) + 38.0) * t) * np.exp(-t * 5.2) * 0.62
    crackle = (_one_pole_lp(wn, 0.88) - _one_pole_lp(wn, 0.34)) * np.exp(-t * 14.0) * 0.42
    out = sub + crackle
    for onset, freq in [(0.01, 1318.51), (0.04, 1760.00), (0.08, 2093.00), (0.14, 2637.02)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 280.0)) * np.exp(-dt * 5.6)
        out[m] += (0.34 * np.sin(2.0 * np.pi * freq * dt) + 0.14 * np.sin(2.0 * np.pi * freq * 1.498 * dt)) * env
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.82, -0.95, 0.95)


def gen_chicken_clutch_adrenaline(dur=0.68, sr=BGM_SR):
    """Energetic Second-Wind chicken feather whoosh + bright ascending flute-bell motif."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10202)
    wn = rng.normal(0.0, 1.0, len(t))
    whoosh = (_one_pole_lp(wn, 0.55) - _one_pole_lp(wn, 0.16)) * np.exp(-((t - 0.11) / 0.085) ** 2) * 0.36
    out = whoosh.copy()
    for onset, freq in [(0.02, 587.33), (0.12, 783.99), (0.22, 1174.66)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 180.0)) * np.exp(-dt * 6.5)
        out[m] += (0.42 * np.sin(2.0 * np.pi * freq * dt) + 0.16 * np.sin(2.0 * np.pi * freq * 2.0 * dt)) * env
    fade = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_chicken_revive_triumph(dur=0.88, sr=BGM_SR):
    """Triumphant Ghibli harp + warm brass comeback chord on surviving Chicken form."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.0, 523.25), (0.06, 659.25), (0.12, 783.99), (0.18, 1046.50), (0.26, 1318.51)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 200.0)) * np.exp(-dt * 4.2)
        out[m] += (0.34 * np.sin(2.0 * np.pi * freq * dt) + 0.14 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 7.0)) * env
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_trophy_pickup_gleam(dur=0.62, sr=BGM_SR):
    """Crisp royal golden figurine coin-bell gleam sparkle."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.0, 1046.50), (0.07, 1318.51), (0.14, 1567.98), (0.21, 2093.00)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 300.0)) * np.exp(-dt * 6.8)
        out[m] += (0.38 * np.sin(2.0 * np.pi * freq * dt) + 0.16 * np.sin(2.0 * np.pi * freq * 2.0 * dt)) * env
    fade = np.where(t > dur - 0.08, np.clip((dur - t) / 0.08, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_catbus_bell_arrival(dur=0.96, sr=BGM_SR):
    """Warm Japanese countryside brass trolley double-ding + gentle wooden stop chime."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.02, 880.00), (0.26, 1174.66)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 260.0)) * np.exp(-dt * 4.5)
        out[m] += (
            0.46 * np.sin(2.0 * np.pi * freq * dt)
            + 0.22 * np.sin(2.0 * np.pi * freq * 2.01 * dt) * np.exp(-dt * 7.5)
            + 0.10 * np.sin(2.0 * np.pi * freq * 2.98 * dt) * np.exp(-dt * 11.0)
        ) * env
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_forest_stag_bloom_chime(dur=1.08, sr=BGM_SR):
    """Shishigami Forest Stag radiant harp + emerald dewdrop crystalline bloom chord."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.0, 523.25), (0.06, 659.25), (0.12, 783.99), (0.18, 987.77), (0.25, 1318.51), (0.34, 1567.98)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 240.0)) * np.exp(-dt * 3.8)
        out[m] += (0.32 * np.sin(2.0 * np.pi * freq * dt) + 0.14 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 7.0)) * env
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_onsen_steam_soak(dur=0.96, sr=BGM_SR):
    """Warm Yuzu mineral hot-spring gentle steam sigh + soothing bamboo water-drop chimes."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10302)
    wn = rng.normal(0.0, 1.0, len(t))
    steam = (_one_pole_lp(wn, 0.24) - _one_pole_lp(wn, 0.06)) * np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) * 0.42
    out = steam.copy()
    for onset, f0, f1 in [(0.08, 620.0, 960.0), (0.32, 740.0, 1180.0), (0.56, 540.0, 880.0)]:
        m = t >= onset
        dt = t[m] - onset
        f_cur = f0 + (f1 - f0) * np.minimum(1.0, dt / 0.045)
        ph = np.cumsum(2.0 * np.pi * f_cur / float(sr))
        out[m] += 0.30 * np.sin(ph) * np.exp(-dt * 18.0)
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_bakery_hearth_chime(dur=0.84, sr=BGM_SR):
    """Cozy Koriko Bakery brass shop-door jingle + warm wooden hearth crackle."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.02, 1046.50), (0.14, 1318.51), (0.26, 1567.98)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 280.0)) * np.exp(-dt * 5.2)
        out[m] += (0.40 * np.sin(2.0 * np.pi * freq * dt) + 0.18 * np.sin(2.0 * np.pi * freq * 2.02 * dt) * np.exp(-dt * 8.0)) * env
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.78, -0.95, 0.95)


def gen_spirit_bathhouse_gong(dur=1.24, sr=BGM_SR):
    """Spirited Away Aburaya warm bronze temple gateway gong & golden shimmer overtones."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    env = (1.0 - np.exp(-t * 140.0)) * np.exp(-t * 2.4)
    out = (
        0.48 * np.sin(2.0 * np.pi * 220.0 * t)
        + 0.28 * np.sin(2.0 * np.pi * 330.0 * t) * np.exp(-t * 1.4)
        + 0.18 * np.sin(2.0 * np.pi * 554.37 * t) * np.exp(-t * 2.6)
        + 0.12 * np.sin(2.0 * np.pi * 880.0 * t) * np.exp(-t * 4.0)
    ) * env
    fade = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_harbor_bell_gull_chime(dur=0.92, sr=BGM_SR):
    """Bright coastal pier ship-bell double chime over airy sea-breeze shimmer."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10305)
    wn = rng.normal(0.0, 1.0, len(t))
    breeze = (_one_pole_lp(wn, 0.34) - _one_pole_lp(wn, 0.08)) * np.exp(-((t - 0.32) / 0.24) ** 2) * 0.22
    out = breeze.copy()
    for onset, freq in [(0.02, 783.99), (0.24, 1174.66)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 260.0)) * np.exp(-dt * 4.8)
        out[m] += (0.44 * np.sin(2.0 * np.pi * freq * dt) + 0.20 * np.sin(2.0 * np.pi * freq * 2.01 * dt) * np.exp(-dt * 7.5)) * env
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_spirit_express_whistle_chime(dur=1.18, sr=BGM_SR):
    """Spirited Away nostalgic twin-tone brass steam-train whistle + airy steam puff."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10401)
    wn = rng.normal(0.0, 1.0, len(t))
    steam = (_one_pole_lp(wn, 0.34) - _one_pole_lp(wn, 0.08)) * np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) * 0.24
    env = (1.0 - np.exp(-t * 32.0)) * np.exp(-np.maximum(0.0, t - 0.58) * 3.8)
    vib = 1.0 + 0.004 * np.sin(2.0 * np.pi * 5.2 * t)
    w1 = 0.44 * np.sin(2.0 * np.pi * 587.33 * vib * t) + 0.16 * np.sin(2.0 * np.pi * 1174.66 * t)
    w2 = 0.38 * np.sin(2.0 * np.pi * 739.99 * vib * t) + 0.12 * np.sin(2.0 * np.pi * 1479.98 * t)
    out = (w1 + w2) * env * 0.72 + steam
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_seaplane_prop_hum_chime(dur=0.96, sr=BGM_SR):
    """Porco Rosso warm wooden seaplane propeller thrum + bright sunlit Adriatic chime."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10402)
    wn = rng.normal(0.0, 1.0, len(t))
    prop_env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0))
    prop_mod = 0.65 + 0.35 * np.sin(2.0 * np.pi * 18.0 * t)
    hum = (_one_pole_lp(wn, 0.18) * 0.36 + 0.24 * np.sin(2.0 * np.pi * 110.0 * t)) * prop_mod * prop_env
    chime = np.zeros_like(t)
    for onset, freq in [(0.12, 880.00), (0.28, 1108.73)]:
        m = t >= onset
        dt = t[m] - onset
        chime[m] += 0.32 * np.sin(2.0 * np.pi * freq * dt) * (1.0 - np.exp(-dt * 220.0)) * np.exp(-dt * 5.0)
    out = hum + chime
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_antique_clockwork_chime(dur=1.08, sr=BGM_SR):
    """Whisper of the Heart Chikyu-ya mechanical escapement ticks + Baron music-box arpeggio."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for tk in (0.04, 0.18):
        m = t >= tk
        dt = t[m] - tk
        out[m] += 0.30 * np.sin(2.0 * np.pi * 1850.0 * dt) * np.exp(-dt * 65.0)
    for onset, freq in [(0.24, 659.25), (0.36, 783.99), (0.48, 987.77), (0.60, 1318.51)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 300.0)) * np.exp(-dt * 4.8)
        out[m] += (0.38 * np.sin(2.0 * np.pi * freq * dt) + 0.18 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 9.0)) * env
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_greenhouse_herb_rustle(dur=0.86, sr=BGM_SR):
    """Warm botanical herb-leaf rustle + delicate sunlit glass-house sparkle."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10404)
    wn = rng.normal(0.0, 1.0, len(t))
    rustle = (_one_pole_lp(wn, 0.56) - _one_pole_lp(wn, 0.16)) * np.exp(-((t - 0.28) / 0.22) ** 2) * 0.40
    out = rustle.copy()
    for onset, freq in [(0.10, 1046.50), (0.22, 1318.51), (0.34, 1567.98)]:
        m = t >= onset
        dt = t[m] - onset
        out[m] += 0.28 * np.sin(2.0 * np.pi * freq * dt) * (1.0 - np.exp(-dt * 240.0)) * np.exp(-dt * 6.5)
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_tidal_pearl_unlock(dur=1.04, sr=BGM_SR):
    """Crystalline aquamarine sea-pearl unlock chord + sparkling ocean chime."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.0, 587.33), (0.06, 739.99), (0.12, 880.00), (0.18, 1174.66), (0.26, 1760.00)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 280.0)) * np.exp(-dt * 4.0)
        out[m] += (0.34 * np.sin(2.0 * np.pi * freq * dt) + 0.16 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 7.5)) * env
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_bamboo_moon_flute_chime(dur=1.16, sr=BGM_SR):
    """Kaguya Bamboo Grove breathy shakuhachi flute fifth + lunar silver chime."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10501)
    wn = rng.normal(0.0, 1.0, len(t))
    breath = (_one_pole_lp(wn, 0.36) - _one_pole_lp(wn, 0.10)) * np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) * 0.16
    out = breath.copy()
    for onset, freq in [(0.04, 587.33), (0.28, 880.00), (0.52, 1174.66)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 26.0)) * np.exp(-dt * 3.2)
        vib = 1.0 + 0.005 * np.sin(2.0 * np.pi * 4.8 * dt)
        out[m] += (0.40 * np.sin(2.0 * np.pi * freq * vib * dt) + 0.14 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 6.0)) * env
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_starlight_balloon_burner(dur=1.04, sr=BGM_SR):
    """Warm hot-air balloon linen flame roar puff + gentle celestial starlight chime."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10502)
    wn = rng.normal(0.0, 1.0, len(t))
    roar = _one_pole_lp(wn, 0.18) * np.exp(-((t - 0.30) / 0.24) ** 2) * 0.56
    out = roar.copy()
    for onset, freq in [(0.34, 1318.51), (0.46, 1567.98), (0.58, 2093.00)]:
        m = t >= onset
        dt = t[m] - onset
        out[m] += 0.28 * np.sin(2.0 * np.pi * freq * dt) * (1.0 - np.exp(-dt * 260.0)) * np.exp(-dt * 5.6)
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_marsh_house_musicbox(dur=1.22, sr=BGM_SR):
    """When Marnie Was There tender celesta music-box lakeside waltz arpeggio."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.02, 659.25), (0.20, 783.99), (0.38, 1046.50), (0.56, 987.77), (0.74, 1318.51)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 340.0)) * np.exp(-dt * 4.4)
        out[m] += (0.38 * np.sin(2.0 * np.pi * freq * dt) + 0.18 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 9.0)) * env
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_paper_plane_updraft_chime(dur=0.88, sr=BGM_SR):
    """The Wind Rises crisp meadow updraft whoosh + bright origami wind-vane bell."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(10504)
    wn = rng.normal(0.0, 1.0, len(t))
    whoosh = (_one_pole_lp(wn, 0.52) - _one_pole_lp(wn, 0.12)) * np.exp(-((t - 0.24) / 0.18) ** 2) * 0.44
    out = whoosh.copy()
    for onset, freq in [(0.08, 783.99), (0.18, 1046.50), (0.28, 1567.98)]:
        m = t >= onset
        dt = t[m] - onset
        out[m] += 0.32 * np.sin(2.0 * np.pi * freq * dt) * (1.0 - np.exp(-dt * 240.0)) * np.exp(-dt * 5.8)
    fade = np.where(t > dur - 0.10, np.clip((dur - t) / 0.10, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_frost_crystal_resonance(dur=1.10, sr=BGM_SR):
    """Frostpeak glacier crystalline ice-harp chord + shimmering sub-zero chime."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for onset, freq in [(0.0, 880.00), (0.06, 1108.73), (0.12, 1318.51), (0.18, 1760.00), (0.26, 2217.46)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 320.0)) * np.exp(-dt * 4.2)
        out[m] += (0.34 * np.sin(2.0 * np.pi * freq * dt) + 0.16 * np.sin(2.0 * np.pi * freq * 1.5 * dt) * np.exp(-dt * 8.0)) * env
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_magma_colossus_hearth_roar(dur=1.24, sr=BGM_SR):
    """Deep volcanic Calcifer Magma Colossus rumble roar + molten brass overtone."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(20261061)
    freq = 76.0 - 24.0 * (t / dur) + 6.0 * np.sin(2.0 * np.pi * 5.2 * t)
    ph = np.cumsum(2.0 * np.pi * freq / sr)
    roar = (0.48 * np.sin(ph) + 0.28 * np.sin(2.0 * ph) + 0.16 * np.sin(3.0 * ph)) * (1.0 - np.exp(-t * 28.0)) * np.exp(-t * 1.9)
    crackle = _one_pole_lp(rng.uniform(-1.0, 1.0, size=len(t)), 0.14) * np.exp(-t * 2.4) * 0.42
    out = np.tanh((roar + crackle) * 1.25)
    fade = np.where(t > dur - 0.18, np.clip((dur - t) / 0.18, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.84, -0.95, 0.95)


def gen_caldera_forge_bellows_flare(dur=1.08, sr=BGM_SR):
    """Warm Calcifer hearth bellows air-flare + bright golden anvil harmonic ring."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(20261062)
    wn = rng.uniform(-1.0, 1.0, size=len(t))
    flare = (_one_pole_lp(wn, 0.22) - _one_pole_lp(wn, 0.05)) * (1.0 - np.exp(-t * 24.0)) * np.exp(-t * 3.1) * 0.72
    out = flare.copy()
    for onset, freq in [(0.04, 587.33), (0.14, 880.00), (0.24, 1174.66)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 280.0)) * np.exp(-dt * 5.2)
        out[m] += (0.34 * np.sin(2.0 * np.pi * freq * dt) + 0.14 * np.sin(2.0 * np.pi * freq * 2.42 * dt) * np.exp(-dt * 11.0)) * env
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(np.tanh(out * 1.10) * fade * 0.82, -0.95, 0.95)


def gen_basalt_geyser_steam_whoosh(dur=0.92, sr=BGM_SR):
    """Pressurized basalt thermal geyser steam plume + upward air-lift chime."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(20261063)
    wn = rng.uniform(-1.0, 1.0, size=len(t))
    steam = (_one_pole_lp(wn, 0.42) - _one_pole_lp(wn, 0.08)) * (1.0 - np.exp(-t * 36.0)) * np.exp(-t * 2.9) * 0.76
    wf = 240.0 + 620.0 * (1.0 - np.exp(-t * 5.5))
    wph = np.cumsum(2.0 * np.pi * wf / sr)
    lift = np.sin(wph) * (1.0 - np.exp(-t * 40.0)) * np.exp(-t * 4.0) * 0.28
    out = np.tanh((steam + lift) * 1.12)
    fade = np.where(t > dur - 0.12, np.clip((dur - t) / 0.12, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.82, -0.95, 0.95)


def gen_mirage_oasis_harp_chime(dur=1.18, sr=BGM_SR):
    """Sunfire Mirage Oasis shimmering golden desert harp arpeggio + water sparkle."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    # Warm exotic Phrygian/Lydian oasis harp run (D5 -> F#5 -> A5 -> C#6 -> D6 -> A6)
    for idx, freq in enumerate([587.33, 739.99, 880.00, 1108.73, 1174.66, 1760.00]):
        onset = idx * 0.068
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 240.0)) * np.exp(-dt * (3.6 + 0.25 * idx))
        out[m] += (0.36 * np.sin(2.0 * np.pi * freq * dt) + 0.14 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 7.5)) * env
    fade = np.where(t > dur - 0.16, np.clip((dur - t) / 0.16, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_oasis_desert_oud_breeze(dur=1.14, sr=BGM_SR):
    """Warm plucked desert oud resonance chord + sunlit oasis breeze hush."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(20261065)
    out = np.zeros_like(t)
    for onset, freq in [(0.0, 293.66), (0.09, 369.99), (0.18, 440.00), (0.28, 587.33)]:
        m = t >= onset
        dt = t[m] - onset
        env = (1.0 - np.exp(-dt * 210.0)) * np.exp(-dt * 4.4)
        out[m] += (0.34 * np.sin(2.0 * np.pi * freq * dt) + 0.18 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 6.5) + 0.08 * np.sin(2.0 * np.pi * freq * 3.0 * dt) * np.exp(-dt * 12.0)) * env
    breeze = _one_pole_lp(rng.uniform(-1.0, 1.0, size=len(t)), 0.16) * np.sin(np.pi * (t / dur)) * 0.14
    out += breeze
    fade = np.where(t > dur - 0.15, np.clip((dur - t) / 0.15, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.80, -0.95, 0.95)


def gen_frost_wyrm_aurora_roar(dur=1.28, sr=BGM_SR):
    """Crystalline Frostpeak Glacier Wyrm roar + shimmering aurora harmonic bells."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(20261071)
    freq = 112.0 - 34.0 * (t / dur) + 8.0 * np.sin(2.0 * np.pi * 6.5 * t)
    ph = np.cumsum(2.0 * np.pi * freq / sr)
    roar = (0.44 * np.sin(ph) + 0.24 * np.sin(2.0 * ph)) * (1.0 - np.exp(-t * 24.0)) * np.exp(-t * 1.9)
    frost = (_one_pole_lp(rng.uniform(-1.0, 1.0, size=len(t)), 0.45) - _one_pole_lp(rng.uniform(-1.0, 1.0, size=len(t)), 0.12)) * np.exp(-t * 2.2) * 0.28
    out = roar + frost
    for onset, bfreq in [(0.08, 1046.50), (0.20, 1318.51), (0.34, 1567.98)]:
        m = t >= onset
        dt = t[m] - onset
        out[m] += 0.22 * np.sin(2.0 * np.pi * bfreq * dt) * (1.0 - np.exp(-dt * 240.0)) * np.exp(-dt * 4.2)
    fade = np.where(t > dur - 0.18, np.clip((dur - t) / 0.18, 0.0, 1.0), 1.0)
    return np.clip(np.tanh(out * 1.16) * fade * 0.84, -0.95, 0.95)


def gen_sun_sphinx_solar_gong(dur=1.36, sr=BGM_SR):
    """Majestic Dune Sphinx Sun-Guardian golden temple gong + desert brass fifth."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    for freq, amp, dec in [(146.83, 0.44, 1.8), (220.00, 0.30, 2.2), (329.63, 0.22, 2.8), (587.33, 0.18, 3.8), (880.00, 0.12, 5.2)]:
        out += amp * np.sin(2.0 * np.pi * freq * t) * (1.0 - np.exp(-t * 180.0)) * np.exp(-t * dec)
    fade = np.where(t > dur - 0.20, np.clip((dur - t) / 0.20, 0.0, 1.0), 1.0)
    return np.clip(np.tanh(out * 1.12) * fade * 0.84, -0.95, 0.95)


def gen_laputa_citadel_aether_hum(dur=1.32, sr=BGM_SR):
    """Ethereal Laputa Volucite levitation crystal choir chord + soft high-altitude breeze."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    out = np.zeros_like(t)
    env = (1.0 - np.exp(-t * 7.0)) * np.exp(-t * 1.6)
    for freq, amp in [(261.63, 0.26), (392.00, 0.24), (523.25, 0.22), (659.25, 0.18), (987.77, 0.14)]:
        vib = 1.0 + 0.004 * np.sin(2.0 * np.pi * 4.5 * t)
        out += amp * np.sin(2.0 * np.pi * freq * vib * t) * env
    fade = np.where(t > dur - 0.22, np.clip((dur - t) / 0.22, 0.0, 1.0), 1.0)
    return np.clip(out * fade * 0.82, -0.95, 0.95)


def gen_sky_airship_horn_distant(dur=1.22, sr=BGM_SR):
    """Warm Miyazaki brass dirigible sky-horn fifth + subtle propeller thrum."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    env = (1.0 - np.exp(-t * 12.0)) * np.where(t < 0.78, 1.0, np.exp(-(t - 0.78) * 5.2))
    out = (0.38 * np.sin(2.0 * np.pi * 196.00 * t) + 0.24 * np.sin(2.0 * np.pi * 293.66 * t) + 0.16 * np.sin(2.0 * np.pi * 392.00 * t)) * env
    out += 0.10 * np.sin(2.0 * np.pi * 64.0 * t) * (0.5 + 0.5 * np.sin(2.0 * np.pi * 16.0 * t)) * env
    fade = np.where(t > dur - 0.18, np.clip((dur - t) / 0.18, 0.0, 1.0), 1.0)
    return np.clip(np.tanh(out * 1.08) * fade * 0.80, -0.95, 0.95)


def gen_sky_glider_ring_chord(dur=0.98, sr=BGM_SR):
    """Soaring Studio Ghibli Lydian wind-ring arpeggio + crisp aerial slipstream swoosh."""
    t = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(20261075)
    out = (_one_pole_lp(rng.uniform(-1.0, 1.0, size=len(t)), 0.36) - _one_pole_lp(rng.uniform(-1.0, 1.0, size=len(t)), 0.09)) * np.sin(np.pi * (t / dur)) * 0.36
    for idx, freq in enumerate([523.25, 659.25, 739.99, 987.77, 1318.51]):
        onset = idx * 0.055
        m = t >= onset
        dt = t[m] - onset
        out[m] += (0.32 * np.sin(2.0 * np.pi * freq * dt) + 0.14 * np.sin(2.0 * np.pi * freq * 2.0 * dt) * np.exp(-dt * 8.0)) * (1.0 - np.exp(-dt * 260.0)) * np.exp(-dt * 4.2)
    fade = np.where(t > dur - 0.14, np.clip((dur - t) / 0.14, 0.0, 1.0), 1.0)
    return np.clip(np.tanh(out * 1.06) * fade * 0.82, -0.95, 0.95)


if __name__ == "__main__":
    import sys
    if "--r107-only" in sys.argv:
        save_wav("frost_wyrm_aurora_roar.wav", gen_frost_wyrm_aurora_roar(1.28, BGM_SR), sr=BGM_SR)
        save_wav("sun_sphinx_solar_gong.wav", gen_sun_sphinx_solar_gong(1.36, BGM_SR), sr=BGM_SR)
        save_wav("laputa_citadel_aether_hum.wav", gen_laputa_citadel_aether_hum(1.32, BGM_SR), sr=BGM_SR)
        save_wav("sky_airship_horn_distant.wav", gen_sky_airship_horn_distant(1.22, BGM_SR), sr=BGM_SR)
        save_wav("sky_glider_ring_chord.wav", gen_sky_glider_ring_chord(0.98, BGM_SR), sr=BGM_SR)
        print(f"Round 107 Audio Complete: Generated 5 WAVs (415 / 415 AUDIO STUDIO MILESTONE!) in {OUT_DIR}")
    elif "--r106-only" in sys.argv:
        save_wav("magma_colossus_hearth_roar.wav", gen_magma_colossus_hearth_roar(1.24, BGM_SR), sr=BGM_SR)
        save_wav("caldera_forge_bellows_flare.wav", gen_caldera_forge_bellows_flare(1.08, BGM_SR), sr=BGM_SR)
        save_wav("basalt_geyser_steam_whoosh.wav", gen_basalt_geyser_steam_whoosh(0.92, BGM_SR), sr=BGM_SR)
        save_wav("mirage_oasis_harp_chime.wav", gen_mirage_oasis_harp_chime(1.18, BGM_SR), sr=BGM_SR)
        save_wav("oasis_desert_oud_breeze.wav", gen_oasis_desert_oud_breeze(1.14, BGM_SR), sr=BGM_SR)
        print(f"Round 106 Audio Complete: Generated 5 WAVs (410 / 410 AUDIO STUDIO MILESTONE!) in {OUT_DIR}")
    elif "--r105-only" in sys.argv:
        save_wav("bamboo_moon_flute_chime.wav", gen_bamboo_moon_flute_chime(1.16, BGM_SR), sr=BGM_SR)
        save_wav("starlight_balloon_burner.wav", gen_starlight_balloon_burner(1.04, BGM_SR), sr=BGM_SR)
        save_wav("marsh_house_musicbox.wav", gen_marsh_house_musicbox(1.22, BGM_SR), sr=BGM_SR)
        save_wav("paper_plane_updraft_chime.wav", gen_paper_plane_updraft_chime(0.88, BGM_SR), sr=BGM_SR)
        save_wav("frost_crystal_resonance.wav", gen_frost_crystal_resonance(1.10, BGM_SR), sr=BGM_SR)
        print(f"Round 105 Audio Complete: Generated 5 WAVs (405 / 405 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r104-only" in sys.argv:
        save_wav("spirit_express_whistle_chime.wav", gen_spirit_express_whistle_chime(1.18, BGM_SR), sr=BGM_SR)
        save_wav("seaplane_prop_hum_chime.wav", gen_seaplane_prop_hum_chime(0.96, BGM_SR), sr=BGM_SR)
        save_wav("antique_clockwork_chime.wav", gen_antique_clockwork_chime(1.08, BGM_SR), sr=BGM_SR)
        save_wav("greenhouse_herb_rustle.wav", gen_greenhouse_herb_rustle(0.86, BGM_SR), sr=BGM_SR)
        save_wav("tidal_pearl_unlock.wav", gen_tidal_pearl_unlock(1.04, BGM_SR), sr=BGM_SR)
        print(f"Round 104 Audio Complete: Generated 5 WAVs (400 / 400 AUDIO STUDIO MILESTONE!) in {OUT_DIR}")
    elif "--r103-only" in sys.argv:
        save_wav("forest_stag_bloom_chime.wav", gen_forest_stag_bloom_chime(1.08, BGM_SR), sr=BGM_SR)
        save_wav("onsen_steam_soak.wav", gen_onsen_steam_soak(0.96, BGM_SR), sr=BGM_SR)
        save_wav("bakery_hearth_chime.wav", gen_bakery_hearth_chime(0.84, BGM_SR), sr=BGM_SR)
        save_wav("spirit_bathhouse_gong.wav", gen_spirit_bathhouse_gong(1.24, BGM_SR), sr=BGM_SR)
        save_wav("harbor_bell_gull_chime.wav", gen_harbor_bell_gull_chime(0.92, BGM_SR), sr=BGM_SR)
        print(f"Round 103 Audio Complete: Generated 5 WAVs (395 / 395 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r102-only" in sys.argv:
        save_wav("boss_core_shatter_break.wav", gen_boss_core_shatter_break(0.92, BGM_SR), sr=BGM_SR)
        save_wav("chicken_clutch_adrenaline.wav", gen_chicken_clutch_adrenaline(0.68, BGM_SR), sr=BGM_SR)
        save_wav("chicken_revive_triumph.wav", gen_chicken_revive_triumph(0.88, BGM_SR), sr=BGM_SR)
        save_wav("trophy_pickup_gleam.wav", gen_trophy_pickup_gleam(0.62, BGM_SR), sr=BGM_SR)
        save_wav("catbus_bell_arrival.wav", gen_catbus_bell_arrival(0.96, BGM_SR), sr=BGM_SR)
        print(f"Round 102 Audio Complete: Generated 5 WAVs (390 / 390 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r101-only" in sys.argv:
        save_wav("weapon_flow_warrior_clang.wav", gen_weapon_flow_warrior_clang(0.66, BGM_SR), sr=BGM_SR)
        save_wav("weapon_flow_mage_chord.wav", gen_weapon_flow_mage_chord(0.76, BGM_SR), sr=BGM_SR)
        save_wav("weapon_flow_assassin_ping.wav", gen_weapon_flow_assassin_ping(0.58, BGM_SR), sr=BGM_SR)
        save_wav("weapon_flow_hunter_twang.wav", gen_weapon_flow_hunter_twang(0.64, BGM_SR), sr=BGM_SR)
        save_wav("mythic_weapon_unsheathe_ring.wav", gen_mythic_weapon_unsheathe_ring(0.88, BGM_SR), sr=BGM_SR)
        print(f"Round 101 Audio Complete: Generated 5 WAVs (385 / 385 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r100-only" in sys.argv:
        save_wav("centennial_mastery_fanfare.wav", gen_centennial_mastery_fanfare(1.22, BGM_SR), sr=BGM_SR)
        save_wav("landmark_pilgrimage_chime.wav", gen_landmark_pilgrimage_chime(0.78, BGM_SR), sr=BGM_SR)
        save_wav("lighthouse_beacon_horn.wav", gen_lighthouse_beacon_horn(1.18, BGM_SR), sr=BGM_SR)
        save_wav("clocktower_centennial_toll.wav", gen_clocktower_centennial_toll(1.14, BGM_SR), sr=BGM_SR)
        save_wav("bounty_board_seal_stamp.wav", gen_bounty_board_seal_stamp(0.56, BGM_SR), sr=BGM_SR)
        print(f"Round 100 Audio Complete: Generated 5 WAVs (380 / 380 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r99-only" in sys.argv:
        save_wav("wind_chain_chime.wav", gen_wind_chain_chime(0.58, BGM_SR), sr=BGM_SR)
        save_wav("gale_chain_max_fanfare.wav", gen_gale_chain_max_fanfare(0.92, BGM_SR), sr=BGM_SR)
        save_wav("cursed_vault_unseal_gong.wav", gen_cursed_vault_unseal_gong(1.05, BGM_SR), sr=BGM_SR)
        save_wav("starfall_core_resonance.wav", gen_starfall_core_resonance(0.84, BGM_SR), sr=BGM_SR)
        save_wav("monument_guardian_chime.wav", gen_monument_guardian_chime(0.96, BGM_SR), sr=BGM_SR)
        print(f"Round 99 Audio Complete: Generated 5 WAVs (375 / 375 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r98-only" in sys.argv:
        save_wav("campfire_warmth_buff.wav", gen_campfire_warmth_buff(0.72, BGM_SR), sr=BGM_SR)
        save_wav("campfire_stoke_crackle.wav", gen_campfire_stoke_crackle(0.64, BGM_SR), sr=BGM_SR)
        save_wav("waystone_phase_whoosh.wav", gen_waystone_phase_whoosh(0.62, BGM_SR), sr=BGM_SR)
        save_wav("mana_barrel_crystal_burst.wav", gen_mana_barrel_crystal_burst(0.58, BGM_SR), sr=BGM_SR)
        save_wav("fountain_sanctuary_chime.wav", gen_fountain_sanctuary_chime(0.88, BGM_SR), sr=BGM_SR)
        print(f"Round 98 Audio Complete: Generated 5 WAVs (370 / 370 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r97-only" in sys.argv:
        save_wav("nemesis_marked_sting.wav", gen_nemesis_marked_sting(0.56, BGM_SR), sr=BGM_SR)
        save_wav("nemesis_avenged_chime.wav", gen_nemesis_avenged_chime(0.72, BGM_SR), sr=BGM_SR)
        save_wav("king_slayer_fanfare.wav", gen_king_slayer_fanfare(0.92, BGM_SR), sr=BGM_SR)
        save_wav("elixir_flask_clink.wav", gen_elixir_flask_clink(0.24, BGM_SR), sr=BGM_SR)
        save_wav("relic_coffer_unseal.wav", gen_relic_coffer_unseal(0.68, BGM_SR), sr=BGM_SR)
        print(f"Round 97 Audio Complete: Generated 5 WAVs (365 / 365 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r96-only" in sys.argv:
        save_wav("modifier_select_chime.wav", gen_modifier_select_chime(0.28, BGM_SR), sr=BGM_SR)
        save_wav("modifier_match_activate.wav", gen_modifier_match_activate(0.82, BGM_SR), sr=BGM_SR)
        save_wav("sky_leap_whoosh.wav", gen_sky_leap_whoosh(0.44, BGM_SR), sr=BGM_SR)
        save_wav("smithy_anvil_hammer.wav", gen_smithy_anvil_hammer(0.58, BGM_SR), sr=BGM_SR)
        save_wav("windmill_sail_creak.wav", gen_windmill_sail_creak(0.78, BGM_SR), sr=BGM_SR)
        print(f"Round 96 Audio Complete: Generated 5 WAVs (360 / 360 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r95-only" in sys.argv:
        upgraded = 0
        for fname, sh_ms, wd in R95_STEREO_FINAL_LOOPS:
            if upgrade_ambient_bed_to_true_stereo(fname, shift_ms=sh_ms, width=wd):
                upgraded += 1
        save_wav("practice_dps_milestone.wav", gen_practice_dps_milestone(0.62, BGM_SR), sr=BGM_SR)
        save_wav("practice_dps_reset.wav", gen_practice_dps_reset(0.22, BGM_SR), sr=BGM_SR)
        save_wav("bell_tower_toll.wav", gen_bell_tower_toll(1.65, BGM_SR), sr=BGM_SR)
        save_wav("birch_leaf_whisper.wav", gen_birch_leaf_whisper(0.68, BGM_SR), sr=BGM_SR)
        save_wav("autumn_maple_breeze.wav", gen_autumn_maple_breeze(0.74, BGM_SR), sr=BGM_SR)
        print(f"Round 95 Audio Complete: Upgraded FINAL {upgraded}/5 Mono Loops to True Stereo 44.1kHz (29/29 100% STEREO!) + Generated 5 WAVs (355 / 355 Studio Milestone!) in {OUT_DIR}")
    elif "--r94-only" in sys.argv:
        upgraded = 0
        for fname, sh_ms, wd in R94_STEREO_AMBIENT_BEDS:
            if upgrade_ambient_bed_to_true_stereo(fname, shift_ms=sh_ms, width=wd):
                upgraded += 1
        save_wav("timeline_highlight_chime.wav", gen_timeline_highlight_chime(0.52, BGM_SR), sr=BGM_SR)
        save_wav("spectator_cam_toggle.wav", gen_spectator_cam_toggle(0.24, BGM_SR), sr=BGM_SR)
        save_wav("spectator_target_switch.wav", gen_spectator_target_switch(0.11, BGM_SR), sr=BGM_SR)
        save_wav("chest_royal_creak.wav", gen_chest_royal_creak(0.44, BGM_SR), sr=BGM_SR)
        save_wav("timeline_mvp_fanfare.wav", gen_timeline_mvp_fanfare(0.76, BGM_SR), sr=BGM_SR)
        print(f"Round 94 Audio Complete: Upgraded {upgraded}/8 More Ambient Beds to True Stereo 44.1kHz (16/16!) + Generated 5 WAVs (350 / 350 Studio Milestone!) in {OUT_DIR}")
    elif "--r93-only" in sys.argv:
        upgraded = 0
        for fname, sh_ms, wd in R93_STEREO_AMBIENT_BEDS:
            if upgrade_ambient_bed_to_true_stereo(fname, shift_ms=sh_ms, width=wd):
                upgraded += 1
        save_wav("gamepad_connected_chime.wav", gen_gamepad_connected_chime(0.58, BGM_SR), sr=BGM_SR)
        save_wav("gamepad_focus_tick.wav", gen_gamepad_focus_tick(0.075, BGM_SR), sr=BGM_SR)
        save_wav("gamepad_tab_swoosh.wav", gen_gamepad_tab_swoosh(0.22, BGM_SR), sr=BGM_SR)
        save_wav("gamepad_confirm_click.wav", gen_gamepad_confirm_click(0.14, BGM_SR), sr=BGM_SR)
        save_wav("gamepad_back_whoosh.wav", gen_gamepad_back_whoosh(0.16, BGM_SR), sr=BGM_SR)
        print(f"Round 93 Audio Complete: Upgraded {upgraded}/8 Ambient Beds to True Stereo 44.1kHz + Generated 5 Gamepad WAVs (345 / 345 Studio Milestone!) in {OUT_DIR}")
    elif "--studio-upgrade" in sys.argv:
        import time as _t
        t0 = _t.perf_counter()
        bgms = run_bgm_upgrades()
        t1 = _t.perf_counter()
        cores = run_core_foley_upgrades()
        t2 = _t.perf_counter()
        res_cnt, rem_cnt = upgrade_remaining_wavs_to_44k(skip_names=set(bgms) | set(cores))
        t3 = _t.perf_counter()
        print(f"Studio Upgrade complete in {t3 - t0:.1f}s: {len(bgms)} BGMs ({t1 - t0:.1f}s), {len(cores)} core SFX/amb ({t2 - t1:.1f}s), {res_cnt} resampled 22->44.1kHz, {rem_cnt} 44.1kHz RMS-remastered ({t3 - t2:.1f}s)")
    elif "--bgm-only" in sys.argv:
        bgms = run_bgm_upgrades()
        print(f"Upgraded {len(bgms)} True Stereo 44.1 kHz BGMs in {OUT_DIR}")
    elif "--core-sfx-only" in sys.argv:
        cores = run_core_foley_upgrades()
        print(f"Upgraded {len(cores)} core gameplay SFX/ambient loops at 44.1 kHz in {OUT_DIR}")
    elif "--resample-only" in sys.argv:
        res_cnt, rem_cnt = upgrade_remaining_wavs_to_44k()
        print(f"Resampled {res_cnt} WAVs to 44.1 kHz and remastered {rem_cnt} RMS outliers in {OUT_DIR}")
    elif "--r87-only" in sys.argv:
        save_wav("bush_rustle_meadow.wav", gen_bush_rustle_meadow(0.36, BGM_SR), sr=BGM_SR)
        save_wav("snow_holly_crunch.wav", gen_snow_holly_crunch(0.32, BGM_SR), sr=BGM_SR)
        save_wav("viaduct_stone_echo.wav", gen_viaduct_stone_echo(0.72, BGM_SR), sr=BGM_SR)
        save_wav("bridge_plank_step.wav", gen_bridge_plank_step(0.22, BGM_SR), sr=BGM_SR)
        save_wav("relic_vault_chime.wav", gen_relic_vault_chime(0.88, BGM_SR), sr=BGM_SR)
        print(f"Generated 5 Round 87 WAV files (340 / 340 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r86-only" in sys.argv:
        save_wav("glider_flare_whoosh.wav", gen_glider_flare_whoosh(0.54, BGM_SR), sr=BGM_SR)
        save_wav("headshot_kill_crunch.wav", gen_headshot_kill_crunch(0.38, BGM_SR), sr=BGM_SR)
        save_wav("duel_match_point_drum.wav", gen_duel_match_point_drum(0.96, BGM_SR), sr=BGM_SR)
        save_wav("rematch_ready_chime.wav", gen_rematch_ready_chime(0.58, BGM_SR), sr=BGM_SR)
        save_wav("stamp_book_complete_fanfare.wav", gen_stamp_book_complete_fanfare(1.28, BGM_SR), sr=BGM_SR)
        print(f"Generated 5 Round 86 WAV files (335 / 335 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r85-only" in sys.argv:
        save_wav("stamp_book_ink_press.wav", gen_stamp_book_ink_press(0.34, BGM_SR), sr=BGM_SR)
        save_wav("catbus_scenic_gallop.wav", gen_catbus_scenic_gallop(1.25, BGM_SR), sr=BGM_SR)
        save_wav("glider_dive_whoosh.wav", gen_glider_dive_whoosh(0.62, BGM_SR), sr=BGM_SR)
        save_wav("weekly_contract_seal.wav", gen_weekly_contract_seal(0.72, BGM_SR), sr=BGM_SR)
        save_wav("prestige_rank_ascend.wav", gen_prestige_rank_ascend(1.15, BGM_SR), sr=BGM_SR)
        print(f"Generated 5 Round 85 WAV files (330 / 330 Audio Studio Milestone!) in {OUT_DIR}")
    elif "--r84-only" in sys.argv:
        save_wav("keybind_conflict_swap.wav", gen_keybind_conflict_swap(0.26, BGM_SR), sr=BGM_SR)
        save_wav("language_switch_chime.wav", gen_language_switch_chime(0.34, BGM_SR), sr=BGM_SR)
        save_wav("pause_a11y_open.wav", gen_pause_a11y_open(0.30, BGM_SR), sr=BGM_SR)
        save_wav("buff_tray_expire_tick.wav", gen_buff_tray_expire_tick(0.13, BGM_SR), sr=BGM_SR)
        save_wav("career_dropdown_select.wav", gen_career_dropdown_select(0.24, BGM_SR), sr=BGM_SR)
        print(f"Generated 5 Round 84 WAV files (325 / 325 total) in {OUT_DIR}")
    elif "--r83-only" in sys.argv:
        # Upgrade all 7 Studio Ghibli BGMs to True Stereo 2-Channel 44.1 kHz WAVs!
        for bgm_name, bgm_fn, sp_ms, h_ms, wd in [
            ("bgm_ghibli_menu.wav", gen_bgm_ghibli_menu, 11.5, 27.0, 0.52),
            ("bgm_ghibli_meadow.wav", gen_bgm_ghibli_meadow, 11.5, 27.0, 0.54),
            ("bgm_ghibli_battle.wav", gen_bgm_ghibli_battle, 12.0, 29.0, 0.56),
            ("bgm_ghibli_victory.wav", gen_bgm_ghibli_victory, 11.5, 28.0, 0.54),
            ("bgm_ghibli_boss.wav", gen_bgm_ghibli_boss, 13.0, 31.0, 0.58),
            ("bgm_ghibli_twilight_forest.wav", gen_bgm_ghibli_twilight_forest, 12.5, 32.0, 0.58),
            ("bgm_ghibli_desert_autumn.wav", gen_bgm_ghibli_desert_autumn, 11.5, 28.0, 0.54),
        ]:
            bl, br = spatialize_orchestral_stereo(bgm_fn(), sr=BGM_SR, spread_ms=sp_ms, hall_ms=h_ms, width=wd)
            save_wav_stereo(bgm_name, bl, br, sr=BGM_SR)
        # Synthesize +5 Round 83 44.1 kHz Spatial Soundscape WAVs (320 / 320 Studio Milestone!)
        rl, rr = gen_river_cascade_stereo(4.0, BGM_SR)
        save_wav_stereo("river_cascade_stereo.wav", rl, rr, sr=BGM_SR)
        save_wav("mill_wheel_oak_creak.wav", gen_mill_wheel_oak_creak(3.6, BGM_SR), sr=BGM_SR)
        save_wav("alpine_pine_breeze.wav", gen_alpine_pine_breeze(4.0, BGM_SR), sr=BGM_SR)
        save_wav("desert_oasis_harp.wav", gen_desert_oasis_harp(4.0, BGM_SR), sr=BGM_SR)
        save_wav("cozy_meadow_birds.wav", gen_cozy_meadow_birds(4.0, BGM_SR), sr=BGM_SR)
        print(f"Upgraded 7 BGMs to True Stereo 44.1kHz + Generated 5 Round 83 WAVs (320 / 320 total) in {OUT_DIR}")
    elif "--r82-only" in sys.argv:
        save_wav("lan_anvil_sync_ring.wav", gen_lan_anvil_sync_ring(0.56, BGM_SR), sr=BGM_SR)
        save_wav("duel_loadout_swap_click.wav", gen_duel_loadout_swap_click(0.32, BGM_SR), sr=BGM_SR)
        save_wav("duel_round_reset_gong.wav", gen_duel_round_reset_gong(1.10, BGM_SR), sr=BGM_SR)
        save_wav("duo_squad_regroup_horn.wav", gen_duo_squad_regroup_horn(0.86, BGM_SR), sr=BGM_SR)
        save_wav("storm_ward_cap_pulse.wav", gen_storm_ward_cap_pulse(0.62, BGM_SR), sr=BGM_SR)
        print(f"Generated 5 Round 82 WAV files (315 / 315 total) in {OUT_DIR}")
    elif "--r81-only" in sys.argv:
        save_wav("boss_core_shatter_burst.wav", gen_boss_core_shatter_burst(0.68, BGM_SR), sr=BGM_SR)
        save_wav("crouch_cover_ricochet.wav", gen_crouch_cover_ricochet(0.30, BGM_SR), sr=BGM_SR)
        save_wav("scroll_ascension_empower.wav", gen_scroll_ascension_empower(0.88, BGM_SR), sr=BGM_SR)
        save_wav("rune_overclock_hum.wav", gen_rune_overclock_hum(0.76, BGM_SR), sr=BGM_SR)
        save_wav("mount_shield_absorb.wav", gen_mount_shield_absorb(0.42, BGM_SR), sr=BGM_SR)
        print(f"Generated 5 Round 81 WAV files (310 / 310 total) in {OUT_DIR}")
    elif "--r80-only" in sys.argv:
        save_wav("pantheon_title_fanfare.wav", gen_pantheon_title_fanfare(1.45, BGM_SR), sr=BGM_SR)
        save_wav("mastery_tier_ascend.wav", gen_mastery_tier_ascend(1.05, BGM_SR), sr=BGM_SR)
        save_wav("contract_slot_complete.wav", gen_contract_slot_complete(0.72, BGM_SR), sr=BGM_SR)
        save_wav("keybind_rebind_confirm.wav", gen_keybind_rebind_confirm(0.32, BGM_SR), sr=BGM_SR)
        save_wav("accessibility_palette_chime.wav", gen_accessibility_palette_chime(0.46, BGM_SR), sr=BGM_SR)
        print(f"Generated 5 Round 80 WAV files (305 / 305 total) in {OUT_DIR}")
    else:
        main()
