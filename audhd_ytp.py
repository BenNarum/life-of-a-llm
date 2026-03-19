#!/usr/bin/env python3
"""
UNMASKED: A YouTube Poop About High-Functioning AuDHD
======================================================
What is it like to be high-functioning AuDHD?

Like being a supercomputer running Windows Vista
with a sticky spacebar, no charger, and 47 tabs open —
but you're also somehow the most passionate person
in any room you walk into.

Requires: ffmpeg
"""

import subprocess
import sys
import os
from pathlib import Path

WORK  = Path("ytp_audhd_work")
FINAL = "audhd_ytp_final.mp4"
W, H, FPS = 1280, 720, 30
WORK.mkdir(parents=True, exist_ok=True)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ─── Core helpers ──────────────────────────────────────────────

_scenes = []
_n = [0]

def ff(*args, check=True):
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + [str(a) for a in args]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode != 0:
        print(f"\n[FFmpeg Error]\nCmd: {' '.join(cmd[-12:])}\n{r.stderr[-2000:]}")
        sys.exit(1)
    return r

def esc(s):
    """Escape text for ffmpeg drawtext (no surrounding quotes)."""
    return (s.replace("\\", "\\\\")
             .replace("'",  "\\'")
             .replace(":",  "\\:")
             .replace(",",  "\\,")
             .replace("%",  "\\%")
             .replace("[",  "\\[")
             .replace("]",  "\\]"))

def dt(text, size=52, color="white",
       x="(w-text_w)/2", y="(h-text_h)/2",
       t0=0.0, t1=9999.0, shadow=True):
    """Return a drawtext filter fragment."""
    sh = ":shadowcolor=black@0.85:shadowx=2:shadowy=2" if shadow else ""
    # No single-quote wrapping — rely on backslash escaping only
    # (single quotes break on apostrophes in text values)
    return (f"drawtext=fontfile={FONT}:text={esc(text)}"
            f":fontsize={size}:fontcolor={color}"
            f":x={x}:y={y}:enable='between(t,{t0},{t1})'{sh}")

def mk(dur, texts, bg="0x0d0d0d",
       audio="sine=f=220:r=44100", vol=0.15, vextra=""):
    """
    Generate one video scene.
    texts: list of (text, size, color) or (text, size, color, x, y, t0, t1)
    """
    n = _n[0]; _n[0] += 1
    out = WORK / f"s{n:04d}.mp4"

    vf_parts = []
    for t in texts:
        if   len(t) == 3: vf_parts.append(dt(t[0], t[1], t[2]))
        elif len(t) == 5: vf_parts.append(dt(t[0], t[1], t[2], t[3], t[4]))
        else:             vf_parts.append(dt(*t))
    if vextra:
        vf_parts.append(vextra)
    vf = ",".join(vf_parts) or "null"

    ff(
        "-f", "lavfi", "-i", f"color=c={bg}:s={W}x{H}:r={FPS}",
        "-f", "lavfi", "-i", audio,
        "-t", str(dur),
        "-vf", vf,
        "-af", f"volume={vol}",
        "-c:v", "libx264", "-crf", "22", "-preset", "fast",
        "-c:a", "aac", "-b:a", "128k",
        str(out)
    )
    _scenes.append(out)
    label = texts[0][0][:55] if texts else ""
    print(f"  [{n:03d}] {dur:.2f}s  {label}")
    return out

def mk_noise(dur, texts, bg="0x1a1a1a", vol=0.38):
    """Scene with pink noise audio (sensory overload sections)."""
    return mk(dur, texts, bg=bg, audio="anoisesrc=r=44100:c=pink", vol=vol)

def stutter(text, freqs, colors, durations, bgs=None):
    """YTP stutter: repeat text with pitch/color variations."""
    bgs = bgs or ["0x0d0d0d"] * len(freqs)
    for freq, color, dur, bg in zip(freqs, colors, durations, bgs):
        mk(dur, [(text, 68, color)],
           bg=bg, audio=f"sine=f={freq}:r=44100", vol=0.30)

def concat_all(output):
    lst = WORK / "_list.txt"
    with open(lst, "w") as f:
        for s in _scenes:
            f.write(f"file '{s.absolute()}'\n")
    ff(
        "-f", "concat", "-safe", "0", "-i", str(lst),
        "-c:v", "libx264", "-crf", "20", "-preset", "fast",
        "-c:a", "aac", "-b:a", "192k",
        output
    )
    lst.unlink(missing_ok=True)


# ═══════════════════════════════════════════════════════════════
# THE VIDEO — "UNMASKED"
# ═══════════════════════════════════════════════════════════════

