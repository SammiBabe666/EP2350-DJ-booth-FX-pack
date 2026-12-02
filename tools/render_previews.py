#!/usr/bin/env python3
"""
Render the two preview demos in previews/ from the pack samples.

The EP-2350 can't be driven from a computer, so these are offline renders: the
pack's own samples played through simple software models of each preset's
move (filter sweep, high-pass, echo throw, sample speed, cross-fed delay,
filtered dub delay, distortion, spring-style reverb). They show what each
effect is for; the hardware's exact sound will differ.

    python3 tools/render_previews.py     # needs numpy, scipy and ffmpeg (for mp3)
"""
import os
import shutil
import subprocess
import wave

import numpy as np
from scipy.signal import lfilter

SR = 22050
BAR = 4 * 60 / 124
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "previews")


def load(folder, n):
    with wave.open(os.path.join(ROOT, folder, f"{n}.wav")) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768


def tile(x, seconds):
    reps = int(np.ceil(seconds * SR / len(x)))
    return np.tile(x, reps)[: int(seconds * SR)]


def lp_sweep(x, cut, passes=2):
    cut = np.broadcast_to(np.asarray(cut, float), x.shape)
    k = 1 - np.exp(-2 * np.pi * cut / SR)
    for _ in range(passes):
        y = np.empty_like(x)
        prev = 0.0
        for i in range(len(x)):
            prev += k[i] * (x[i] - prev)
            y[i] = prev
        x = y
    return x


def hp_sweep(x, cut):
    return x - lp_sweep(x, cut, 1)


def delay(x, time, fb, wet, cross=0.0, damp=3000.0, tail=3.0):
    """Two cross-coupled delay lines summed to mono, filtered repeats."""
    x = np.concatenate([x, np.zeros(int(tail * SR))])
    d = int(time * SR)
    wet = np.broadcast_to(np.asarray(wet, float), x.shape)
    fb = np.broadcast_to(np.asarray(fb, float), x.shape)
    a, b = np.zeros(len(x)), np.zeros(len(x))
    k = 1 - np.exp(-2 * np.pi * damp / SR)
    la = lb = 0.0
    for i in range(d, len(x)):
        ina = x[i - d] + fb[i] * ((1 - cross) * a[i - d] + cross * b[i - d])
        inb = fb[i] * ((1 - cross) * b[i - d] + cross * a[i - d]) + 0.5 * x[i - d] * cross
        la += k * (ina - la)
        lb += k * (inb - lb)
        a[i], b[i] = la, lb
    return x + wet * (a + b) * 0.7


def varispeed(x, speed):
    """Read through x at a time-varying rate (sample playback speed)."""
    speed = np.broadcast_to(np.asarray(speed, float), x.shape)
    pos = np.cumsum(speed)
    pos = pos[pos < len(x) - 1]
    return np.interp(pos, np.arange(len(x)), x)


def spring(x, wet, tail=3.5):
    """Schroeder-style reverb with a dispersive 'spring' allpass chain."""
    x = np.concatenate([x, np.zeros(int(tail * SR))])
    wet = np.broadcast_to(np.asarray(wet, float), x.shape)
    out = np.zeros_like(x)
    for dms, g in [(29.7, .93), (37.1, .925), (41.1, .92), (43.7, .915)]:
        n = int(dms / 1000 * SR)
        a = np.zeros(n + 1)
        a[0], a[n] = 1, -g
        out += lfilter([1], a, x)
    for _ in range(6):                                   # dispersion → spring 'drip'
        out = lfilter([-0.6, 1], [1, -0.6], out)
    for dms, g in [(5.0, .7), (1.7, .7)]:
        n = int(dms / 1000 * SR)
        b = np.zeros(n + 1)
        b[0], b[n] = -g, 1
        a = np.zeros(n + 1)
        a[0], a[n] = 1, -g
        out = lfilter(b, a, out)
    out = out - lp_sweep(out, 250, 1)
    return x + wet * out * 0.25


def ramp(seconds, points, log=False):
    """Piecewise automation: points = [(time_s, value), ...]. log=True for cutoffs."""
    tt = np.arange(int(seconds * SR)) / SR
    ts, vs = zip(*points)
    if log:
        return np.exp(np.interp(tt, ts, np.log(vs)))
    return np.interp(tt, ts, vs)


def at(buf, x, sec, gain=1.0):
    s = int(sec * SR)
    e = min(len(buf), s + len(x))
    buf[s:e] += x[: e - s] * gain


def limit(x, peak=0.89):
    x = np.tanh(x * 1.1) / np.tanh(1.1)
    return x / max(1e-9, np.max(np.abs(x))) * peak


