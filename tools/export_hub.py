#!/usr/bin/env python3
"""
Publish DJ BOOTH FX into the Unofficial TE FX-MIC Hub repo.

    python3 tools/export_hub.py /path/to/unofficial-TE-FX-mic-hub

Writes (and overwrites only these):
    dj-booth.html                                the collection page
    dj-booth/<pack>/config.json, 1-4.wav, fx/N-name.json   (previews, single-file
                                                 downloads and ND FX Maker sounds)
    dj-booth/previews/*.mp3                      the two preview demos
and replaces the "djbooth" entries in build.html's ND FX Maker catalog.

The three zips are linked straight from the GitHub repository's releases/
folder. Run tools/build.py and tools/render_previews.py first. The shared hub
CSS and scripts are read from the hub's own dream-eater.html so the page
always matches the site.
"""
import hashlib
import html
import json
import os
import re
import shutil
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from presets import PACKS, SAMPLES  # noqa: E402
from build import pack_presets, preset_json, slug, ROOT, ALL_ZIP  # noqa: E402

COLL = "dj-booth"
PAGE = "dj-booth.html"
REPO = "https://github.com/SammiBabe666/EP2350-DJ-booth-FX-pack"
RAW = REPO + "/raw/main/"
DESC = ("Two approaches to DJ performance and electronic mixing. Club Tools delivers "
        "practical filter sweeps, echo throws and sample-speed manipulation. Late "
        "Transmission explores cross-fed echoes, filtered delay, distortion and spring "
        "reverb for darker underground transitions.")
KEYS = {"club-tools": ("download-club-tools", "clubtools", "Download: Club Tools"),
        "late-transmission": ("download-late-transmission", "latetransmission",
                              "Download: Late Transmission")}
ALL_KEY = ("download-dj-booth", "djbooth", "Download: DJ Booth FX")
GLYPH = {"club-tools": "◐", "late-transmission": "≈"}
CLS = {"club-tools": "ct", "late-transmission": "lt"}
MODE = {"oneshot": "one‑shot", "startstop": "start/stop loop", "hold": "hold"}
USE = {"oneshot": "press grey to fire it once.",
       "startstop": "press grey to start the loop, again to stop.",
       "hold": "plays while you hold grey; let go to cut it."}
PREVIEWS = {"club-tools": ("club-tools-preview.mp3", "club tools loop"),
            "late-transmission": ("late-transmission-preview.mp3", "late transmission")}

e = html.escape


def lo(t):
    """Hub prose is lowercase. Keep code spans as written."""
    parts = re.split(r"(`[^`]*`)", t)
    return "".join(f"<code>{e(p[1:-1])}</code>" if p.startswith("`") else e(p.lower())
                   for p in parts)


def ver(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def kb(path):
    return f"{round(os.path.getsize(path) / 1024):,} kb"


def num(v):
    return f"{v:g}" if isinstance(v, (int, float)) else str(v)


def zip_url(name):
    return RAW + "releases/" + name + ".zip"


def zip_kb(name):
    return kb(os.path.join(ROOT, "releases", name + ".zip"))


# ---------------------------------------------------------------- artwork
def art_club(cls="art"):
    leds = "".join(
        f'<rect x="{x}" y="{208 - i * 11}" width="14" height="7" rx="1.5" '
        f'fill="{"#ff3b30" if i > 10 else "#f5d90a" if i > 8 else "#00d68f"}" '
        f'opacity="{1 if i < lvl else .16}"/>'
        for x, lvl in ((36, 9), (240, 11)) for i in range(13))
    knobs = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="13" fill="#1b1f1d" stroke="#2f3633"/>'
        f'<path d="M{cx} {cy} L{cx + 10 * a:.1f} {cy - 10 * b:.1f}" stroke="#e8f5ee" '
        f'stroke-width="2.4" stroke-linecap="round"/>'
        for cx, cy, a, b in ((105, 62, -.7, .7), (185, 62, .9, .4), (105, 104, 0, 1),
                             (185, 104, -.9, .4)))
    return (f'<svg class="{cls}" viewBox="0 0 290 290" role="img" aria-label="Club Tools '
            f'artwork: a DJ mixer channel with knobs, faders and a green level meter">'
            '<defs><linearGradient id="ctbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" '
            'stop-color="#151a18"/><stop offset="1" stop-color="#070908"/></linearGradient></defs>'
            '<rect width="290" height="290" rx="18" fill="url(#ctbg)"/>'
            '<rect x="22" y="22" width="246" height="246" rx="10" fill="none" stroke="#232a27"/>'
            f'{leds}{knobs}'
            '<rect x="98" y="134" width="14" height="86" rx="4" fill="#0c0f0e" stroke="#2f3633"/>'
            '<rect x="178" y="134" width="14" height="86" rx="4" fill="#0c0f0e" stroke="#2f3633"/>'
            '<rect x="91" y="150" width="28" height="13" rx="3" fill="#e8f5ee"/>'
            '<rect x="171" y="186" width="28" height="13" rx="3" fill="#e8f5ee"/>'
            '<rect x="88" y="238" width="114" height="10" rx="4" fill="#0c0f0e" stroke="#2f3633"/>'
            '<rect x="124" y="231" width="16" height="24" rx="3" fill="#00d68f"/>'
            '<text x="145" y="38" text-anchor="middle" font-family="ui-monospace,Menlo,monospace" '
            'font-size="8" fill="#00d68f" letter-spacing="1.5">CLUB TOOLS</text></svg>')