print("\n" + "="*62)
print("  UNMASKED: A YouTube Poop About High-Functioning AuDHD")
print("="*62 + "\n")

# ── TITLE CARD ──────────────────────────────────────────────────
mk(2.8, [
    ("UNMASKED",                                   88, "white",
     "(w-text_w)/2", "h/2-70",  0,   2.8),
    ("A YouTube Poop About High-Functioning AuDHD", 28, "0xAAAAAA",
     "(w-text_w)/2", "h/2+20",  0.5, 2.8),
    ("(please don't pause, your brain will thank you)", 22, "0x555555",
     "(w-text_w)/2", "h/2+70",  1.2, 2.8),
], bg="0x0d0d0d", audio="sine=f=130:r=44100", vol=0.07)

# ── SCENE 1: THE LIE ────────────────────────────────────────────
print("\n-- The Lie --")
mk(1.0, [("Good morning.", 62, "0x2C3E50")],
   bg="0xECF0F1", audio="sine=f=261:r=44100", vol=0.07)
mk(1.0, [("Today will be productive.", 54, "0x27AE60")],
   bg="0xECF0F1", audio="sine=f=294:r=44100", vol=0.07)
mk(0.7, [("Today will be productive.", 54, "0x27AE60")],
   bg="0xECF0F1", audio="sine=f=294:r=44100", vol=0.07)

# ── YTP STUTTER: "productive" ───────────────────────────────────
print("\n-- Stutter: productive --")
stutter("productive.",
    freqs    = [261, 523,   130,   261,   880,   261, 196],
    colors   = ["0x27AE60","0x27AE60","white","0xFFE135","0xFF6B6B","0x27AE60","white"],
    durations= [0.25, 0.15, 0.28, 0.15,  0.2,   0.15, 0.22],
    bgs      = ["0xECF0F1"] * 7)
mk(0.3,  [("pro-pro-pro-pro-", 58, "0xFF6B6B")],
   bg="0xFFF0F0", audio="sine=f=130:r=44100", vol=0.35)
stutter("PRODUCTIVE!!!",
    freqs    = [440, 880, 1760],
    colors   = ["white", "0xFFE135", "0xFF4081"],
    durations= [0.20,  0.25,  0.20],
    bgs      = ["0xCC2200", "0x990000", "0xCC2200"])

# ── SCENE 2: TASK LIST CHAOS ────────────────────────────────────
print("\n-- Task List Chaos --")
mk(2.0, [
    ("My tasks today:",    48, "0x2C3E50", "(w-text_w)/2", "h/2-160", 0,   2.0),
    ("- Email Sarah",      36, "0x34495E", "w/2-280",      "h/2-80",  0.3, 2.0),
    ("- Buy groceries",    36, "0x34495E", "w/2-280",      "h/2-20",  0.6, 2.0),
    ("- Exercise somehow", 36, "0x34495E", "w/2-280",      "h/2+40",  0.9, 2.0),
    ("- Reply to texts",   36, "0x34495E", "w/2-280",      "h/2+100", 1.2, 2.0),
], bg="0xECF0F1", audio="sine=f=261:r=44100", vol=0.06)

mk(1.5, [
    ("- Email Sarah (from 3 weeks ago)",    32, "0xFF6B6B", "w/2-360", "h/2-120", 0, 1.5),
    ("- Research why I avoid emails",       32, "0xFF8800", "w/2-360", "h/2-60",  0, 1.5),
    ("- Make a system for emails",          32, "0xFFE135", "w/2-360", "h/2",     0, 1.5),
    ("- Read 47 tabs about email anxiety",  32, "0xFF4081", "w/2-360", "h/2+60",  0, 1.5),
    ("- Never email anyone again",          32, "0xFF4081", "w/2-360", "h/2+120", 0, 1.5),
], bg="0xFFF5F5", audio="sine=f=440:r=44100", vol=0.22)

# ── SCENE 3: THE DISTRACTION ────────────────────────────────────
print("\n-- Hyperfocus Activation --")
mk(0.5, [("while writing the email...", 42, "0x7F8C8D")],
   bg="0xECF0F1", audio="sine=f=261:r=44100", vol=0.06)
mk(0.2, [("wait", 62, "white")],
   bg="0x0d0d0d", audio="sine=f=880:r=44100", vol=0.4)
mk(0.2, [("WAIT", 88, "0xFFE135")],
   bg="0x0a0a0a", audio="sine=f=1760:r=44100", vol=0.45)
