#!/usr/bin/env python3
"""Burn-in subtitle file (ASS) from placed.json, using the "new" text (falls back to "orig").
Usage: make_subs.py placed.json out.ass [--size 60] [--marginv 95] [--marginr 120] [--maxchars 13] [--font NAME]
Default font: Microsoft JhengHei (Windows) / PingFang TC (macOS) / Noto Sans CJK TC (Linux).
Style: Traditional Chinese, one line at a time, white text, black outline, bold, wider spacing.
"""
import json, re, argparse
from common import default_font
ap = argparse.ArgumentParser(); ap.add_argument("placed"); ap.add_argument("out")
ap.add_argument("--size", type=int, default=60); ap.add_argument("--marginv", type=int, default=95)
ap.add_argument("--marginr", type=int, default=120); ap.add_argument("--maxchars", type=int, default=13)
ap.add_argument("--font", default=default_font())
a = ap.parse_args()
P = json.load(open(a.placed, encoding="utf-8-sig"))
def parts_of(t, lim):
    parts = [t]
    while max(len(p) for p in parts) > lim:
        new = []
        for p in parts:
            if len(p) <= lim: new.append(p); continue
            cand = [m.end() for m in re.finditer(r"[！？，、；]", p) if 0 < m.end() < len(p)]
            k = min(cand, key=lambda q: abs(q - len(p) / 2)) if cand else len(p) // 2
            new += [p[:k], p[k:]]
        parts = new
    return parts
cues = []
for s in P:
    txt = re.sub(r"[，。]$", "", (s.get("new") or s["orig"]).strip())
    ps = parts_of(txt, a.maxchars); tl = sum(map(len, ps)); t0 = s["vstart"]
    for p in ps:
        t1 = t0 + (s["vend"] - s["vstart"]) * len(p) / tl
        cues.append([t0, t1, re.sub(r"[，、；]$", "", p)]); t0 = t1
for i in range(len(cues) - 1): cues[i][1] = min(cues[i + 1][0], cues[i][1] + 0.4)
if cues: cues[-1][1] += 0.4
ts = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
with open(a.out, "w", encoding="utf-8") as f:
    f.write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,{a.font},{a.size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,5,0,1,4,0,2,40,{a.marginr},{a.marginv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
    for st, en, t in cues: f.write(f"Dialogue: 0,{ts(st)},{ts(en)},D,,0,0,0,,{t}\n")
print(len(cues), "cues")