def art_late(cls="art"):
    arcs = "".join(
        f'<path d="M{145 - r} 170 A{r} {r} 0 0 1 {145 + r} 170" fill="none" stroke="#f2a81d" '
        f'stroke-opacity="{op:.2f}" stroke-width="1.6"/>'
        for r, op in [(r, 1 - r / 125) for r in range(18, 118, 12)])
    coil = "".join(f'<ellipse cx="{x}" cy="238" rx="5" ry="11" fill="none" stroke="#8a93b8" '
                   f'stroke-width="1.4"/>' for x in range(52, 240, 9))
    return (f'<svg class="{cls}" viewBox="0 0 290 290" role="img" aria-label="Late '
            f'Transmission artwork: amber radio waves over a dark spring reverb coil">'
            '<defs><radialGradient id="ltglow" cx=".5" cy=".6" r=".6"><stop offset="0" '
            'stop-color="#2a1d0c"/><stop offset="1" stop-color="#080a12"/></radialGradient></defs>'
            '<rect width="290" height="290" rx="18" fill="#080a12"/>'
            '<rect x="20" y="20" width="250" height="250" fill="url(#ltglow)"/>'
            f'{arcs}'
            '<circle cx="145" cy="170" r="8" fill="#ffbf3c"/>'
            '<line x1="145" y1="170" x2="145" y2="58" stroke="#ffbf3c" stroke-width="1" stroke-dasharray="2 5"/>'
            f'{coil}'
            '<line x1="40" y1="238" x2="250" y2="238" stroke="#3a4060" stroke-width="1"/>'
            '<rect x="20" y="20" width="250" height="250" fill="none" stroke="#1c2133"/>'
            '<text x="28" y="40" font-family="ui-monospace,Menlo,monospace" font-size="8" '
            'fill="#f2a81d" letter-spacing="1">04:20 · LATE TRANSMISSION</text></svg>')


def art_hero():
    def inner(svg, ren):
        s = svg.split('>', 1)[1].rsplit('</svg>', 1)[0]
        for a, b in ren:
            s = s.replace(f'id="{a}"', f'id="{b}"').replace(f'url(#{a})', f'url(#{b})')
        return s
    return ('<svg class="art" viewBox="0 0 290 290" role="img" aria-label="DJ Booth FX artwork: '
            'a green-lit mixer channel and an amber late-night transmission, split diagonally">'
            '<defs><clipPath id="djtl"><path d="M0 0H290L0 290Z"/></clipPath>'
            '<clipPath id="djbr"><path d="M290 0V290H0Z"/></clipPath></defs>'
            '<g clip-path="url(#djtl)">' + inner(art_club("x"), [("ctbg", "djbg")]) + '</g>'
            '<g clip-path="url(#djbr)">' + inner(art_late("x"), [("ltglow", "djglow")]) + '</g>'
            '<path d="M290 0L0 290" stroke="#f2f2ef" stroke-width="3"/></svg>')


ART = {"club-tools": art_club, "late-transmission": art_late}


# ---------------------------------------------------------------- page parts
def dl_attrs(key):
    a, _, t = key
    return f'data-goatcounter-click="{a}" data-goatcounter-title="{t}"'


def mod_code(p, kind):
    m = p.get(kind)
    if not m:
        return ""
    row = p["chain"][m["row"]]
    fx, prm = row["effect"].lower(), m["param"]
    base = row.get(prm)
    if kind == "lfo":
        return f"{fx} {prm} ±{num(m['depth'])} · {m['shape']} · speed {num(m['speed'])}"
    return f"{fx} {prm} {num(base)} → {num(round(base + m['depth'], 4))}"


def fx_file(pack_key, p):
    return f"{COLL}/{PACKS[pack_key]['slug']}/fx/{p['slot']}-{slug(p['name'])}.json"


def preset_card(p, pack_key, rel):
    once = '<span class="once">1×</span>'
    chips = '<span class="arr">→</span>'.join(
        f'<span class="chip">{i} {x["effect"].lower()}'
        f'{once if x["effect"] in ("DELAY", "REVERB", "HARMONY", "SSB") else ""}'
        f'</span>' for i, x in enumerate(p["chain"]))
    rows = "".join(
        f'<tr><td>{i}</td><td>{x["effect"].lower()}</td><td>'
        + (", ".join(f"{k} {num(v)}" for k, v in x.items() if k != "effect")
           or "defaults (plays the samples)") + "</td></tr>"
        for i, x in enumerate(p["chain"]))
    fxf = fx_file(pack_key, p)
    lfo = (f'<dt>lfo</dt><dd>{lo(p["lfo_text"])}<code>{e(mod_code(p, "lfo"))}</code></dd>'
           if p.get("lfo") else f'<dt>lfo</dt><dd class="mute">{lo(p["lfo_text"])}</dd>')
    return (
        f'<article class="preset" id="{slug(p["name"])}">'
        f'<header><span class="slot"><span class="btn orange"></span>fx {p["slot"]}</span>'
        f'<span class="tag">{e(PACKS[pack_key]["title"].lower())}</span></header>'
        f'<h3>{e(p["name"].lower())}</h3><p class="desc">{lo(p["purpose"])}</p><dl>'
        f'<dt>sound</dt><dd>{lo(p["sonic"])}</dd>'
        f'<dt>handle</dt><dd>{lo(p["handle_text"])}<code>{e(mod_code(p, "handle"))}</code></dd>'
        f'<dt>shake</dt><dd>{lo(p["shake_text"])}<code>{e(mod_code(p, "shake"))}</code></dd>'
        f'{lfo}'
        f'<dt>how</dt><dd>{lo(p["limits"])}</dd>'
        f'<dt>try</dt><dd>{lo(p["live"])}</dd>'
        f'<dt>use on</dt><dd>{lo(p["sources"])}</dd>'
        f'</dl><div class="chain">{chips}</div>'
        f'<details><summary>technical · every parameter · handle min / mid / max</summary>'
        f'<table class="mini"><tr><th>row</th><th>effect</th><th>settings</th></tr>{rows}</table>'
        f'<table class="mini"><tr><th>handle</th><th>what you hear</th></tr>'
        f'<tr><td>0%</td><td>{lo(p["handle_min"])}</td></tr>'
        f'<tr><td>50%</td><td>{lo(p["handle_mid"])}</td></tr>'
        f'<tr><td>100%</td><td>{lo(p["handle_max"])}</td></tr></table>'
        f'<p class="mute">preset <code>pos {p["slot"] - 1}</code> · trigger row 0 · samples run '
        f'through this chain (sample is row 0) · '
        f'<a href="{fxf}?v={ver(os.path.join(rel, fxf))}" download>this fx as json ↓</a></p>'
        f'</details></article>')