mk(1.8, [
    ("HYPERFOCUS",         96, "0x00CEC9", "(w-text_w)/2", "h/2-65",  0,   1.8),
    ("A C T I V A T E D", 40, "0xFFE135", "(w-text_w)/2", "h/2+50",  0.4, 1.8),
], bg="0x0D0D2E", audio="sine=f=880:r=44100", vol=0.45)

# ── SCENE 4: THE RABBIT HOLE ────────────────────────────────────
print("\n-- Rabbit Hole --")
topics = [
    ("...the email was about grocery shopping",  38, "white"),
    ("groceries -> food history",                38, "0x00CEC9"),
    ("food history -> spice trade routes",       38, "0x00CEC9"),
    ("spice trade -> Ottoman Empire",            38, "0xFFE135"),
    ("Ottoman -> Byzantine architecture",        38, "0xFFE135"),
    ("Byzantine -> modern subway tile design",   36, "0xFF6B6B"),
    ("subway design -> urban planning theory",   36, "0xFF6B6B"),
    ("urban theory -> 15-minute cities",         36, "0xFF4081"),
    ("15-min cities -> wait that's a tangent",   36, "0x7F8C8D"),
    ("back to walkable cities, actually",        36, "white"),
    ("(I have 47 browser tabs open now)",        34, "0xFFE135"),
    ("(I still haven't eaten lunch)",            34, "0xFF6B6B"),
]
freqs = [440, 466, 493, 523, 554, 587, 622, 659, 698, 740, 784, 830]
d = 0.55
for i, topic in enumerate(topics):
    mk(max(d, 0.2), [topic], bg="0x0D0D2E",
       audio=f"sine=f={freqs[i]}:r=44100", vol=0.25)
    d -= 0.025

# ── SCENE 5: SENSORY OVERLOAD ───────────────────────────────────
print("\n-- Sensory Overload --")
overloads = [
    ("THE FLUORESCENT LIGHT IS TOO LOUD",     "0xFF6B6B", "0x330000", 0.40),
    ("SOMEONE IS CHEWING",                    "0xFFE135", "0x1A1A00", 0.30),
    ("THE SEAM IN MY SOCK",                   "0xFF4081", "0x1A001A", 0.40),
    ("THE FAN IS THE WRONG FREQUENCY",        "0xFF6B6B", "0x330000", 0.30),
    ("THAT SMELL",                            "white",    "0x000033", 0.30),
    ("TOO MANY CONVERSATIONS AT ONCE",        "0xFFE135", "0x003300", 0.40),
    ("THE TEXTURE OF THIS CHAIR",             "0xFF4081", "0x1A0033", 0.35),
    ("I CANNOT PROCESS ANYTHING RIGHT NOW",   "white",    "0x0d0d0d", 0.50),
]
for txt, col, bg, dur in overloads:
    mk_noise(dur, [(txt, 50, col)], bg=bg, vol=0.42)

# ── SCENE 6: THE MASK ───────────────────────────────────────────
print("\n-- The Mask --")
mk(1.2, [("I'm fine :)", 70, "0x2C3E50")],
   bg="0xECECEC", audio="sine=f=261:r=44100", vol=0.04)
mk(0.3, [("I'm fine :)", 70, "0x2C3E50"),
         ("(I am NOT fine)", 38, "0xFF6B6B", "(w-text_w)/2", "h/2+90", 0, 0.3)],
   bg="0xECECEC", audio="sine=f=261:r=44100", vol=0.04)
mk(0.3, [("I'm fine :)", 70, "0x2C3E50")],
   bg="0xECECEC", audio="sine=f=261:r=44100", vol=0.04)
mk(0.2, [("I'm fine :)", 70, "0x2C3E50"),
         ("(please help)", 34, "0xFF4081", "(w-text_w)/2", "h/2+100", 0, 0.2)],
   bg="0xDDDDDD", audio="sine=f=220:r=44100", vol=0.04)
mk(0.4, [("i'm fine :)", 62, "0x7F8C8D")],
   bg="0xD0D0D0", audio="sine=f=196:r=44100", vol=0.04)

# ── SCENE 7: EXECUTIVE DYSFUNCTION ─────────────────────────────
print("\n-- Executive Dysfunction --")
loop_seq = [
    ("I just need to start the task.", 52, "white",    0.50),
    ("I just need to start.",          48, "0xCCCCCC", 0.48),
    ("just need to start.",            46, "0x999999", 0.44),
    ("just start.",                    52, "0x777777", 0.40),
    ("start.",                         58, "0x555555", 0.35),
    ("st--",                           66, "0x333333", 0.28),
    ("s",                              76, "0x222222", 0.22),
    (".",                              84, "0x111111", 0.18),
]
for text, size, color, dur in loop_seq:
    mk(dur, [(text, size, color)], bg="0x0d0d0d",
       audio="sine=f=180:r=44100", vol=0.04)

