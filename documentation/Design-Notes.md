# Design Notes

## Goal

A Nola Drift collection that moves the FX MIC from atmosphere into performance: tools a DJ or live act reaches for during a set. Each preset has one job, rests close to clean, puts that job on the handle and keeps shake for a momentary accent.

## Hardware research

Everything is checked against teenage engineering's [EP-2350 guide](https://teenage.engineering/guides/ep-2350):

- Effects used: `SAMPLE` (speed 0–4, pitch −24–24, level, balance), `LOWPASS` (cutoff), `HIGHPASS` (cutoff), `EQUALISER` (CUTOFF, Q, GAIN −1–1), `DIST` (amount 0–40, lowpass-cutoff, highpass-cutoff, mix), `DELAY` (time 0–1.1, echo, wet-level, dry-level, cross-feed, balance, lowpass-cutoff, highpass-cutoff), `REVERB` (time, wet-level, dry-level, spring-mix, highpass-cutoff).
- `DELAY` and `REVERB` are once-per-chain effects; no chain uses either twice.
- Modulation syntax: `handle`, `shake` and `lfo` blocks with `row`, `param`, `depth` (LFO adds `shape`, `speed`, `phase`). Negative handle depth inverts the handle, which FILTER DROP and BRAKE DOWN use.
- `BUS` parallel routing exists but isn't used, so every preset also works in the hub's ND FX Maker (which doesn't support it).
- Not available on the EP-2350, so deliberately not imitated: beat-repeat, looping of live input, granular processing, compressors, tempo sync.

## Effect order

- `SAMPLE` is row 0 everywhere with `trigger` on it, so samples run through the full chain.
- Filters that should shape the echoes come after the delay (DUB FILTER); filters that should only clean the input come before (ECHO THROW, CROSSFEED ECHO, SPRING EXIT).
- DIRTY CHANNEL boosts mids before the distortion so it bites in the voice range, then a low-pass tames the fizz.

## Safety margins

- Every reachable value stays in range with the handle at 100%, shake active and the LFO at either extreme (LFO treated as bipolar).
- Delay feedback never exceeds 0.85 (the highest reachable is 0.80), so echoes always decay.
- DIRTY CHANNEL's mix tops out at 0.75 so the voice stays intelligible.

## The two packs

| | Club Tools | Late Transmission |
|---|---|---|
| Role | Practical transitions | Dark, atmospheric transitions |
| Handle feel | DJ-mixer moves: filter, thin, throw, brake | Character: cross-feed, dub filter, grit, spring wash |
| Samples | Loops and accents for mixing | Voice, dub loop, industrial and metallic hits |

## To confirm on hardware

The configs pass static validation but haven't been played on a physical EP-2350 yet. Values the guide doesn't specify:

- Delay `time` read as seconds; LFO `speed` read as cycles per second.
- `SAMPLE` speed 1.0 assumed to be normal playback, and whether speed also changes pitch.
- LFO polarity (treated as bipolar, so either reading stays in range).

## QC checklist

- [x] `tools/validate.py` passes for both packs
- [x] Five files per pack zip, extractable, names match the install steps
- [x] Samples: WAV PCM 16-bit mono 22.05 kHz, original, peaks −3 dBFS
- [ ] Each preset played on hardware with handle min/mid/max and shake