def sample_card(pack_key, s, rel):
    pslug = PACKS[pack_key]["slug"]
    f = f"{COLL}/{pslug}/{s['pos'] + 1}.wav"
    path = os.path.join(rel, f)
    with wave.open(path) as w:
        dur = w.getnframes() / w.getframerate()
        sr = w.getframerate()
    v = ver(path)
    return (
        f'<div class="sound smp" id="{s["name"]}"><button class="play" data-src="{f}?v={v}" '
        f'aria-label="play {e(s["label"])}"><span class="tri"></span></button>'
        f'<div class="sinfo"><div class="sname"><span class="btn white"></span>{s["pos"] + 1} · '
        f'<b>{e(s["label"])}</b><span class="mode">{MODE[s["playmode"]]}</span></div>'
        f'<div class="sdesc">{lo(s["desc"])}</div><div class="sdesc"><span class="mute">use:</span> '
        f'{USE[s["playmode"]]} made for <b>{e(s["fx"].lower())}</b>.</div><div class="bar"><i></i></div>'
        f'<div class="spec">{dur:.2f} s · wav · {sr / 1000:g} khz · 16‑bit · mono · {kb(path)} '
        f'<a href="{f}?v={v}" download="{pslug}-{s["pos"] + 1}-{s["name"]}.wav">download ↓</a>'
        f'</div></div></div>')


def preview_player(pack_key, rel, style=""):
    fn, label = PREVIEWS[pack_key]
    f = f"{COLL}/previews/{fn}"
    return (f'<div class="sound"{style}><button class="play" data-src="{f}?v={ver(os.path.join(rel, f))}" '
            f'aria-label="play preview {e(label)}"><span class="tri"></span></button>'
            f'<div class="sinfo"><div class="sname">preview · <b>{e(label)}</b></div>'
            f'<div class="bar"><i></i></div></div></div>')


def pack_section(i, pack_key, rel):
    pk = PACKS[pack_key]
    cfg = f"{COLL}/{pk['slug']}/config.json"
    presets = "".join(preset_card(p, pack_key, rel) for p in pack_presets(pack_key))
    samples = "".join(sample_card(pack_key, s, rel) for s in SAMPLES[pack_key])
    return (
        f'<section class="pack {CLS[pack_key]}" id="{pk["slug"]}">'
        f'<div class="packhead"><div class="phead2"><div>'
        f'<div class="eyebrow">pack {i} of 2 · {e(pk["genre"].lower())}</div>'
        f'<h2>{e(pk["title"].lower())}</h2>'
        f'<p class="cline">{e(pk["tagline"].lower())}</p>'
        f'<p class="lead">{lo(pk["description"])}</p>'
        f'<p class="ident">{lo(pk["identity"])}</p>'
        f'<div class="cta"><a class="button primary" href="{zip_url(pk["zip"])}" '
        f'{dl_attrs(KEYS[pack_key])}>download {e(pk["title"].lower())} ({zip_kb(pk["zip"])}) ↓</a>'
        f'<a class="button" href="{cfg}?v={ver(os.path.join(rel, cfg))}" '
        f'download="{pk["slug"]}-config.json">config.json ↓</a>'
        f'<a class="button" href="{REPO}/tree/main/{pk["folder"]}">github ↗</a></div>'
        f'<p class="note" data-dlwrap hidden><b data-dl="{KEYS[pack_key][1]}">0</b> lifetime downloads</p></div>'
        f'{ART[pack_key]("packart")}</div></div>'
        f'{preview_player(pack_key, rel, " style=\"margin:14px 0 4px\"")}'
        f'<h4>clean + the four fx · orange button</h4>'
        f'<div class="callout"><span class="btn orange"></span><b>clean</b> is the orange button\'s '
        f'built‑in no‑effect position: your completely unaffected mic. fx 1–4 below are presets '
        f'<code>pos 0–3</code>, and each one rests close to clean until you move the handle.</div>'
        f'<div class="presets">{presets}</div>'
        f'<h4>the four samples · white button picks, grey plays</h4>'
        f'<div class="samples">{samples}</div>'
        f'<p class="note">every chain starts with <code>SAMPLE</code>, so each sound runs through '
        f'whichever fx is active. each sample was made for one fx, but they all work with all four.</p></section>')


def overview_card(pack_key, rel):
    pk = PACKS[pack_key]
    items = "".join(f'<li>{e(p["name"].lower())}</li>' for p in pack_presets(pack_key))
    return (
        f'<article class="{CLS[pack_key]} card">{ART[pack_key]("cardart")}'
        f'<div class="cat">{e(pk["genre"].lower())}</div>'
        f'<h3>{GLYPH[pack_key]} {e(pk["title"].lower())}</h3>'
        f'<p class="ctag">{e(pk["tagline"].lower())}</p>'
        f'<p class="cdesc">{lo(pk["description"].split(". Every")[0].rstrip(".") + ".")}</p>'
        f'<ul>{items}</ul><div class="count">4 fx · 4 samples · {e(pk["role"])}</div>'
        f'<div class="cta"><a class="button primary" href="{zip_url(pk["zip"])}" '
        f'{dl_attrs(KEYS[pack_key])}>download ↓</a>'
        f'<a class="button" href="#{pk["slug"]}">view details →</a></div></article>')