def club_tools():
    L = 8 * BAR
    loop = load("CLUB-TOOLS", 1) * 0.8 + load("CLUB-TOOLS", 4) * 0.55
    track = tile(loop, L)
    # FILTER DROP over bars 3-4: cutoff closes, snaps open on bar 5
    cut = ramp(L, [(0, 9500), (2 * BAR, 9500), (4 * BAR - 0.05, 260), (4 * BAR, 9500), (L, 9500)], log=True)
    track = lp_sweep(track, cut)
    # HIGH CUT over bars 5-6, with the air sweep landing on bar 7
    hpc = ramp(L, [(0, 15), (4 * BAR, 15), (6 * BAR - 0.05, 1800), (6 * BAR, 15), (L, 15)], log=True)
    track = hp_sweep(track, hpc)
    at(track, load("CLUB-TOOLS", 2), 6 * BAR - 1.45, 0.45)
    # ECHO THROW: the hey shout at the end of bar 6, thrown into the delay
    shout = np.zeros(int(4 * SR))
    at(shout, load("CLUB-TOOLS", 3), 0)
    thrown = delay(shout, 0.363, ramp(len(shout) / SR + 3, [(0, .35), (0.9, .35), (1.0, .7), (1.6, .35)]),
                   0.75, 0.2, 2600, 3.0)
    out = np.zeros(int((L + 3.5) * SR))
    at(out, track[: int(6 * BAR * SR)], 0)
    at(out, thrown, 6 * BAR - 0.6, 0.9)
    # BRAKE DOWN over bars 7-8: sample speed winds down from 1.0 to 0.15
    rest = track[int(6 * BAR * SR):]
    sp = np.interp(np.arange(len(rest)), [0, 0.25 * len(rest), len(rest)], [1.0, 1.0, 0.15])
    braked = varispeed(rest, sp)
    braked = braked * np.clip((len(braked) - np.arange(len(braked))) / (0.4 * SR), 0, 1)
    at(out, lp_sweep(braked, 7000, 1), 6 * BAR)
    return limit(out[: int((L + 0.3) * SR)])


def late_transmission():
    L = 8 * BAR
    track = tile(load("LATE-TRANSMISSION", 2), L)
    # DUB FILTER: delay first, low-pass after it opens over bars 1-2, dips again in 5-6
    dub = delay(track, 0.363, 0.55, 0.55, 0.3, 1800, 0.0)
    cut = ramp(L, [(0, 350), (2 * BAR, 7000), (4 * BAR, 7000), (5 * BAR, 900), (6 * BAR, 7000), (L, 7000)], log=True)
    track = lp_sweep(dub, cut)
    out = np.zeros(int((L + 4) * SR))
    at(out, track, 0)
    # CROSSFEED ECHO: the signal voice over bars 3-4 with rising cross-feed
    v = np.zeros(int(2 * BAR * SR))
    at(v, load("LATE-TRANSMISSION", 1), 0)
    at(out, lp_sweep(delay(v, 0.242, 0.45, 0.6, 0.7, 2400, 2.0), 3500), 2 * BAR, 0.7)
    # DIRTY CHANNEL: bars 5-6 distorted, dirty hits on the ones
    s, e = int(4 * BAR * SR), int(6 * BAR * SR)
    seg = out[s:e]
    out[s:e] = 0.4 * seg + 0.6 * np.tanh(seg * 6) / 2.2
    for b in (4, 5):
        at(out, np.tanh(load("LATE-TRANSMISSION", 3) * 3) * 0.6, b * BAR)
    # SPRING EXIT: bars 7-8 into a spring wash; the loop stops, the tank rings out
    s = int(6 * BAR * SR)
    tail = out[s: int(L * SR)].copy()
    tail = tail * np.clip((len(tail) - np.arange(len(tail))) / (0.05 * SR), 0, 1)
    hit = np.zeros(len(tail))
    at(hit, load("LATE-TRANSMISSION", 4), BAR * 2 - 0.5, 0.9)
    wet = ramp(len(tail) / SR + 3.5, [(0, 0.2), (2 * BAR, 0.9), (2 * BAR + 3.5, 0.9)])
    out[s:] = 0
    at(out, spring(tail + hit, wet, 3.5), 6 * BAR)
    return limit(out[: int((L + 2.2) * SR)])


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(ROOT, "build", name + ".wav")
    os.makedirs(os.path.dirname(wav), exist_ok=True)
    data = np.round(np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    mp3 = os.path.join(OUT, name + ".mp3")
    if shutil.which("ffmpeg"):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1",
                        "-b:a", "96k", "-map_metadata", "-1", "-fflags", "+bitexact",
                        "-flags:a", "+bitexact", mp3], check=True)
        print(f"{os.path.getsize(mp3):>8} bytes  previews/{name}.mp3  ({len(x) / SR:.1f} s)")
    else:
        shutil.copy(wav, os.path.join(OUT, name + ".wav"))


def main():
    write("club-tools-preview", club_tools())
    write("late-transmission-preview", late_transmission())


if __name__ == "__main__":
    main()
