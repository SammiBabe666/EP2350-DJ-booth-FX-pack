# Installation

## What you need

- A teenage engineering **EP-2350 FX MIC**, updated to the latest firmware (teenage.engineering/downloads). Reloading a config by ejecting needs firmware 1.0.5 or newer.
- A USB-C cable and a computer.
- One pack zip: `EP2350-DJ-Booth-Club-Tools.zip` or `EP2350-DJ-Booth-Late-Transmission.zip` (or the complete collection, which holds both in separate folders).

## Install a pack

1. Unzip the pack. You get one folder with exactly five files: `config.json`, `1.wav`, `2.wav`, `3.wav`, `4.wav`.
2. Remove the mic's lower lid, connect USB-C and push the handle to power it on. A drive called **fx-mic disk** appears.
3. **Back up** every file already on the drive into a folder on your computer.
4. Copy the five files to the **root** of the drive, replacing what's there. Copy the files, not the folder.
5. On a Mac, run `dot_clean "/Volumes/fx-mic disk"` to remove hidden `._` files.
6. Eject the drive. The mic restarts and loads the pack.

Only one pack fits on the mic at a time. To switch, repeat with the other pack's five files.

## Play it

| Control | What it does |
|---|---|
| Orange button | clean (built-in bypass) → fx 1 → fx 2 → fx 3 → fx 4 |
| White button | selects sample slot 1–4 |
| Grey button | plays the selected sample (one-shot, start/stop loop or hold, per sample) |
| Handle | moves each effect's main control (see FX-Reference.md) |
| Shake | a momentary accent, different for every effect |

BRAKE DOWN only affects samples: start sample 4 (brake loop) on grey, then push the handle.

## Restore your original setup

Copy your backup from step 3 back to the root of the drive, replacing the pack, and eject. teenage engineering doesn't publish a factory config file, so keep that backup.

## Troubleshooting

| Problem | Fix |
|---|---|
| Mic won't start after copying | Connect it and hold **white + grey** while it powers on. It skips the config so you can replace `config.json`. |
| White button plays the built-in sounds | The WAVs didn't copy. Copy all five files again. |
| "Not enough disk space" on an almost empty drive | Hidden files. Run `dot_clean` (Mac) or reformat the drive as FAT and copy again. |
| Echo or filter off-tempo | The delays are set for 124 BPM and not synced. Change the delay `time` in config.json: 60 ÷ BPM × 0.75 for a dotted 8th, ÷ 2 for an 8th. |
| Too loud with DIRTY CHANNEL pushed | The output is line level with no limiter. Set the volume under the lid with the handle fully pushed. |