PAGE_CSS = """
.pack{scroll-margin-top:70px}.preset{scroll-margin-top:80px}
.packhead{border-radius:18px;padding:26px 26px 22px;margin-bottom:6px;position:relative;overflow:hidden}
.phead2{display:grid;grid-template-columns:minmax(0,1fr) 200px;gap:28px;align-items:center}
.packart{width:100%;max-width:200px;border-radius:14px;display:block;justify-self:end}
.cardart{width:100%;height:auto;border-radius:12px;display:block;margin-bottom:14px}
.tag{font:11px var(--mono);color:var(--o);margin-left:auto}
.preset h3{margin:0 0 2px;text-transform:lowercase}
.samples{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:6px}
.smp{margin:0;background:var(--paper);border:1px solid var(--line);scroll-margin-top:80px}
.spec{font:11px var(--mono);color:var(--mute);margin-top:8px}.spec a{color:var(--o);margin-left:6px;white-space:nowrap}
.ovw{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:22px}
.ovw .card{border-radius:18px;padding:18px;display:flex;flex-direction:column}
.ovw .card h3{margin:6px 0 2px;text-transform:lowercase}.ovw .cat{font:11px var(--mono);opacity:.8}
.ovw .ctag{font:12px var(--mono);margin:0 0 8px}.ovw .cdesc{font-size:14px;margin:0 0 10px}
.ovw ul{list-style:none;padding:0;margin:0 0 10px;font:12px/1.9 var(--mono)}.ovw li::before{content:"— "}
.ovw .count{font:12px var(--mono);opacity:.75;margin-bottom:14px}.ovw .cta{margin-top:auto}
.ovw .button{padding:10px 14px;font-size:12px}
.ident{font:12px var(--mono);margin:0 0 14px}
.docs h3{margin-top:30px}.docs p,.docs li{font-size:14.5px;max-width:760px}
.docs ul{padding-left:20px}.docs li{margin:4px 0}
.fileslist td:last-child{white-space:nowrap}.fileslist a{color:var(--o)}
.prevrow{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:16px}.prevrow .sound{margin:0}
@media(max-width:980px){.samples,.ovw,.prevrow{grid-template-columns:minmax(0,1fr)!important}}
@media(max-width:700px){.phead2{grid-template-columns:minmax(0,1fr)}.packart{justify-self:start;max-width:160px}}
@media(max-width:560px){.packhead{padding:20px 16px 18px}.tag{display:none}}
.btn.orange{background:#ff5a1f!important}
/* CLUB TOOLS: mixer black, signal green */
.ct{--o:#00a86b}
.ct .packhead{background:#0c0f0e radial-gradient(70% 90% at 90% 0%,rgba(0,214,143,.22),transparent 60%);color:#e8f5ee;border:1px solid #000}
.ct .packhead .eyebrow,.ct .packhead .note{color:#8fb3a3}.ct .packhead .lead{color:#d5e6dd}
.ct .packhead .cline,.ct .packhead .ident{color:#00d68f;font-weight:600}
.ct .packhead .button:not(.primary){border-color:#e8f5ee;color:#e8f5ee}.ct .packhead .button.primary{background:#00d68f;border-color:#00d68f;color:#06120c}
.ct .chip{background:#0c0f0e;color:#00d68f}.ct .preset{border-top:3px solid #00d68f}
.ovw .ct.card{background:#0c0f0e radial-gradient(70% 90% at 90% 0%,rgba(0,214,143,.22),transparent 60%);color:#e8f5ee}
.ovw .ct .cat,.ovw .ct .ctag,.ovw .ct li::before{color:#00d68f}
.ovw .ct .button{border-color:#e8f5ee;color:#e8f5ee}.ovw .ct .button.primary{background:#00d68f;border-color:#00d68f;color:#06120c}
/* LATE TRANSMISSION: night blue, amber signal */
.lt{--o:#c27c00}
.lt .packhead{background:#080a12 radial-gradient(70% 90% at 85% 10%,rgba(242,168,29,.22),transparent 60%);color:#ece6da;border:1px solid #000}
.lt .packhead::before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 2px,transparent 2px 9px);pointer-events:none}
.lt .packhead>*{position:relative}
.lt .packhead .eyebrow,.lt .packhead .note{color:#8a93b8}.lt .packhead .lead{color:#d8d2c6}
.lt .packhead .cline,.lt .packhead .ident{color:#f2a81d;font-weight:600}
.lt .packhead .button:not(.primary){border-color:#ece6da;color:#ece6da}.lt .packhead .button.primary{background:#f2a81d;border-color:#f2a81d;color:#1a1204}
.lt .chip{background:#080a12;color:#f2a81d}.lt .preset{border-top:3px solid #f2a81d}
.ovw .lt.card{background:#080a12 radial-gradient(70% 90% at 85% 10%,rgba(242,168,29,.22),transparent 60%);color:#ece6da}
.ovw .lt .cat,.ovw .lt .ctag,.ovw .lt li::before{color:#f2a81d}
.ovw .lt .button{border-color:#ece6da;color:#ece6da}.ovw .lt .button.primary{background:#f2a81d;border-color:#f2a81d;color:#1a1204}
.art{width:100%;max-width:290px;justify-self:center;border-radius:18px;display:block}
"""


