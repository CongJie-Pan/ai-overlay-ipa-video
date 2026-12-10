#!/usr/bin/env python3
"""Paste the original video's on-screen graphics (labels, icons) back onto an AI-edited shot.
AI video edits redraw the whole frame and drop burned-in graphics such as the 觀察/提問/假設 labels.
Only pixels that differ from the plain background are pasted, so no visible rectangle is left.
Usage: paste_labels.py EDITED.mp4 ORIGINAL_SAME_SHOT.mp4 OUT.mp4 --box 1130,140,1280,570 --plate 2,8.5 [--thr 18]
  --box   x0,y0,x1,y1 of the graphics area, in the 1280x720 frame
  --plate t0,t1 seconds (within the shot) when that area shows only background (no graphics)
Both videos must be the same shot, same length, 1280x720 and 24 fps (convert first with ffmpeg).
"""
import argparse, subprocess, os, tempfile
import cv2, numpy as np
import common  # utf-8 console on Windows

ap = argparse.ArgumentParser(); ap.add_argument("edited"); ap.add_argument("orig"); ap.add_argument("out")
ap.add_argument("--box", required=True); ap.add_argument("--plate", required=True); ap.add_argument("--thr", type=float, default=18)
a = ap.parse_args()
x0, y0, x1, y1 = map(int, a.box.split(",")); p0, p1 = map(float, a.plate.split(","))
def frames(p):
    c = cv2.VideoCapture(p); L = []
    while True:
        ok, f = c.read()
        if not ok: break
        L.append(f)
    return L
E, O = frames(a.edited), frames(a.orig); n = min(len(E), len(O))
if abs(len(E) - len(O)) > 2: print(f"⚠ 兩支影片格數不同（{len(E)} vs {len(O)}），請確認是同一個鏡頭、同為 24 fps")
plate = np.median(np.stack([O[i][y0:y1, x0:x1] for i in range(int(p0 * 24), int(p1 * 24), 6)]), axis=0).astype(np.float32)
tmp = os.path.join(tempfile.mkdtemp(), "t.mp4")
w = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), 24, (E[0].shape[1], E[0].shape[0]))
for i in range(n):
    f = E[i].copy(); o = O[i][y0:y1, x0:x1].astype(np.float32)
    m = (np.abs(o - plate).max(axis=2) > a.thr).astype(np.uint8) * 255
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (9, 9), 0).astype(np.float32)[..., None] / 255
    f[y0:y1, x0:x1] = (o * m + f[y0:y1, x0:x1].astype(np.float32) * (1 - m)).astype(np.uint8)
    w.write(f)
w.release()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", a.out], check=True)
print("wrote", a.out)
