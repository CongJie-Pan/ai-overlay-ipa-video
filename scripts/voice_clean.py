#!/usr/bin/env python3
"""清理換聲後的人聲（沙沙聲、低頻雜音）。用法: voice_clean.py 輸入.wav 輸出.wav [--mix 0.62] [--hiss 6]
做三件事: ①順著音高把相鄰週期平均，壓掉母音裡的雜訊（子音不動）②切掉 115 Hz 以下 ③壓低母音裡 7.5 kHz 以上的沙聲（ㄙㄕㄘ保留）。
數字變好不代表好聽：一定要做「前後對照」給人聽。--mix 越大越乾淨，但越容易有機器感；--hiss 是最多壓幾 dB。
"""
import argparse
import numpy as np, parselmouth, soundfile as sf
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, sosfiltfilt
import common  # utf-8 console on Windows

ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--mix", type=float, default=.62); ap.add_argument("--hiss", type=float, default=6)
a = ap.parse_args()


def period_average(y, sr):
    n = len(y); t = np.arange(n) / sr; p = parselmouth.Sound(y, sr).to_pitch(.005, 120, 600); q = p.selected_array["frequency"]; x = p.xs(); out = y.copy(); W = np.array([1, 2, 3, 2, 1.]) / 9; i = 0
    while i < len(q):
        if q[i] <= 0: i += 1; continue
        j = i
        while j + 1 < len(q) and q[j + 1] > 0 and abs(np.log(q[j + 1] / q[j])) < .18: j += 1
        if j - i >= 8:
            b, e = int(x[i] * sr), min(n, int(x[j] * sr)); f = np.convolve(np.pad(q[i:j + 1], 2, "edge"), np.ones(5) / 5, "valid")
            ph = np.cumsum(np.interp(t[b:e], x[i:j + 1], f)) / sr; M = 320; g = np.arange(0, ph[-1], 1 / M); z = CubicSpline(ph, y[b:e])(g); acc = np.zeros_like(z); ww = np.zeros_like(z)
            for d, w in zip(range(-2, 3), W):
                l, h = max(0, -d * M), min(len(z), len(z) - d * M)
                if h > l: acc[l:h] += w * z[l + d * M:h + d * M]; ww[l:h] += w
            o = CubicSpline(g, acc / np.maximum(ww, 1e-6))(np.minimum(ph, g[-1])); F = min(int(.012 * sr), (e - b) // 3); k = np.ones(e - b); k[:F] = np.linspace(0, 1, F); k[-F:] = np.linspace(1, 0, F)
            out[b:e] = y[b:e] * (1 - k) + o * k
        i = j + 1
    return y + sosfiltfilt(butter(3, 6000, "low", fs=sr, output="sos"), out - y)


y, sr = sf.read(a.inp); y = y.mean(1) if y.ndim > 1 else y; r0 = np.sqrt((y ** 2).mean())
if sr < 32000: raise SystemExit(f"取樣率只有 {sr} Hz，請用 44.1 或 48 kHz 的檔案")
z = y + a.mix * (period_average(y, sr) - y); z = sosfiltfilt(butter(3, 115, "high", fs=sr, output="sos"), z)
q = parselmouth.Sound(z, sr).to_pitch(.005, 120, 600); v = np.interp(np.arange(len(z)) / sr, q.xs(), gaussian_filter1d((q.selected_array["frequency"] > 0).astype(float), 1.5))
hi = sosfiltfilt(butter(2, 7500, "high", fs=sr, output="sos"), z); lo = sosfiltfilt(butter(2, [200, 3000], "band", fs=sr, output="sos"), z); env = lambda s: np.sqrt(np.maximum(1e-12, gaussian_filter1d(s ** 2, .006 * sr)))
z -= hi * np.clip((20 * np.log10(env(lo) / env(hi)) - 8) / 12, 0, 1) * v * (1 - 10 ** (-a.hiss / 20))
z *= min(r0 / np.sqrt((z ** 2).mean()), .9 / abs(z).max()); sf.write(a.out, z, sr, subtype="PCM_24"); print("wrote", a.out)
