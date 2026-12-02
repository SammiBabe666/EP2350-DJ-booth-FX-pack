"""
EP-2350 DJ BOOTH FX — single source of truth.

Two packs, four presets each. tools/build.py turns this file into the
config.json files, the zips and the FX reference document.

Hardware facts this file is built around (teenage.engineering/guides/ep-2350):
  * The ORANGE button steps through "no effect" + 4 preset slots (pos 0-3).
    "No effect" is the hardware's own clean position. No config can touch it.
  * One "handle", one "shake", one "lfo" block per preset.
  * DELAY, REVERB, HARMONY and SSB may appear once per chain.
  * No beat-repeat, looper, granular, compressor or tempo sync exists, so
    nothing here pretends to be one.
  * SAMPLE has documented speed (0-4), pitch (-24..24), level and balance.
    BRAKE DOWN rides SAMPLE speed: it slows the triggered sample's playback.
    It cannot slow the live microphone input.

Conventions shared with the rest of the Nola Drift FX-MIC hub:
  * SAMPLE is row 0 of every chain and `trigger` points at it, so the four
    samples always run through the active effect.
  * No BUS routing: every preset also loads in the hub's ND FX Maker.
  * Modulation is checked worst-case: LFOs bipolar (base ± depth), and
    handle + shake + LFO depths summed where they touch the same parameter.
    Every reachable value stays inside its documented range, and delay
    feedback never passes 0.85.
  * Delay `time` is read as seconds; tempo values assume 124 BPM.
"""

BPM = 124
BEAT = round(60 / BPM, 3)                # 0.484 s quarter
EIGHTH = round(BEAT / 2, 3)              # 0.242 s
DOTTED8 = round(BEAT * 0.75, 3)          # 0.363 s

PACKS = {
    "club-tools": {
        "title": "CLUB TOOLS",
        "folder": "CLUB-TOOLS",
        "slug": "club-tools",
        "zip": "EP2350-DJ-Booth-Club-Tools",
        "tagline": "CONTROL THE ROOM. SHAPE THE MOMENT.",
        "genre": "live performance",
        "identity": "Clean, practical, punchy, built for the mix.",
        "description": "Practical DJ performance tools for transitions and for shaping "
                       "incoming audio: a low-pass filter drop, a high-pass thin-out, an "
                       "echo throw and a sample brake. Every preset rests close to clean, "
                       "so the signal stays usable until you move the handle.",
        "role": "the booth",
    },
    "late-transmission": {
        "title": "LATE TRANSMISSION",
        "folder": "LATE-TRANSMISSION",
        "slug": "late-transmission",
        "zip": "EP2350-DJ-Booth-Late-Transmission",
        "tagline": "LOSE THE CLOCK. KEEP THE SIGNAL.",
        "genre": "underground transitions",
        "identity": "Dark, dubby, gritty, metallic, late.",
        "description": "Darker transitions for underground club sets and atmospheric "
                       "performance: cross-fed echoes, filtered dub delay, a distorted "
                       "channel and a spring-reverb exit.",
        "role": "the last hour",
    },
}

ACHIEVABLE = "Achievable"

