#!/usr/bin/env python3
"""
Synthesize the eight original samples for DJ BOOTH FX.

Everything is generated from oscillators and noise: no recordings, no
teenage engineering factory sounds, no third-party material. Deterministic
(fixed seed), 22.05 kHz, 16-bit mono, peaks at -3 dBFS, TPDF dither. Loops
are exactly two bars at 124 BPM and wrap their tails so they repeat without
a click.

    python3 tools/generate_samples.py          # writes into build/samples/
"""
import os
import wave

import numpy as np
from scipy.signal import lfilter

SR = 22050
BPM = 124
BEAT = 60 / BPM
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "samples")
rng = np.random.default_rng(2350_124)


# ------------------------------------------------------------------ helpers
def t(sec):
    return np.arange(int(sec * SR)) / SR


def env(n, attack=0.002, decay=0.2):
    x = np.arange(n) / SR
    return np.clip(x / max(attack, 1e-6), 0, 1) * np.exp(-x / decay)


def lp(x, cutoff):
    """One-pole low-pass, cutoff in Hz (scalar or per-sample array)."""
    cutoff = np.broadcast_to(np.asarray(cutoff, float), x.shape)
    k = 1 - np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    prev = 0.0
    for i in range(len(x)):
        prev += k[i] * (x[i] - prev)
        y[i] = prev
    return y


def hp(x, cutoff):
    return x - lp(x, cutoff)


def bandpass(x, f, q):
    """RBJ constant-peak band-pass biquad."""
    w = 2 * np.pi * f / SR
    a = np.sin(w) / (2 * q)
    b = [a, 0, -a]
    den = [1 + a, -2 * np.cos(w), 1 - a]
    return lfilter(b, den, x)


def place(buf, sound, at_sec, gain=1.0, wrap=False):
    s = int(round(at_sec * SR))
    e = min(len(buf), s + len(sound))
    buf[s:e] += sound[: e - s] * gain
    rest = sound[e - s:]
    if wrap and len(rest):
        buf[: len(rest)] += rest * gain


def normalize(x, peak=0.708):  # -3 dBFS
    m = np.max(np.abs(x))
    return x if m == 0 else x / m * peak


def fade(x, ms=4, fin=True):
    n = int(ms / 1000 * SR)
    x = x.copy()
    if fin:
        x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    tpdf = (rng.random(len(x)) - rng.random(len(x))) / 32768
    data = np.round(np.clip(x + tpdf, -1, 1) * 32767).astype("<i2")
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return path


# ------------------------------------------------------------------ voices
def kick(length=0.45, f0=150, f1=48, punch=0.03, decay=0.18):
    x = t(length)
    freq = f1 + (f0 - f1) * np.exp(-x / punch)
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * env(len(x), 0.001, decay)


def clap(length=0.28, tone=1700):
    n = int(length * SR)
    body = hp(lp(rng.standard_normal(n), tone * 2), tone * 0.5)
    e = np.zeros(n)
    for off in (0.0, 0.011, 0.022):
        s = int(off * SR)
        e[s:] += env(n - s, 0.0005, 0.012)
    e += env(n, 0.03, 0.08) * 0.6
    return body * e


def hat(length=0.1, decay=0.035, cut=6500):
    n = int(length * SR)
    return hp(rng.standard_normal(n), cut) * env(n, 0.0005, decay)


def rim(length=0.12, f=820):
    x = t(length)
    tone = np.sin(2 * np.pi * f * x) + 0.6 * np.sin(2 * np.pi * f * 1.97 * x)
    click = hp(rng.standard_normal(len(x)), 2500) * env(len(x), 0.0002, 0.004)
    return (tone * env(len(x), 0.0005, 0.025) + click) * 0.6


