# EP-2350 DJ BOOTH FX

**Control the room. Shape the moment.**

Two FX packs for the teenage engineering **EP-2350 FX MIC**, built as real DJ performance tools rather than atmospheres: filter sweeps, a high-pass thin-out, echo throws, sample-speed braking, cross-fed echoes, filtered dub delay, a distorted channel and a spring-reverb exit. By **Nola Drift**.

> Unofficial community project. Not made, endorsed or supported by teenage engineering. EP-2350 and FX MIC are their products.

📖 **[Open the guide on the FX-MIC hub](https://sammibabe666.github.io/unofficial-TE-FX-mic-hub/dj-booth.html)**: every effect explained, every sample and preview playable.

## Download

| Download | What's inside |
|---|---|
| [**EP2350-DJ-Booth-Club-Tools.zip**](https://github.com/SammiBabe666/EP2350-DJ-booth-FX-pack/raw/main/releases/EP2350-DJ-Booth-Club-Tools.zip) | The five Club Tools files: `config.json`, `1.wav`–`4.wav` |
| [**EP2350-DJ-Booth-Late-Transmission.zip**](https://github.com/SammiBabe666/EP2350-DJ-booth-FX-pack/raw/main/releases/EP2350-DJ-Booth-Late-Transmission.zip) | The five Late Transmission files: `config.json`, `1.wav`–`4.wav` |
| [**EP2350-DJ-Booth-Complete-Collection.zip**](https://github.com/SammiBabe666/EP2350-DJ-booth-FX-pack/raw/main/releases/EP2350-DJ-Booth-Complete-Collection.zip) | Both packs in separate folders, documentation, licence |

Previews: [club tools](previews/club-tools-preview.mp3) · [late transmission](previews/late-transmission-preview.mp3)

## Who it's for

DJs, live electronic performers, MCs and anyone running the FX MIC into a mixer who wants practical moves that work in a set: transitions, builds, drops and endings. Every preset rests close to clean so the signal stays usable until you move the handle.

## The two packs

| | **01 · CLUB TOOLS** | **02 · LATE TRANSMISSION** |
|---|---|---|
| Tagline | *Control the room. Shape the moment.* | *Lose the clock. Keep the signal.* |
| For | Live performance, practical transitions | Darker underground transitions, atmosphere |
| Effects | FILTER DROP · HIGH CUT · ECHO THROW · BRAKE DOWN | CROSSFEED ECHO · DUB FILTER · DIRTY CHANNEL · SPRING EXIT |
| Processing | LOWPASS, HIGHPASS, DELAY, SAMPLE speed | DELAY cross-feed, DELAY + LOWPASS, DIST + EQUALISER, REVERB spring-mix |
| Samples | booth loop · air sweep · hey shout · brake loop | signal voice · dub skank · dirty hit · spring hit |

## The eight effects

Orange button: **clean → 1 → 2 → 3 → 4**. Clean is the mic's built-in bypass.

### Club Tools

| # | Effect | Handle | Shake | LFO |
|---|---|---|---|---|
| 1 | **FILTER DROP** · LOWPASS sweep | Closes the low-pass, 0.95 → 0.15 (push to drop the room) | Resonance-peak accent (EQ gain +0.5) | — |
| 2 | **HIGH CUT** · HIGHPASS thin-out | Raises the high-pass, 0.0 → 0.70 | Momentary extra high-pass (+0.25) | — |
| 3 | **ECHO THROW** · dotted-8th DELAY | Throws into the echo: wet 0 → 0.75 | Feedback spike, 0.30 → 0.64 | — |
| 4 | **BRAKE DOWN** · SAMPLE speed | Slows sample playback, speed 1.0 → 0.15 | Pitch dip, −12 semitones | — |

### Late Transmission

| # | Effect | Handle | Shake | LFO |
|---|---|---|---|---|
| 1 | **CROSSFEED ECHO** · 8th-note DELAY | Cross-feed 0.02 → 0.14: simple repeats → interwoven echoes | Feedback surge, 0.36 → 0.64 | Slow sine on the repeats' low-pass |
| 2 | **DUB FILTER** · DELAY → LOWPASS | Opens the filter over source and echoes, 0.25 → 0.95 | Feedback throw, 0.44 → 0.64 | Very slow sine, ±0.05 on the filter |
| 3 | **DIRTY CHANNEL** · EQUALISER → DIST | Distortion mix 0.15 → 0.75 (a quarter of the clean signal always kept) | Drive accent, 14 → 30 | — |
| 4 | **SPRING EXIT** · REVERB spring-mix | Reverb wet 0.20 → 0.85 | Spring "boing", spring-mix 0.5 → 0.95 | — |

Every chain starts with `SAMPLE`, so the four samples play through whichever effect is active. Full detail per effect (chain, every parameter, handle at 0/50/100%, limitations): [documentation/FX-Reference.md](documentation/FX-Reference.md).

**About BRAKE DOWN:** it uses the documented `SAMPLE` speed and pitch parameters, so it slows the *triggered sample's* playback. It can't slow or stop the live mic input, and it isn't a turntable motor simulation.

## The samples

All eight are original, synthesized from scratch by [`tools/generate_samples.py`](tools/generate_samples.py) (oscillators, filtered noise, formant filters). WAV, 22.05 kHz, 16-bit mono; loops are two bars at 124 BPM and repeat seamlessly.

| Pack | Slot | Sample | Mode | Made for |
|---|---|---|---|---|
| Club Tools | 1 | **booth loop**: kick, off-beat hats, clap, rim accents | start/stop | FILTER DROP |
| | 2 | **air sweep**: rising noise and shaker into a hat splash | one-shot | HIGH CUT |
| | 3 | **hey shout**: synthesized vocal "hey!" with a snare snap | one-shot | ECHO THROW |
| | 4 | **brake loop**: kick, bass and chord stabs, tonal so speed changes are obvious | start/stop | BRAKE DOWN |
| Late Transmission | 1 | **signal voice**: breathy two-vowel phrase in a radio band | one-shot | CROSSFEED ECHO |
| | 2 | **dub skank**: sub bass, off-beat minor skank, rimshots | start/stop | DUB FILTER |
| | 3 | **dirty hit**: distorted kick, metal plate and noise burst | one-shot | DIRTY CHANNEL |
| | 4 | **spring hit**: metallic tine and rimshot | one-shot | SPRING EXIT |

Details: [documentation/Sample-Inventory.md](documentation/Sample-Inventory.md).

## Install

1. Update the mic to the latest firmware (eject-to-reload needs 1.0.5 or newer).
2. Remove the lower lid, connect USB-C to your computer and push the handle to power on. The **fx-mic disk** drive appears.
3. **Back up** everything already on the drive. That's how you restore your original setup.
4. Unzip a pack and copy its **five files** (`config.json`, `1.wav`, `2.wav`, `3.wav`, `4.wav`) to the **root** of the drive. Copy the files, not the folder. On a Mac, run `dot_clean "/Volumes/fx-mic disk"` afterwards.
5. Eject. The mic restarts with the pack.

One pack lives on the mic at a time. If it won't start, hold **white + grey** while it powers on and replace `config.json`. More: [documentation/Installation.md](documentation/Installation.md).

## EP-2350 compatibility

Built against the [official EP-2350 guide](https://teenage.engineering/guides/ep-2350) using only documented effects and parameters: `SAMPLE`, `LOWPASS`, `HIGHPASS`, `EQUALISER`, `DIST`, `DELAY`, `REVERB`. `DELAY` and `REVERB` appear at most once per chain. No `BUS` routing, no undocumented keys, no beat-repeat, looper, granular, compressor or tempo sync (the EP-2350 has none). Each pack uses under half of the ≈1 MB disk.

Every config passes [`tools/validate.py`](tools/validate.py): strict JSON, four presets at `pos 0–3`, documented names and ranges only, every handle/shake/LFO combination in range in the worst case, delay feedback never above 0.85, one SAMPLE row with the trigger on it, samples `1.wav`–`4.wav` in an accepted format, payload within the disk limit. **This is static validation; the packs haven't been confirmed on a physical EP-2350 yet.** Delay time is read as seconds and LFO speed as cycles per second (the guide doesn't specify units), with values tuned for 124 BPM.

The presets also load in the hub's [ND FX Maker](https://sammibabe666.github.io/unofficial-TE-FX-mic-hub/build.html), so you can mix them with effects and sounds from every other collection.

## Repository layout

```
CLUB-TOOLS/            config.json + 1-4.wav  → copy to the drive root
LATE-TRANSMISSION/     config.json + 1-4.wav
releases/              the three download zips
previews/              rendered preview demos (mp3)
documentation/         FX reference, installation, sample inventory, design notes, per-preset JSON
tools/
  presets.py           every preset and sample defined once (edit here)
  generate_samples.py  synthesizes the 8 samples (deterministic)
  build.py             writes the pack folders, docs and zips
  render_previews.py   renders the preview demos from the samples
  validate.py          static checks against the EP-2350 guide
```

Rebuild everything (Python 3, numpy, scipy; ffmpeg for the mp3 previews):

```
python3 tools/generate_samples.py && python3 tools/build.py && python3 tools/render_previews.py && python3 tools/validate.py
```

## Licence & commercial use

Samples, presets, previews and documentation: **CC BY 4.0**. Use them in any music, including commercial releases, sets and streams; credit "Nola Drift" where credits are listed. Scripts in `tools/`: MIT. See [LICENSE](LICENSE). No teenage engineering factory samples, proprietary assets or commercial music are included.

Part of the [Unofficial TE FX-MIC Hub](https://sammibabe666.github.io/unofficial-TE-FX-mic-hub/) · [buy me a coffee](https://buymeacoffee.com/sammibabe666)

## Compliance

Self-audited for intellectual property, licensing and trademark issues on 14 December 2026: see [COMPLIANCE_AUDIT.md](COMPLIANCE_AUDIT.md).
