#!/usr/bin/env python3
"""配音念得比原片慢時，把背景畫面分段放慢，讓畫面跟上每一句（不停格、不跳接、不剪掉內容）。
用法: retime_bg.py 背景.mp4 anchors.json out/bg.mp4 --dur 89.6 [--fps 30]
anchors.json = [[原片秒, 新的秒], …]，每一句一組：這句對應的畫面在原片幾秒、新配音幾秒開始。從 [0, 0] 開始。
V067 平均放慢到 76%（各段 62%–86%），使用者說很好。單段低於 60% 或快於 110% 會提醒。"""
import argparse, json, subprocess
from common import need_ffmpeg, duration
ap = argparse.ArgumentParser(); ap.add_argument("bg"); ap.add_argument("anchors"); ap.add_argument("out"); ap.add_argument("--dur", type=float, required=True); ap.add_argument("--fps", type=int, default=30)
a = ap.parse_args(); need_ffmpeg(); K = sorted(json.load(open(a.anchors, encoding="utf-8-sig"))); end = duration(a.bg)
if K[0][0] > 0: K.insert(0, [0, 0])
K = [k for k in K if k[0] < end]; v = []
for i, (s, t) in enumerate(K):
    if i + 1 < len(K): e, u = K[i + 1]
    else: e, u = end, a.dur
    if u <= t or e <= s: raise SystemExit(f"第 {i + 1} 組的時間沒有往後：{K[i]}")
    r = (e - s) / (u - t)
    if i + 1 == len(K): r = min(1.0, max(r, v[-1] if v else r))          # 最後一段不為了填滿而更慢，不夠就停在最後一格
    v.append(r); print(f"{s:6.2f}–{e:6.2f} 秒 → {t:6.2f} 秒開始，速度 {r:.0%}" + ("　⚠ 改動太大，請調整台詞或分段" if not .6 <= r <= 1.1 else ""))
x = f"{K[-1][1]}+(T-{K[-1][0]})/{v[-1]:.5f}"
for (s, t), (e, _), r in reversed(list(zip(K, K[1:], v))): x = f"if(lt(T,{e}),{t}+(T-{s})/{r:.5f},{x})"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.bg, "-an", "-vf", f"setpts='({x})/TB',fps={a.fps},tpad=stop_mode=clone:stop_duration=5", "-t", str(a.dur), "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", a.out], check=True)
print("wrote", a.out)
