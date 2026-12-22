#!/usr/bin/env python3
"""把換聲後的聲音，對齊同一角色「原版聲音」的音高、起伏和音色（V053 的「甲3」做法）。
用法: voice_match.py 換聲後.wav 原版樣本.wav 輸出.wav [--shift 1.03] [--tempo 0.95]
原版樣本: 同一角色已被接受的配音，10 秒以上、只有人聲。--shift 是聲道長短（>1 較年輕），--tempo 是時間比例（<1 較快）。
用法上接 record_pack.py unpack --scale <tempo>。只調整音色，不會修掉雜訊；雜訊用 voice_clean.py。
"""
import argparse, os, tempfile
import numpy as np, parselmouth
from parselmouth.praat import call
import common  # utf-8 console on Windows

B = [100, 200, 300, 400, 600, 800, 1100, 1500, 2000, 2600, 3300, 4200, 5300, 6700, 8500, 10500, 13000]


def analyse(s):
    """有聲段的音高中位數、起伏（半音標準差）與各頻段能量（dB，以 300–5300 Hz 平均為 0）"""
    s = s.resample(44100); p = s.to_pitch(.01, 100, 600); q = p.selected_array["frequency"]; x = p.xs(); a = s.values[0]; w = 2048; L = []
    for t, v in zip(x, q):
        i = int(t * 44100) - w // 2
        if v > 0 and i > 0 and i + w < len(a): L.append(np.abs(np.fft.rfft(a[i:i + w] * np.hanning(w))) ** 2)
    if len(L) < 50: raise SystemExit("聲音太短或太小聲，量不到音高")
    L = np.array(L); e = L.sum(1); L = L[e > np.percentile(e, 20)]; S = (L / L.sum(1, keepdims=True)).mean(0); f = np.fft.rfftfreq(w, 1 / 44100)
    b = np.array([10 * np.log10(S[(f >= l) & (f < h)].mean()) for l, h in zip(B, B[1:])]); v = q[q > 0]; m = np.median(v)
    return {"f0": m, "sd": np.std(12 * np.log2(v / m)), "b": b - b[2:12].mean()}


def eq(s, g, c):
    y = s.values[0]; n = len(y); f = np.fft.rfftfreq(n * 2, 1 / s.sampling_frequency); G = np.interp(np.log(np.maximum(f, 20)), np.log(c), g)
    return parselmouth.Sound(np.fft.irfft(np.fft.rfft(y, n * 2) * 10 ** (G / 20))[:n], s.sampling_frequency)


ap = argparse.ArgumentParser(); ap.add_argument("vc"); ap.add_argument("ref"); ap.add_argument("out")
ap.add_argument("--shift", type=float, default=1.03); ap.add_argument("--tempo", type=float, default=.95); a = ap.parse_args()
load = lambda f: parselmouth.Sound(f).convert_to_mono()
src, R = load(a.vc), analyse(load(a.ref)); x0 = analyse(src); c = np.sqrt(np.array(B[:-1]) * np.array(B[1:]))
dist = lambda r: np.sqrt(((r["b"] - R["b"]) ** 2).mean())
r = call(src, "Change gender", 100, 600, a.shift, float(R["f0"]), float(np.clip(R["sd"] / x0["sd"], .8, 1.6)), a.tempo); g = np.zeros(len(c)); x = d0 = None
for k in range(4):
    x = analyse(eq(r, g, c) if k else r); d0 = dist(x) if k == 0 else d0
    g = np.clip(g - .8 * (x["b"] - R["b"]), -7, 6); g[0] = min(g[0], 0)  # 不加強 200 Hz 以下，免得帶進低頻雜音
o = eq(r, g, c); o.scale_peak(.9); o.save(a.out, "WAV"); x = analyse(load(a.out))
print(f"換聲後 {x0['f0']:.0f} Hz／起伏 {x0['sd']:.1f} → 輸出 {x['f0']:.0f} Hz／{x['sd']:.1f}；原版 {R['f0']:.0f} Hz／{R['sd']:.1f}。頻譜差 {d0:.1f} → {dist(x):.1f} dB")
print(f"拆句時用 --scale {a.tempo}"); print("wrote", a.out)