def docs_section(disk_ct, disk_lt):
    return f"""
<section class="docs" id="docs"><div class="secnum">03</div><h2>documentation</h2>
<p class="lead">built against teenage engineering's <a href="https://teenage.engineering/guides/ep-2350">official ep–2350 guide ↗</a>. full source, scripts and the validator are in the <a href="{REPO}">github repository ↗</a>.</p>
<h3 id="install">install a pack</h3>
<ol class="steps">
<li><b>update first.</b> get the latest ep–2350 firmware from teenage.engineering/downloads. reloading a config by ejecting needs firmware 1.0.5 or newer.</li>
<li><b>download</b> a pack and unzip it. each pack zip is one folder with exactly five files: <span class="files">config.json</span> and <span class="files">1.wav</span>–<span class="files">4.wav</span>.</li>
<li><b>open the fx‑mic.</b> remove the lower lid, connect usb‑c to your computer and press the handle to power it on. the <span class="files">fx-mic disk</span> drive appears.</li>
<li><b>back up</b> the files already on the drive by copying them to a folder on your computer. this is how you restore your original configuration later.</li>
<li><b>copy</b> the pack's five files to the <b>root</b> of the drive, replacing what's there. copy the files, not the folder. on a mac, run <code>dot_clean "/Volumes/fx-mic disk"</code> before ejecting.</li>
<li><b>eject</b> the drive. the mic restarts and loads the pack.</li>
<li><b>play it.</b> orange: clean → 1 → 2 → 3 → 4. white picks a sound, grey plays it. push the handle, shake the mic.</li>
</ol>
<div class="callout"><b>config.json on its own?</b> the config names <span class="files">1.wav</span>–<span class="files">4.wav</span>, so four wavs with those names must be on the drive too: this pack's, or your own.</div>
<h3>restore your original configuration</h3>
<p>copy your backup from step 4 back to the root of the drive, replacing the pack, and eject. teenage engineering doesn't publish a factory config file or a factory‑reset procedure, so your backup is the way back: keep it.</p>
<h3>troubleshooting</h3>
<div class="tablewrap"><table><tr><th>problem</th><th>fix</th></tr>
<tr><td><b>won't start after copying</b></td><td>connect it and hold <b>white + grey</b> while it powers on. the unit skips the config so you can fix or replace the file.</td></tr>
<tr><td><b>white button plays horn / applause</b></td><td>the wavs didn't copy: those are the internal sounds. copy all five files again.</td></tr>
<tr><td><b>brake down does nothing</b></td><td>it slows <b>samples</b>, not the live mic. start the brake loop (white to slot 4, then grey) and push the handle.</td></tr>
<tr><td><b>echoes off‑tempo</b></td><td>delays are set for 124 bpm and free‑running. change the delay <code>time</code>: 60 ÷ bpm × 0.75 for a dotted 8th, ÷ 2 for an 8th.</td></tr>
<tr><td><b>dirty channel too loud</b></td><td>the output is line level with no limiter. set the volume knob under the lid with the handle fully pushed.</td></tr></table></div>
<h3 id="controls">the controls with these packs</h3>
<div class="tablewrap"><table><tr><th>control</th><th>what it does</th></tr>
<tr><td><span class="btn orange"></span><b>orange button</b></td><td>cycles <b>clean (no effect)</b> → fx 1 → fx 2 → fx 3 → fx 4.</td></tr>
<tr><td><span class="btn white"></span><b>white button</b></td><td>selects sample slot 1–4.</td></tr>
<tr><td><span class="btn grey"></span><b>grey button</b></td><td>plays the selected sample: <b>one‑shot</b> once, <b>start/stop</b> loops until pressed again.</td></tr>
<tr><td><b>handle</b></td><td>the main move of each fx: filter, thin‑out, echo throw, brake, cross‑feed, dub filter, drive, spring wash.</td></tr>
<tr><td><b>shake</b></td><td>a momentary accent on top: resonance bump, filter snap, feedback spike, pitch dip, drive slam, spring boing.</td></tr>
<tr><td><b>lfo</b></td><td>only where it helps: slow movement on crossfeed echo's repeats and dub filter's cutoff.</td></tr></table></div>
<h3>how to perform these packs</h3>
<ul>
<li>every preset rests close to clean: leave it on and only push when you need the move.</li>
<li>club tools puts dj‑mixer moves on the mic&#x27;s own sound: filter drop into a breakdown, high cut over a bass swap, echo throw on the last word, brake down to end a track.</li>
<li>late transmission is for the darker hours: cross‑fed echoes for bridges, dub filter for long blends, dirty channel for the hype, spring exit to leave.</li>
<li>shake is punctuation: one wrist flick on the beat before a drop.</li>
</ul>
<h3 id="compat">hardware compatibility</h3>
<ul><li>teenage engineering <b>ep–2350 fx‑mic</b>, latest firmware recommended; eject‑to‑reload needs 1.0.5+.</li>
<li>uses only documented effects and parameters: <code>SAMPLE</code> (incl. speed and pitch), <code>LOWPASS</code>, <code>HIGHPASS</code>, <code>EQUALISER</code>, <code>DIST</code>, <code>DELAY</code>, <code>REVERB</code> (incl. spring‑mix). no <code>BUS</code> routing or other undocumented keys.</li>
<li><code>DELAY</code> and <code>REVERB</code> appear at most once per chain (marked <span class="once">1×</span>).</li>
<li>no beat‑repeat, looper, granular, compressor or tempo sync: the ep–2350 doesn't have them, so nothing here pretends to.</li></ul>
<h3 id="specs">technical specifications</h3>
<div class="tablewrap"><table><tr><th>item</th><th>club tools</th><th>late transmission</th></tr>
<tr><td><b>samples</b></td><td colspan="2">wav pcm · 22,050 hz · 16‑bit · mono · synthesized from scratch (deterministic, fixed seed) · no teenage engineering factory sounds</td></tr>
<tr><td><b>levels</b></td><td colspan="2">peaks −3 dbfs, tpdf dither, loops are two bars at 124 bpm and repeat without a click</td></tr>
<tr><td><b>disk payload</b></td><td>{disk_ct}</td><td>{disk_lt}</td></tr>
<tr><td><b>tempo</b></td><td colspan="2">delay times set from 124 bpm: 8th 0.242 s, dotted 8th 0.363 s · free‑running, not synced</td></tr>
<tr><td><b>feedback</b></td><td colspan="2">no delay feedback can exceed 0.80, even with handle, shake and lfo combined, so echoes always decay.</td></tr>
<tr><td><b>modulation</b></td><td colspan="2">every reachable value stays in range under the worst case: lfo treated as bipolar, handle + shake + lfo summed on a shared parameter.</td></tr></table></div>
<h3 id="limits">limitations</h3>
<div class="tablewrap"><table><tr><th>effect</th><th>ep–2350 limitation</th><th>what this collection does</th></tr>
<tr><td><b>filter drop</b></td><td>lowpass has only cutoff</td><td>a narrow eq peak supplies the resonant bump (fixed frequency, not tracking the cutoff).</td></tr>
<tr><td><b>brake down</b></td><td>can't slow live input</td><td>rides the documented <code>SAMPLE</code> speed, so it brakes the triggered sample. not a turntable motor model.</td></tr>
<tr><td><b>crossfeed echo</b></td><td>mono output on many setups</td><td>cross‑feed is heard as density and movement rather than ping‑pong.</td></tr>
<tr><td><b>dirty channel</b></td><td>no parallel routing used, no limiter</td><td>dist mix tops out at 0.75 so the clean voice stays in.</td></tr>
<tr><td><b>all echoes</b></td><td>no tempo sync</td><td>124 bpm values; change delay <code>time</code> for other tempos.</td></tr></table></div>
<h3 id="confirm">to confirm on hardware</h3>
<p>these packs pass static validation (below). <b>they haven't been played on a physical ep–2350 yet.</b> the official guide doesn't specify these, so values were chosen to be safe under either reading:</p>
<ul>
<li><b>delay <code>time</code></b> read as seconds; <b>lfo speed</b> as cycles per second.</li>
<li><b>sample speed 1.0</b> taken as normal playback, and whether speed also changes pitch (the brake loop works either way).</li>
<li><b>lfo polarity</b> treated as bipolar, so either reading stays in range.</li>
</ul>
<h3 id="validation">validation</h3>
<p>checked by <code>tools/validate.py</code> in the source repo: strict json, exactly four presets at <code>pos 0–3</code>, documented effect and parameter names only, every value and every modulated value in range, delay/reverb once per chain, sample block at row 0 with the trigger on it, valid handle/shake/lfo targets, no duplicate chains, samples named 1–4.wav in an accepted format, and the disk payload within ≈1 mb. the same rules as this hub's <span class="nd">ND FX Maker</span>, where all eight fx and sounds are available.</p>
<p class="note">the two previews are offline renders of the pack samples through software models of each fx move, made to show what each tool is for. the mic's own sound will differ.</p>
</section>"""


