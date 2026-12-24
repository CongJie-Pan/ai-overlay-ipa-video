#!/usr/bin/env python3
"""Place one TTS file per sentence at the original sentence start (keeps the original rhythm).
Usage: place_voice.py script.json VOICE_DIR OUT_DIR [--dur 76.1] [--lufs -16]
VOICE_DIR has s01.mp3/wav, s02... (one file per sentence id).
Never stretches; only speeds up (ffmpeg atempo) a line that would run into the next one.
Loudness: every sentence and the whole track are normalized to the same LUFS, so different
IPA versions (voices / services) play at the same loudness — keep the default for research comparisons.
Writes OUT_DIR/voice.wav and OUT_DIR/placed.json.
"""
import os, glob, json, argparse, subprocess, tempfile
import warnings
import numpy as np, librosa, soundfile as sf, pyloudnorm as pyln
from common import need_ffmpeg

ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("voice_dir"); ap.add_argument("out")
ap.add_argument("--dur", type=float, required=True); ap.add_argument("--gap", type=float, default=0.12)
ap.add_argument("--lufs", type=float, default=-16.0)
a = ap.parse_args(); need_ffmpeg(); os.makedirs(a.out, exist_ok=True); SR = 48000
meter = pyln.Meter(SR); warnings.filterwarnings("ignore", message="Possible clipped")
S = json.load(open(a.script, encoding="utf-8-sig")); S.sort(key=lambda s: s["start"])
track = np.zeros(int(a.dur * SR), np.float32); placed = []; missing = []
tmp = tempfile.mkdtemp(prefix="pv_")
for i, s in enumerate(S):
    f = (sorted(glob.glob(os.path.join(a.voice_dir, f's{s["id"]:02d}.*'))) or [None])[0]
    if not f: missing.append(s["id"]); continue
    y, _ = librosa.load(f, sr=SR, mono=True); y, _ = librosa.effects.trim(y, top_db=35)
    nxt = S[i + 1]["start"] - a.gap if i + 1 < len(S) else a.dur - 0.3
    r = len(y) / SR / (nxt - s["start"])
    if r > 1.0:
        ta, tb = os.path.join(tmp, "a.wav"), os.path.join(tmp, "b.wav")
        sf.write(ta, y, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ta, "-af", f"atempo={min(r, 2.0):.4f}", tb], check=True)
        y, _ = librosa.load(tb, sr=SR)
    if len(y) / SR >= 0.5:
        y = pyln.normalize.loudness(y, meter.integrated_loudness(y), a.lufs)
    else:
        y = y / (np.abs(y).max() + 1e-6) * 0.5
    st = int(s["start"] * SR); track[st:st + len(y)] += y[:len(track) - st]
    placed.append({**s, "vstart": s["start"], "vend": round(s["start"] + len(y) / SR, 3), "tempo": round(max(1, r), 2)})
    print(f'{s["id"]:2d} {s["start"]:6.2f}-{placed[-1]["vend"]:6.2f} tempo {max(1, r):.2f}')
raw, fin = os.path.join(tmp, "raw.wav"), os.path.join(a.out, "voice.wav")
sf.write(raw, track.astype(np.float32), SR, subtype="FLOAT")
# ffmpeg loudnorm, two passes: exact integrated loudness with a true-peak limit of -1.5 dBTP
ln = f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11"
txt = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", ln + ":print_format=json", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
m = json.loads(txt[txt.rindex("{"):txt.rindex("}") + 1])
ln2 = (f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
       f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ln2, "-ar", str(SR), "-c:a", "pcm_s16le", fin], check=True)
y2, _ = sf.read(fin)
json.dump(placed, open(os.path.join(a.out, "placed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"loudness {meter.integrated_loudness(y2):.1f} LUFS, peak {20*np.log10(np.abs(y2).max()+1e-9):.1f} dBFS")
if missing: print("缺少這些句子的配音檔:", ", ".join(f"s{m:02d}" for m in missing))
