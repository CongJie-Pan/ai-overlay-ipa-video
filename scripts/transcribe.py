#!/usr/bin/env python3
"""Transcribe the original narration into sentences with timestamps (Traditional Chinese).
Usage: transcribe.py VIDEO script.json [--model small]
Writes [{"id":1,"start":1.76,"end":5.60,"orig":"...","new":""}, ...]
Check and fix the text by hand afterwards; then fill "new" with the rewritten line.
"""
import common  # utf-8 console on Windows
import os, sys, json, re, subprocess, argparse
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # 雲端環境常擋 xethub，改走一般下載
import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--model", default="small")
a = ap.parse_args()
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
audio = np.frombuffer(pcm, np.float32)
m = WhisperModel(a.model, device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, language="zh", word_timestamps=True, initial_prompt="以下是繁體中文的句子。")
words = [w for s in segs for w in s.words]
try:
    from opencc import OpenCC; cc = OpenCC("s2twp").convert
except Exception:
    cc = lambda x: x
out, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    gap = words[i + 1].start - w.end if i + 1 < len(words) else 9
    if re.search(r"[。！？；，,.!?]$", w.word.strip()) and gap > 0.25 or gap > 0.45:
        txt = cc("".join(x.word for x in cur).strip())
        out.append({"id": len(out) + 1, "start": round(cur[0].start, 2), "end": round(cur[-1].end, 2), "orig": txt, "new": ""})
        cur = []
json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for s in out: print(f'{s["id"]:2d} {s["start"]:6.2f}-{s["end"]:6.2f} {s["orig"]}')