def downloads_section(rel):
    rows = [f'<tr><td><b>complete collection</b></td><td>both packs in separate folders, '
            f'documentation, licence</td><td><a href="{zip_url(ALL_ZIP)}" {dl_attrs(ALL_KEY)}>'
            f'zip · {zip_kb(ALL_ZIP)} ↓</a></td></tr>']
    for k, pk in PACKS.items():
        rows.append(f'<tr><td><b>{e(pk["title"].lower())}</b></td><td>config.json and 1–4.wav: the '
                    f'five files to copy to the mic</td><td><a href="{zip_url(pk["zip"])}" '
                    f'{dl_attrs(KEYS[k])}>zip · {zip_kb(pk["zip"])} ↓</a></td></tr>')
    for k, pk in PACKS.items():
        c = f"{COLL}/{pk['slug']}/config.json"
        rows.append(f'<tr><td>{e(pk["title"].lower())} config</td><td>the pack\'s config.json on its own</td>'
                    f'<td><a href="{c}?v={ver(os.path.join(rel, c))}" download="{pk["slug"]}-config.json">'
                    f'json ↓</a></td></tr>')
    for k, (fn, label) in PREVIEWS.items():
        f = f"{COLL}/previews/{fn}"
        rows.append(f'<tr><td>preview · {e(label)}</td><td>rendered demo of the pack</td>'
                    f'<td><a href="{f}?v={ver(os.path.join(rel, f))}" download>mp3 · {kb(os.path.join(rel, f))} ↓</a></td></tr>')
    for fn, what in [("FX-Reference.md", "all 8 fx in depth: chain, parameters, handle min/mid/max, shake, limits"),
                     ("Installation.md", "install, restore, troubleshooting"),
                     ("Sample-Inventory.md", "the eight samples and how they were made"),
                     ("Design-Notes.md", "hardware research, effect order, safety margins, qc checklist")]:
        rows.append(f'<tr><td>{e(fn.rsplit(".", 1)[0].lower().replace("-", " "))}</td><td>{what}</td>'
                    f'<td><a href="{REPO}/blob/main/documentation/{fn}">github ↗</a></td></tr>')
    rows.append(f'<tr><td>licence</td><td>cc by 4.0 for sounds, presets and docs · mit for scripts</td>'
                f'<td><a href="{REPO}/blob/main/LICENSE">github ↗</a></td></tr>')
    return (f'<section id="downloads"><div class="secnum">04</div><h2>downloads</h2>'
            f'<p class="lead">the zips come straight from the <a href="{REPO}">github repository ↗</a>. '
            f'free for any music, including commercial releases: credit "<span class="nd">Nola Drift</span>".</p>'
            f'<div class="tablewrap"><table class="fileslist"><tr><th>file</th><th>what\'s inside</th><th></th></tr>'
            f'{"".join(rows)}</table></div><p class="note">single samples and single fx: use the download links on '
            f'each sample and in each fx\'s "technical" panel above.</p></section>')