mk(2.0, [("[3 hours have passed]", 54, "0x7F8C8D")],
   bg="0x0d0d0d", audio="sine=f=174:r=44100", vol=0.05)
mk(0.6, [("I just need to start the task.", 52, "white")],
   bg="0x0d0d0d", audio="sine=f=180:r=44100", vol=0.04)

# ── SCENE 8: THE WALL OF AWFUL ──────────────────────────────────
print("\n-- The Wall of Awful --")
mk(4.5, [
    ("It's not laziness.",              52, "0x95A5A6",
     "(w-text_w)/2", "h/2-110", 0,   4.5),
    ("It's not that I don't care.",     46, "0x7F8C8D",
     "(w-text_w)/2", "h/2-30",  1.0, 4.5),
    ("Every step forward has a wall.",  48, "0xBDC3C7",
     "(w-text_w)/2", "h/2+55",  2.1, 4.5),
    ("I've been climbing all day.",     40, "0x95A5A6",
     "(w-text_w)/2", "h/2+130", 3.2, 4.5),
], bg="0x0D1117", audio="sine=f=130:r=44100", vol=0.06)

# ── SCENE 9: HYPERFOCUS KICKS IN (finally) ──────────────────────
print("\n-- Hyperfocus: The Productive Kind --")
mk(0.2, [("OK.",   80, "0x00CEC9")], bg="0x003333", audio="sine=f=440:r=44100", vol=0.30)
mk(0.2, [("OK!",   80, "0xFFE135")], bg="0x333300", audio="sine=f=523:r=44100", vol=0.35)
mk(0.2, [("OK!!",  80, "0xFF6B6B")], bg="0x330033", audio="sine=f=659:r=44100", vol=0.40)
mk(1.2, [("WE'RE DOING THIS!", 88, "0xFFE135")],
   bg="0x0D0D2E", audio="sine=f=880:r=44100", vol=0.50)

burst = [
    "RESEARCH COMPLETE",
    "OUTLINE DONE",
    "FIRST DRAFT WRITTEN",
    "EDITED AND FORMATTED",
    "ALL THE TABS CLOSED",
    "6 HOURS LATER",
    "STILL GOING",
    "DONE.",
]
for b in burst:
    mk(0.35, [(b, 62, "0x00CEC9")],
       bg="0x0D0D2E", audio="sine=f=880:r=44100", vol=0.40)

# ── SCENE 10: THE CRASH ─────────────────────────────────────────
print("\n-- The Crash --")
mk(2.0, [("[6 hours later]", 60, "0x7F8C8D")],
   bg="0x0d0d0d", audio="sine=f=220:r=44100", vol=0.06)
mk(0.8, [("wait", 58, "0x95A5A6")],
   bg="0x0d0d0d", audio="sine=f=196:r=44100", vol=0.06)
mk(1.0, [("what was I supposed to be doing", 48, "white")],
   bg="0x0d0d0d", audio="sine=f=196:r=44100", vol=0.08)
mk(1.5, [("...the email.", 76, "0xFF6B6B")],
   bg="0x0d0d0d", audio="sine=f=174:r=44100", vol=0.13)
mk(1.0, [("I never sent the email.", 54, "0xFF4081")],
   bg="0x0d0d0d", audio="sine=f=174:r=44100", vol=0.13)

# ── SCENE 11: REMEMBER vs FORGET ────────────────────────────────
print("\n-- Remember vs Forget --")
mk(0.7, [("THINGS I CAN REMEMBER:", 50, "0x00CEC9")],
   bg="0x0D1117", audio="sine=f=440:r=44100", vol=0.20)
for r in [
    "Every lyric of every song (2001-2012)",
    "The exact layout of every house I've lived in",
    "What you said, somewhat critically, in 2018",
    "The feeling of every social interaction gone wrong",
    "Obscure historical facts from a random 2003 article",
    "Every bus route in a city I visited once for a weekend",
]:
    mk(0.5, [(r, 34, "0x00CEC9")],
       bg="0x0D1117", audio="sine=f=440:r=44100", vol=0.17)

mk(0.7, [("THINGS I FORGET:", 50, "0xFF6B6B")],
   bg="0x1A0000", audio="sine=f=220:r=44100", vol=0.20)