PRESETS = [
    # ============================ CLUB TOOLS ==================================
    {
        "pack": "club-tools", "slot": 1, "name": "FILTER DROP",
        "comment": "DJ low-pass sweep. Rests open; push the handle to drop the filter. "
                   "Shake bumps the resonance peak.",
        "status": ACHIEVABLE,
        "purpose": "The classic DJ low-pass move: pull the top end out of a track or a "
                   "voice for a breakdown, then bring it back on the drop.",
        "sonic": "At rest it's almost clean, just a gentle resonant bump in the low mids. "
                 "Pushing in closes the filter until only the kick and bass are left, "
                 "the 'next room' sound.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "EQUALISER", "CUTOFF": 0.35, "Q": 0.7, "GAIN": 0.1},
            {"effect": "LOWPASS", "cutoff": 0.95},
        ],
        "handle": {"row": 2, "param": "cutoff", "depth": -0.8},
        "shake": {"row": 1, "param": "GAIN", "depth": 0.5},
        "trigger": {"row": 0},
        "processing": "SAMPLE → narrow EQ peak (the 'resonance') → LOWPASS on the handle, "
                      "inverted so pushing closes it.",
        "handle_text": "Closes the low-pass filter: push in to drop the room, release to "
                       "bring the highs back.",
        "handle_min": "Cutoff 0.95: open, close to clean.",
        "handle_mid": "Cutoff 0.55: warm, muffled, vocals pushed back.",
        "handle_max": "Cutoff 0.15: only kick and bass left.",
        "curve": "Linear handle mapping, inverted. Cutoff feels logarithmic, so the last "
                 "third of the push does the dramatic part.",
        "shake_text": "A filter accent: the resonance peak jumps up for a moment, a "
                      "'wow' on the beat.",
        "lfo_text": "No LFO: the filter only moves when you move it.",
        "live": "Push in over 8 or 16 bars into a breakdown, snap the handle back on the "
                "one. Shake on the last beat before the drop.",
        "sources": "Vocals, and drum-loop or synth samples. It shapes the mic's own sound, not the track on your decks.",
        "application": "Breakdowns, builds, filtering a loop or vocal in and out under "
                       "the beat.",
        "limits": "LOWPASS has only cutoff, no resonance control: the EQ peak supplies "
                  "the resonant bump, at a fixed frequency rather than tracking the "
                  "cutoff.",
    },
    {
        "pack": "club-tools", "slot": 2, "name": "HIGH CUT",
        "comment": "High-pass thin-out for transitions. Handle removes the lows, shake "
                   "snaps the filter higher for a moment.",
        "status": ACHIEVABLE,
        "purpose": "Strips the low end out so a track or voice turns thin and airy, the "
                   "move DJs use to make room for the next kick.",
        "sonic": "At rest: full range with a touch of presence. Pushed: the bass "
                 "disappears, then the body, until only a bright, telephone-thin edge "
                 "is left.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.0},
            {"effect": "EQUALISER", "CUTOFF": 0.75, "Q": 0.4, "GAIN": 0.15},
        ],
        "handle": {"row": 1, "param": "cutoff", "depth": 0.7},
        "shake": {"row": 1, "param": "cutoff", "depth": 0.25},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS on the handle → a light presence lift so the "
                      "thinned sound still cuts through.",
        "handle_text": "Raises the high-pass cutoff: push in to remove the lows and thin "
                       "the sound out.",
        "handle_min": "Cutoff 0.0: full range.",
        "handle_mid": "Cutoff 0.35: bass gone, body thinning.",
        "handle_max": "Cutoff 0.70: thin, bright, radio edge.",
        "curve": "Linear. Shake can add 0.25 on top, so the most it reaches is 0.95.",
        "shake_text": "A filtering accent: the high-pass jumps up for a moment, a quick "
                      "'whoosh' of thinness.",
        "lfo_text": "No LFO.",
        "live": "Start a loop on grey and push in over the last bars of the outgoing "
                "track while the new kick comes in on the mixer, then let go.",
        "sources": "Vocals, and drum-loop or bass samples you want out of the way.",
        "application": "Bass swaps, intros, making space, tension before a drop.",
        "limits": "A gentle slope, not a steep DJ-mixer isolator: the lows fade rather "
                  "than vanish completely.",
    },
    {
        "pack": "club-tools", "slot": 3, "name": "ECHO THROW",
        "comment": "Dotted-8th echo throw. Rests dry; push the handle to throw into the "
                   "delay. Shake spikes the feedback.",
        "status": ACHIEVABLE,
        "purpose": "The echo throw: send the end of a phrase into a delay so it repeats "
                   "into the next section.",
        "sonic": "Dry at rest. Push in and a dotted-8th echo (124 BPM) blooms behind the "
                 "sound, filtered so the repeats sit back. Feedback is capped so it "
                 "always dies away.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.03},
            {"effect": "DELAY", "time": DOTTED8, "echo": 0.35, "wet-level": 0.0,
             "dry-level": 1.0, "cross-feed": 0.2, "lowpass-cutoff": 0.6,
             "highpass-cutoff": 0.25, "balance": 0.5},
        ],
        "handle": {"row": 2, "param": "wet-level", "depth": 0.75},
        "shake": {"row": 2, "param": "echo", "depth": 0.4},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS (handling rumble) → DELAY with the wet level on "
                      "the handle.",
        "handle_text": "Throws the sound into the echo: wet level from silent to loud.",
        "handle_min": "Wet 0: dry, no echo.",
        "handle_mid": "Wet 0.38: a clear echo tail.",
        "handle_max": "Wet 0.75: big throw, repeats nearly as loud as the source.",
        "curve": "Linear. Feedback stays at 0.35 unless you shake.",
        "shake_text": "An echo accent: feedback jumps to 0.75 so the last word repeats "
                      "several more times, then fades.",
        "lfo_text": "No LFO.",
        "live": "Push in on the last word or snare of a phrase and release straight "
                "away: the echoes carry on over the gap.",
        "sources": "Vocals, MC lines, snares, stabs, the end of a loop.",
        "application": "Phrase endings, transitions, filling the bar before a drop.",
        "limits": "Not tempo-synced: 0.363 s is a dotted 8th at 124 BPM. Change `time` "
                  "for other tempos (60 ÷ BPM × 0.75).",
    },
    {
        "pack": "club-tools", "slot": 4, "name": "BRAKE DOWN",
        "comment": "Slows the triggered sample's playback. Handle drops the speed, "
                   "shake dips the pitch. Samples only, not the live mic.",
        "status": ACHIEVABLE,
        "purpose": "A sample-speed slowdown: start the loop, push the handle and the "
                   "sample winds down like a record being slowed by hand.",
        "sonic": "At rest the sample plays at normal speed. Pushing in slows it to "
                 "about a seventh of its speed: tempo and tone sag together into a low "
                 "groan.",
        "chain": [
            {"effect": "SAMPLE", "speed": 1.0, "pitch": 0.0},
            {"effect": "LOWPASS", "cutoff": 0.9},
        ],
        "handle": {"row": 0, "param": "speed", "depth": -0.85},
        "shake": {"row": 0, "param": "pitch", "depth": -12.0},
        "trigger": {"row": 0},
        "processing": "SAMPLE with its documented speed on the handle (inverted) and "
                      "pitch on the shake → a gentle LOWPASS to soften the slowed "
                      "sound.",
        "handle_text": "Slows the sample's playback: push in to brake, release to bring "
                       "it back up to speed.",
        "handle_min": "Speed 1.0: normal playback.",
        "handle_mid": "Speed 0.58: half-time drag.",
        "handle_max": "Speed 0.15: a slow, low wind-down.",
        "curve": "Linear speed. The push speed is the brake speed: push fast for a "
                 "sudden stop, slowly for a long wind-down.",
        "shake_text": "A pitch dip: the sample drops an octave for a moment.",
        "lfo_text": "No LFO.",
        "live": "Start sample 4 (the brake loop) on grey, push the handle through the "
                "last bar, then cut to clean on the next track's downbeat.",
        "sources": "This pack's sample slots, mainly the brake loop. The live mic is not "
                   "affected.",
        "application": "Track endings, stop-and-drop transitions, slowing a loop into a "
                       "breakdown.",
        "limits": "SAMPLE speed and pitch only change sample playback. This can't stop "
                  "or slow the live input and it isn't a turntable motor model. Whether "
                  "speed also shifts pitch on hardware isn't documented; the brake "
                  "loop is designed to sound right either way.",
    },
    # ========================= LATE TRANSMISSION ==============================
    {
        "pack": "late-transmission", "slot": 1, "name": "CROSSFEED ECHO",
        "comment": "8th-note echoes fed between the two delay lines. Handle raises "
                   "cross-feed, shake spikes the feedback.",
        "status": ACHIEVABLE,
        "purpose": "Interconnected, alternating echoes: the repeats fold into each other "
                   "instead of just fading.",
        "sonic": "A steady 8th-note echo at rest. Pushing in feeds the two delay lines "
                 "into each other, so the repeats bounce and thicken into a woven, "
                 "late-night pattern. The repeats slowly darken and brighten on their "
                 "own.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.05},
            {"effect": "DELAY", "time": EIGHTH, "echo": 0.45, "wet-level": 0.5,
             "dry-level": 1.0, "cross-feed": 0.15, "lowpass-cutoff": 0.5,
             "highpass-cutoff": 0.2, "balance": 0.5},
        ],
        "handle": {"row": 2, "param": "cross-feed", "depth": 0.75},
        "shake": {"row": 2, "param": "echo", "depth": 0.35},
        "lfo": {"row": 2, "param": "lowpass-cutoff", "depth": 0.12, "shape": "sine",
                "speed": 0.2, "phase": 0},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS → DELAY: cross-feed on the handle, feedback on "
                      "the shake, a slow sine on the repeats' low-pass.",
        "handle_text": "Changes the echo character: from simple repeats to cross-fed, "
                       "bouncing, interwoven echoes.",
        "handle_min": "Cross-feed 0.15: straight 8th-note repeats.",
        "handle_mid": "Cross-feed 0.53: repeats start trading places.",
        "handle_max": "Cross-feed 0.90: fully interconnected echo web.",
        "curve": "Linear. Feedback stays at 0.45 so the web keeps decaying.",
        "shake_text": "An echo accent: feedback surges to 0.80 for a moment.",
        "lfo_text": "Slow sine (one cycle every five seconds) on the repeats' low-pass: "
                    "the echoes breathe darker and brighter.",
        "live": "Fire the vocal sample or a short phrase and slowly push in; the echo "
                "turns from a tail into a rhythm of its own.",
        "sources": "Vocals, spoken word, percussion near the mic, short synth-phrase samples.",
        "application": "Atmospheric bridges, dark transitions, filling space between "
                       "tracks.",
        "limits": "The EP-2350 output is mono-summed on many setups, so the cross-feed "
                  "is heard as density and movement more than as ping-pong.",
    },
    {
        "pack": "late-transmission", "slot": 2, "name": "DUB FILTER",
        "comment": "Dotted-8th dub delay into a closing low-pass. Handle opens the "
                   "filter, shake throws more feedback.",
        "status": ACHIEVABLE,
        "purpose": "Filtered dub delay: the repeats and the source share one low-pass, "
                   "so the whole thing opens up and sinks back like a dub mix.",
        "sonic": "At rest: dark, murky dotted-8th dub echoes behind a muffled source. "
                 "Push in and the filter opens, the repeats go bright and wide.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "DELAY", "time": DOTTED8, "echo": 0.55, "wet-level": 0.55,
             "dry-level": 1.0, "cross-feed": 0.3, "lowpass-cutoff": 0.35,
             "highpass-cutoff": 0.25, "balance": 0.5},
            {"effect": "LOWPASS", "cutoff": 0.25},
        ],
        "handle": {"row": 2, "param": "cutoff", "depth": 0.7},
        "shake": {"row": 1, "param": "echo", "depth": 0.25},
        "lfo": {"row": 2, "param": "cutoff", "depth": 0.05, "shape": "sine",
                "speed": 0.12, "phase": 0},
        "trigger": {"row": 0},
        "processing": "SAMPLE → dotted-8th DELAY with dark repeats → LOWPASS after the "
                      "delay, on the handle, so it filters source and echoes together.",
        "handle_text": "Opens the low-pass over the source and its dub echoes.",
        "handle_min": "Cutoff 0.25: deep, murky dub.",
        "handle_mid": "Cutoff 0.60: echoes clear, still warm.",
        "handle_max": "Cutoff 0.95: open and bright.",
        "curve": "Linear. A tiny, slow LFO keeps the filter alive when the handle is "
                 "still.",
        "shake_text": "Throws more feedback: echo jumps to 0.80 and the repeats build "
                      "before they fade.",
        "lfo_text": "Very slow sine (one cycle every eight seconds), ±0.05 on the filter.",
        "live": "Start the dub loop, ride the handle up and down like a mixer EQ, shake "
                "on the off-beat chord.",
        "sources": "The dub loop, chords, skanks, vocals, percussion.",
        "application": "Dub breakdowns, long blends, late-night transitions.",
        "limits": "Delay feedback rests at 0.55 and peaks at 0.80, so it never "
                  "self-oscillates. Not tempo-synced (124 BPM dotted 8th).",
    },
    {
        "pack": "late-transmission", "slot": 3, "name": "DIRTY CHANNEL",
        "comment": "Mid-pushed EQ into distortion. Handle raises the distortion mix, "
                   "shake slams the drive. Dry always blended in.",
        "status": ACHIEVABLE,
        "purpose": "Grit and aggression for a voice or a channel, while keeping enough "
                   "of the clean signal to stay readable in a mix.",
        "sonic": "At rest: a little edge and mid push. Pushed: a raw, overdriven "
                 "channel, like a mixer driven into the red, still with a clean core.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.04},
            {"effect": "EQUALISER", "CUTOFF": 0.55, "Q": 0.5, "GAIN": 0.3},
            {"effect": "DIST", "amount": 14.0, "mix": 0.15, "lowpass-cutoff": 0.65,
             "highpass-cutoff": 0.1},
            {"effect": "LOWPASS", "cutoff": 0.85},
        ],
        "handle": {"row": 3, "param": "mix", "depth": 0.6},
        "shake": {"row": 3, "param": "amount", "depth": 16.0},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS → mid-boost EQ → DIST (mix on the handle) → "
                      "LOWPASS to tame fizz.",
        "handle_text": "Blends in the distortion: from a light edge to a dirty, driven "
                       "channel.",
        "handle_min": "Mix 0.15: subtle edge.",
        "handle_mid": "Mix 0.45: clearly distorted.",
        "handle_max": "Mix 0.75: dirty, with a quarter of the clean signal kept.",
        "curve": "Linear. Mix tops out at 0.75 so the voice stays intelligible.",
        "shake_text": "A distortion accent: drive jumps from 14 to 30 for a moment.",
        "lfo_text": "No LFO.",
        "live": "Rest lightly on it for MC lines; push for a shouted hook, shake on the "
                "accent.",
        "sources": "MC vocals, the industrial hit, and drum or bass samples.",
        "application": "Hype moments, aggressive drops, industrial and techno sets.",
        "limits": "No limiter on the output. Set the volume under the lid with the "
                  "handle fully pushed. No BUS routing is used, so the clean part comes "
                  "from DIST mix rather than a parallel path.",
    },
    {
        "pack": "late-transmission", "slot": 4, "name": "SPRING EXIT",
        "comment": "Spring reverb transition. Handle raises the wet level, shake adds "
                   "the metallic boing.",
        "status": ACHIEVABLE,
        "purpose": "A spring-reverb exit: wash the last moment of a track in a "
                   "metallic, dub-style spring tank.",
        "sonic": "A short, slightly springy room at rest. Pushed: a big, metallic, "
                 "drippy spring wash. Shake makes the spring 'boing'.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.06},
            {"effect": "REVERB", "time": 0.55, "wet-level": 0.2, "dry-level": 1.0,
             "spring-mix": 0.5, "highpass-cutoff": 0.2},
        ],
        "handle": {"row": 2, "param": "wet-level", "depth": 0.65},
        "shake": {"row": 2, "param": "spring-mix", "depth": 0.45},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS → REVERB with spring-mix: wet level on the "
                      "handle, spring-mix on the shake.",
        "handle_text": "Raises the reverb wet level: from a short room to a full spring "
                       "wash.",
        "handle_min": "Wet 0.20: short spring room.",
        "handle_mid": "Wet 0.53: the source starts to drip.",
        "handle_max": "Wet 0.85: full spring wash.",
        "curve": "Linear. Dry stays at 1.0, so the source never disappears.",
        "shake_text": "A reverb accent: spring-mix jumps to 0.95, the classic tank "
                      "'boing'.",
        "lfo_text": "No LFO.",
        "live": "Push in on the last hit of a track, switch to clean on the next "
                "downbeat and let the tail finish. Shake to 'kick the tank'.",
        "sources": "Vocals, the spring hit, and snare or stab samples.",
        "application": "Track exits, dub endings, transitions into silence.",
        "limits": "Uses the chain's one REVERB. Long tails: leave space before the "
                  "next track.",
    },
]