def write_page(hub):
    src = open(os.path.join(hub, "dream-eater.html")).read()
    head_css = src[src.index("<style>"):src.index('<style id="dream-eater">')]
    tail = src[src.index("<script>\nlet cur=null;"):]
    pz = {k: os.path.join(hub, COLL, PACKS[k]["slug"]) for k in PACKS}

    def disk(k):
        b = sum(-(-os.path.getsize(os.path.join(pz[k], f)) // 4096) * 4096
                for f in ["config.json"] + [f"{i}.wav" for i in range(1, 5)])
        return f"{b:,} bytes in 4 kb blocks ({b / 983616:.0%} of the safe ≈1 mb)"

    zall_link = zip_url(ALL_ZIP)
    aside = ['<a href="#overview"><span class="n">00</span>overview</a>']
    for i, (k, pk) in enumerate(PACKS.items(), 1):
        aside.append(f'<a class="h" href="#{pk["slug"]}"><span class="n">0{i}</span>{e(pk["title"].lower())}</a>')
        aside += [f'<a href="#{slug(p["name"])}">{e(p["name"].lower())}</a>' for p in pack_presets(k)]
    aside += ['<a class="h" href="#docs"><span class="n">03</span>documentation</a>',
              '<a href="#install">install</a>', '<a href="#controls">controls</a>',
              '<a href="#compat">compatibility</a>', '<a href="#specs">specifications</a>',
              '<a href="#limits">limitations</a>',
              '<a href="#confirm">to confirm on hardware</a>', '<a href="#validation">validation</a>',
              '<a class="h" href="#downloads"><span class="n">04</span>downloads</a>']
    cmp_rows = (
        '<tr><td><b>fx</b></td>' + "".join(
            f'<td>{" · ".join(e(p["name"].lower()) for p in pack_presets(k))}</td>' for k in PACKS) + '</tr>'
        '<tr><td><b>samples</b></td>' + "".join(
            f'<td>{" · ".join(e(s["label"]) for s in SAMPLES[k])}</td>' for k in PACKS) + '</tr>'
        '<tr><td><b>processing</b></td><td>lowpass, highpass, delay, sample speed</td><td>delay cross‑feed, delay + lowpass, dist + eq, spring reverb</td></tr>'
        '<tr><td><b>handle feel</b></td><td>dj‑mixer moves: filter, thin, throw, brake</td><td>character: cross‑feed, dub filter, grit, spring wash</td></tr>'
        '<tr><td><b>shake feel</b></td><td>quick accents</td><td>surges, slams and boings</td></tr>'
        '<tr><td><b>start here if…</b></td><td>you want practical transitions</td><td>you want darker, underground transitions</td></tr>')
    body = f"""<body>
<div class="top"><a class="logo" href="./"><span class="dot"></span><span class="nd">Nola Drift</span> · fx‑mic hub</a>
<nav><a href="./">← all collections</a><a href="#club-tools">club tools</a><a href="#late-transmission">late transmission</a><a href="#docs">docs</a><a href="./#help">not working?</a><a class="dl" href="{zall_link}" {dl_attrs(ALL_KEY)}>download ↓</a><a class="coffee" href="https://buymeacoffee.com/sammibabe666" target="_blank" rel="noopener" aria-label="buy me a coffee" data-goatcounter-click="buy-me-a-coffee" data-goatcounter-title="Buy me a coffee">☕<span class="ctext"> buy me a coffee</span></a></nav></div>
<div class="wrap"><aside>
{chr(10).join(aside)}
</aside><main>
<div class="hero" id="overview"><div>
<div class="eyebrow">collection 8 · unofficial fx packs for the ep–2350 fx‑mic</div>
<h1>dj booth<br><em>fx.</em></h1>
<p class="cline" style="font:14px var(--mono);color:var(--o);margin:0 0 12px">control the room. shape the moment.</p>
<p class="lead">{lo(DESC)}</p>
<div class="stats"><div><b>2</b>packs</div><div><b>8</b>effects</div><div><b>8</b>original samples</div><div><b>free</b>commercial use</div><div data-dlwrap hidden><b data-dl="djboothall">0</b>lifetime downloads</div></div>
<div class="cta"><a class="button primary" href="{zall_link}" {dl_attrs(ALL_KEY)}>download the complete collection ({zip_kb(ALL_ZIP)}) ↓</a><a class="button" href="#docs">install guide</a><a class="button" href="{REPO}">github ↗</a></div>
<p class="note">by <span class="nd">Nola Drift</span> · original synthesized sounds, free for any music including commercial releases · unofficial, not made or endorsed by teenage engineering.</p>
</div>{art_hero()}</div>

<section style="padding-top:40px"><div class="secnum">00</div><h2>two packs, one booth</h2>
<p class="lead">club tools is the practical side: the filter, echo and sample moves a dj reaches for in every set. late transmission is the last hour: cross‑fed echoes, dub filtering, grit and spring reverb for darker transitions. each pack has four fx and four samples. one pack lives on the mic at a time.</p>
<div class="prevrow">{preview_player("club-tools", hub)}{preview_player("late-transmission", hub)}</div>
<div class="ovw">{overview_card("club-tools", hub)}{overview_card("late-transmission", hub)}</div>
<div class="tablewrap" style="margin-top:18px"><table class="cmp"><tr><th></th><th>club tools</th><th>late transmission</th></tr>
{cmp_rows}</table></div>
</section>

{pack_section(1, "club-tools", hub)}
{pack_section(2, "late-transmission", hub)}
{docs_section(disk("club-tools"), disk("late-transmission"))}

{downloads_section(hub)}

<div class="callout" style="margin-top:34px"><b>not working?</b> the hub has a <a href="./#help">troubleshooting guide</a> for the most common problems: the drive not showing up, the mic not starting, "not enough disk space", built‑in sounds playing instead of the pack, and more.</div>
<div class="support"><p><b>these packs are free, forever.</b> if they found a place in your sets, you can say thanks with a coffee. 🖤</p><a class="button" href="https://buymeacoffee.com/sammibabe666" target="_blank" rel="noopener" data-goatcounter-click="buy-me-a-coffee" data-goatcounter-title="Buy me a coffee">☕ buy me a coffee</a></div>
<div class="brandfoot"><img src="media/nola_drift_logo.png" alt="Nola Drift" width="900" height="569" loading="lazy"></div>
<footer><span class="nd">Nola Drift</span> · <a href="./">fx‑mic hub</a> · <a href="{REPO}">dj booth fx on github</a> · <a href="https://teenage.engineering/guides/ep-2350">official ep–2350 guide</a><br>
unofficial fan project. ep–2350 and fx‑mic are products of teenage engineering. these packs are not made, endorsed or supported by them.<br><a href="https://buymeacoffee.com/sammibabe666" data-goatcounter-click="buy-me-a-coffee" data-goatcounter-title="Buy me a coffee">☕ buy me a coffee</a></footer>
</main></div>
"""
    head = (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
        'content="width=device-width,initial-scale=1">\n<title>dj booth fx · Nola Drift fx‑mic hub</title>\n'
        '<meta name="description" content="DJ BOOTH FX for the FX-MIC: Club Tools and Late '
        'Transmission. 8 DJ performance effects, 8 original samples, previews, downloads and full '
        'documentation. Unofficial.">\n'
        "<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'"
        "%3E%3Ccircle cx='8' cy='8' r='7' fill='%2300d68f'/%3E%3C/svg%3E\">\n"
        f'{head_css}<style id="dj-booth">{PAGE_CSS}</style></head>')
    with open(os.path.join(hub, PAGE), "w") as f:
        f.write(head + body + tail)


# ---------------------------------------------------------------- assets
def copy_assets(hub):
    base = os.path.join(hub, COLL)
    shutil.rmtree(base, ignore_errors=True)
    for k, pk in PACKS.items():
        d = os.path.join(base, pk["slug"])
        os.makedirs(os.path.join(d, "fx"))
        for fn in ["config.json"] + [f"{i}.wav" for i in range(1, 5)]:
            shutil.copy(os.path.join(ROOT, pk["folder"], fn), os.path.join(d, fn))
        for p in pack_presets(k):
            with open(os.path.join(hub, fx_file(k, p)), "w") as f:
                json.dump(preset_json(p), f, indent=2)
                f.write("\n")
    os.makedirs(os.path.join(base, "previews"))
    for fn, _ in PREVIEWS.values():
        shutil.copy(os.path.join(ROOT, "previews", fn), os.path.join(base, "previews", fn))


def update_builder(hub):
    path = os.path.join(hub, "build.html")
    src = open(path).read()
    m = re.search(r'(<script id="catalog" type="application/json">)(.*?)(</script>)', src, re.S)
    cat = json.loads(m.group(2))
    cat["collections"] = [c for c in cat["collections"] if c["id"] != "djbooth"] + [{
        "id": "djbooth", "name": "dj booth fx", "glyph": "◐", "color": "#00a86b",
        "page": PAGE, "commercial": True}]
    cat["fx"] = [f for f in cat["fx"] if f["c"] != "djbooth"]
    cat["sounds"] = [s for s in cat["sounds"] if s["c"] != "djbooth"]
    for pi, (k, pk) in enumerate(PACKS.items()):
        for fi, p in enumerate(pack_presets(k)):
            pj = preset_json(p)
            cat["fx"].append({
                "id": f"djbooth{pi}f{fi}", "c": "djbooth", "pack": pk["title"].lower(),
                "name": p["name"].lower(),
                "desc": f"{p['purpose']} Handle: {p['handle_text']} Shake: {p['shake_text']}",
                "chain": [x["effect"].lower() for x in p["chain"]], "sfirst": True,
                "preset": {kk: pj[kk] for kk in ("name", "list", "handle", "shake", "lfo", "trigger")
                           if kk in pj},
                "bad": []})
        for si, s in enumerate(SAMPLES[k]):
            url = f"{COLL}/{pk['slug']}/{s['pos'] + 1}.wav"
            with wave.open(os.path.join(hub, url)) as w:
                dur, sr = round(w.getnframes() / w.getframerate(), 2), w.getframerate()
            cat["sounds"].append({"id": f"djbooth{pi}s{si}", "c": "djbooth", "pack": pk["title"].lower(),
                                  "name": s["label"], "url": url,
                                  "bytes": os.path.getsize(os.path.join(hub, url)),
                                  "dur": dur, "sr": sr, "mode": s["playmode"]})
    new = json.dumps(cat, ensure_ascii=False, separators=(",", ":"))
    src = src[:m.start(2)] + new + src[m.end(2):]
    open(path, "w").write(src)
    return len(cat["fx"]), len(cat["sounds"]), len(cat["collections"])


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    hub = os.path.abspath(sys.argv[1])
    if not os.path.exists(os.path.join(hub, "dream-eater.html")):
        sys.exit("that doesn't look like the hub repo")
    copy_assets(hub)
    write_page(hub)
    nfx, nsnd, ncoll = update_builder(hub)
    print(f"hub updated: {PAGE}, {COLL}/, ND FX Maker catalog now {nfx} fx / {nsnd} sounds / {ncoll} collections")


if __name__ == "__main__":
    main()