for f in [
    "Why I walked into this room",
    "To eat  (just... to eat)",
    "That I am a person with needs",
    "What I was saying mid-sente--",
    "The task I was doing 30 seconds ago",
    "That I am allowed to rest",
]:
    mk(0.5, [(f, 34, "0xFF6B6B")],
       bg="0x1A0000", audio="sine=f=220:r=44100", vol=0.17)

# ── SCENE 12: 3AM REVELATION ────────────────────────────────────
print("\n-- 3AM Revelation --")
mk(1.0, [("It's 3am.", 66, "0x7F8C8D")],
   bg="0x050510", audio="sine=f=174:r=44100", vol=0.06)
for line in [
    ("I finally understand how to fix everything.",  48, "0xBDC3C7"),
    ("Tomorrow I'll build the new system.",          44, "0xBDC3C7"),
    ("This one will actually work.",                 44, "0xBDC3C7"),
    ("I should probably write this down.",           42, "0x95A5A6"),
    ("I'll remember.",                               54, "0x7F8C8D"),
]:
    mk(0.9, [line], bg="0x050510", audio="sine=f=196:r=44100", vol=0.06)
mk(1.5, [("[does not remember]", 56, "0xFF6B6B")],
   bg="0x050510", audio="sine=f=174:r=44100", vol=0.13)

# ── SCENE 13: WHAT THEY SAY vs WHAT'S HAPPENING ─────────────────
print("\n-- What They Say vs Reality --")
pairs = [
    ('"lazy"',       "Running 47 parallel thought processes"),
    ('"weird"',      "Pattern recognition at maximum capacity"),
    ('"too much"',   "Just feeling it more than you do"),
    ('"dramatic"',   "Actually just accurate"),
    ('"rude"',       "Forgot there were social rules happening"),
    ('"gifted"',     "And also drowning, simultaneously"),
]
for label, reality in pairs:
    mk(0.30, [(label,   60, "0xFF6B6B")],
       bg="0x1A0000", audio="sine=f=220:r=44100", vol=0.22)
    mk(0.70, [(reality, 42, "0x00CEC9")],
       bg="0x0D0D2E", audio="sine=f=440:r=44100", vol=0.20)

# ── SCENE 14: THE SINCERE MOMENT ────────────────────────────────
print("\n-- Sincere Moment --")
mk(5.5, [
    ("High-functioning doesn't mean it's easy.", 46, "0xBDC3C7",
     "(w-text_w)/2", "h/2-110", 0,   5.5),
    ("It means the struggle is invisible.",      42, "0x95A5A6",
     "(w-text_w)/2", "h/2-30",  1.3, 5.5),
    ("You're doing great, actually.",            54, "white",
     "(w-text_w)/2", "h/2+60",  2.8, 5.5),
    ("(Even if you never sent that email.)",     32, "0x7F8C8D",
     "(w-text_w)/2", "h/2+135", 4.1, 5.5),
], bg="0x0D1117", audio="sine=f=261:r=44100", vol=0.08)

# ── YTP OUTRO: EMAIL STUTTER ────────────────────────────────────
print("\n-- YTP Outro --")
stutter("EMAIL EMAIL EMAIL",
    freqs    = [440, 880, 330, 660, 220, 550, 440, 880],
    colors   = ["white","0xFFE135","0xFF6B6B","0x00CEC9",
                "0xFF4081","white","0xFFE135","0xFF6B6B"],
    durations= [0.18, 0.12, 0.20, 0.12, 0.18, 0.10, 0.15, 0.20],
    bgs      = ["0x0d0d0d"] * 8)

mk(2.8, [
    ("UNMASKED",                       90, "0x555555",
     "(w-text_w)/2", "h/2-55",   0,   2.8),
    ("(the email is still unsent)",    32, "0x333333",
     "(w-text_w)/2", "h/2+50",   0.9, 2.8),
    ("made with python + ffmpeg",      20, "0x222222",
     "(w-text_w)/2", "h-60",     1.6, 2.8),
], bg="0x0d0d0d", audio="sine=f=130:r=44100", vol=0.04)

# ═══════════════════════════════════════════════════════════════
# FINAL ASSEMBLY
# ═══════════════════════════════════════════════════════════════

print(f"\n{'='*62}")
print(f"  {len(_scenes)} segments generated — concatenating...")
print(f"{'='*62}\n")
concat_all(FINAL)

import os
size = os.path.getsize(FINAL) / 1024 / 1024
print(f"\n  Output : {FINAL}")
print(f"  Size   : {size:.1f} MB")
print(f"  Scenes : {len(_scenes)}")
print(f"\n  The email is still unsent.\n")