def saw(f, x, detune=1.0, top=6000.0):
    """Band-limited sawtooth (additive), so low notes don't click or alias."""
    f = f * detune
    out = np.zeros_like(x)
    for k in range(1, int(min(top, SR * 0.45) // f) + 1):
        out += np.sin(2 * np.pi * k * f * x) / k
    return out * (2 / np.pi)


def vowel(x, f0, formants, breath=0.15):
    """Glottal-ish pulse train through formant band-passes (synthetic voice)."""
    vib = 1 + 0.012 * np.sin(2 * np.pi * 5.2 * x)
    f = np.broadcast_to(np.asarray(f0, float), x.shape) * vib
    phase = 2 * np.pi * np.cumsum(f) / SR
    src = sum(np.sin(k * phase) / k ** 0.9 for k in range(1, 30))  # band-limited buzz
    src = src / 4 + breath * rng.standard_normal(len(x))
    out = np.zeros_like(x)
    for fr, q, g in formants:
        out += g * bandpass(src, fr, q)
    return out


# ------------------------------------------------------------------ CLUB TOOLS
def booth_loop():
    buf = np.zeros(int(BEAT * 8 * SR))
    for b in range(8):
        place(buf, kick(), b * BEAT, 1.0, True)
        place(buf, hat(0.16, 0.06, 7000), b * BEAT + BEAT / 2, 0.32, True)
        place(buf, hat(0.05, 0.012), b * BEAT + BEAT * 0.25, 0.12, True)
        place(buf, hat(0.05, 0.012), b * BEAT + BEAT * 0.75, 0.14, True)
        if b % 2 == 1:
            place(buf, clap(), b * BEAT, 0.5, True)
    for at in (2.75, 6.5, 7.75):                       # rim accents
        place(buf, rim(), at * BEAT, 0.35, True)
    return normalize(np.tanh(buf * 1.3))


def air_sweep():
    x = t(1.8)
    n = rng.standard_normal(len(x))
    cut = 2500 * (5 ** (x / x[-1]))                   # 2.5 kHz -> 12.5 kHz
    s = hp(lp(n, np.minimum(cut, 10000)), 1800)
    shaker = np.zeros(len(x))                         # accelerating 16th shaker
    pos = 0.0
    step = 0.12
    while pos < 1.45:
        place(shaker, hat(0.06, 0.02, 5000), pos, 0.6)
        pos += step
        step = max(0.04, step * 0.86)
    amp = (x / x[-1]) ** 2
    splash = np.zeros(len(x))
    place(splash, hat(0.4, 0.15, 5500), 1.45, 1.4)
    return fade(normalize(s * amp * 0.6 + shaker * amp + splash), 8)


def hey_shout():
    x = t(0.55)
    f0 = 260 + 70 * np.exp(-x / 0.08) - 60 * (x / x[-1])    # shouted, falling
    eh = vowel(x, f0, [(580, 6, 1.0), (1850, 9, 0.6), (2700, 12, 0.25)], 0.03)
    ey = vowel(x, f0, [(420, 6, 1.0), (2300, 9, 0.6), (2900, 12, 0.25)], 0.03)
    mix = np.clip((x - 0.12) / 0.3, 0, 1)              # "eh" glides into "ey"
    voice = lp(lp(eh * (1 - mix) + ey * mix, 4500), 4500)
    breath = hp(rng.standard_normal(len(x)), 1200) * env(len(x), 0.002, 0.04) * 0.2
    amp = np.clip(x / 0.03, 0, 1) * np.clip((x[-1] - x) / 0.18, 0, 1)
    snap = np.zeros(len(x))
    place(snap, clap(0.2, 2200), 0.0, 0.25)
    return fade(normalize(np.tanh((voice * amp + breath) * 2.0) + snap), 6, fin=False)


def brake_loop():
    buf = np.zeros(int(BEAT * 8 * SR))
    for b in range(8):
        place(buf, kick(0.4, 140, 50), b * BEAT, 0.75, True)
        place(buf, hat(0.08, 0.02), b * BEAT + BEAT / 2, 0.18, True)
    bass = [55.0, 55.0, 65.41, 49.0]                   # A1 A1 C2 G1, per 2 beats
    for i, f in enumerate(bass):
        x = t(BEAT * 1.9)
        note = saw(f, x) * 0.6 + np.sin(2 * np.pi * f * x)
        note = lp(note, 380) * env(len(x), 0.004, 0.6)
        place(buf, note, (i * 2 + 0.5) * BEAT, 0.5, True)
    chord = [220.0, 261.63, 329.63, 392.0]             # A minor 7 stab
    for at in (1.5, 3.5, 5.5, 6.75):
        x = t(0.3)
        s = sum(saw(f, x) + saw(f, x, 1.006) for f in chord)
        s = lp(lp(s, 600 + 4000 * np.exp(-x / 0.05)), 3000)
        place(buf, s * env(len(x), 0.003, 0.09), at * BEAT, 0.16, True)
    return normalize(np.tanh(buf * 1.2))


# ------------------------------------------------------------------ LATE TRANSMISSION
def signal_voice():
    x = t(1.7)
    f0 = np.interp(x, [0, 0.8, 1.7], [196, 207.65, 174.61])   # G3, G#3, F3
    ah = vowel(x, f0, [(750, 7, 1.0), (1200, 9, 0.55), (2600, 14, 0.2)], 0.04)
    oh = vowel(x, f0, [(450, 7, 1.0), (820, 9, 0.55), (2600, 14, 0.2)], 0.04)
    mix = np.clip((x - 0.7) / 0.25, 0, 1)              # "ah" -> "oh"
    out = hp(lp(lp(ah * (1 - mix) + oh * mix, 3000), 3000), 300)  # radio band
    amp = np.clip(x / 0.25, 0, 1) * np.clip((x[-1] - x) / 0.5, 0, 1)
    air = hp(lp(rng.standard_normal(len(x)), 5000), 1500) * 0.03 * amp
    return fade(normalize(out * amp + air), 10)


def dub_skank():
    buf = np.zeros(int(BEAT * 8 * SR))
    for b in (0, 4):
        place(buf, kick(0.6, 110, 44, 0.03, 0.3), b * BEAT, 0.7, True)
    for b in (2, 6):
        place(buf, rim(0.15, 700), b * BEAT, 0.6, True)
    bass = [(0, 43.65, 1.5), (1.5, 43.65, 0.5), (2.5, 51.91, 1.0),   # F1 Ab1
            (4, 43.65, 1.5), (6, 38.89, 0.75), (7, 46.25, 1.0)]       # Eb1 Gb1
    for at, f, ln in bass:
        x = t(BEAT * ln)
        note = np.sin(2 * np.pi * f * x) + 0.25 * np.sin(2 * np.pi * f * 2 * x)
        note = np.tanh(note * 1.5) * env(len(x), 0.006, 0.9) * np.clip(
            (x[-1] - x) / 0.02, 0, 1)
        place(buf, note, at * BEAT, 0.45, True)
    chord = [174.61, 207.65, 261.63]                   # F minor
    for b in range(8):
        x = t(0.18)
        s = sum(saw(f, x) for f in chord)
        s = hp(lp(s, 2200), 500) * env(len(x), 0.002, 0.04)
        place(buf, s, b * BEAT + BEAT / 2, 0.3, True)
    return normalize(np.tanh(buf * 1.4))


def dirty_hit():
    x = t(0.8)
    k = kick(0.8, 180, 45, 0.02, 0.12)
    partials = [(233, 1.0), (467, 0.6), (911, 0.5), (1543, 0.4), (2731, 0.3)]
    plate = sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x / (0.16 / (1 + i * 0.5)))
                for i, (f, a) in enumerate(partials))
    burst = hp(rng.standard_normal(len(x)), 900) * env(len(x), 0.0005, 0.05)
    s = k + plate * 0.6 + burst * 0.7
    return fade(normalize(np.tanh(s * 2.5)), 8, fin=False)


def spring_hit():
    x = t(1.1)
    tine = (np.sin(2 * np.pi * 1318.5 * x) * np.exp(-x / 0.35)
            + 0.5 * np.sin(2 * np.pi * 3711 * x) * np.exp(-x / 0.12)
            + 0.3 * np.sin(2 * np.pi * 5240 * x) * np.exp(-x / 0.06))
    r = np.zeros(len(x))
    place(r, rim(0.15, 640), 0, 1.2)
    place(r, rim(0.12, 640), BEAT * 0.75, 0.5)         # dotted-8th ghost hit
    return fade(normalize(tine * 0.5 + r), 10, fin=False)


GENERATORS = {
    "booth-loop": booth_loop,
    "air-sweep": air_sweep,
    "hey-shout": hey_shout,
    "brake-loop": brake_loop,
    "signal-voice": signal_voice,
    "dub-skank": dub_skank,
    "dirty-hit": dirty_hit,
    "spring-hit": spring_hit,
}


def main():
    for name, fn in GENERATORS.items():
        p = write(name, fn())
        print(f"{os.path.getsize(p):>8} bytes  {os.path.relpath(p, ROOT)}")


if __name__ == "__main__":
    main()