# ---------------------------------------------------------------------------
# Samples (white button = select, grey button = play)
# Synthesized from scratch by tools/generate_samples.py.
# ---------------------------------------------------------------------------

SAMPLES = {
    "club-tools": [
        {"pos": 0, "name": "booth-loop", "label": "booth loop", "playmode": "startstop",
         "fx": "FILTER DROP",
         "desc": "2-bar 124 BPM percussion loop: kick, off-beat hats, clap, rim "
                 "accents. Seamless, made to be filtered."},
        {"pos": 1, "name": "air-sweep", "label": "air sweep", "playmode": "oneshot",
         "fx": "HIGH CUT",
         "desc": "Bright noise and shaker sweep rising into a high hat splash: a "
                 "high-frequency transition accent."},
        {"pos": 2, "name": "hey-shout", "label": "hey shout", "playmode": "oneshot",
         "fx": "ECHO THROW",
         "desc": "Synthesized vocal 'hey!' with a snare snap: short enough for clean "
                 "echo throws."},
        {"pos": 3, "name": "brake-loop", "label": "brake loop", "playmode": "startstop",
         "fx": "BRAKE DOWN",
         "desc": "2-bar 124 BPM groove with kick, bass and chord stabs: tonal and "
                 "rhythmic, so a speed change is clearly heard."},
    ],
    "late-transmission": [
        {"pos": 0, "name": "signal-voice", "label": "signal voice", "playmode": "oneshot",
         "fx": "CROSSFEED ECHO",
         "desc": "Breathy, synthesized two-vowel vocal phrase with a radio-band tone."},
        {"pos": 1, "name": "dub-skank", "label": "dub skank", "playmode": "startstop",
         "fx": "DUB FILTER",
         "desc": "2-bar 124 BPM dub phrase: sub bass, off-beat minor skank chords, "
                 "rimshots. Seamless."},
        {"pos": 2, "name": "dirty-hit", "label": "dirty hit", "playmode": "oneshot",
         "fx": "DIRTY CHANNEL",
         "desc": "Distorted industrial percussion accent: kick, metal plate and "
                 "noise burst."},
        {"pos": 3, "name": "spring-hit", "label": "spring hit", "playmode": "oneshot",
         "fx": "SPRING EXIT",
         "desc": "Short metallic tine and rimshot strike, built to excite the spring "
                 "reverb."},
    ],
}
