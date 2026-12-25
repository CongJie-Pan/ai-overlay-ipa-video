#!/usr/bin/env python3
"""真人錄音 → 換聲（Higgsfield voice_change）前後的切句。把句子緊接在一起再換聲，只為說話的秒數付點數。
1) 打包: record_pack.py pack 錄音.mp3 phrases.json（或 script.json） OUT [--segs segs.json]
   依停頓切成和 phrases.json 一樣多句，輸出 OUT/packed.wav（上傳去換聲）和 OUT/packed.json（每句位置）。
   錄音有重念、切出的句數對不上時會列出每段時間；把正確的寫成 segs.json：[[開始,結束], ...]（每句一組）再跑一次。
2) 拆開: record_pack.py unpack 換聲後.wav OUT/packed.json VOICE_DIR [--scale 1]
   輸出 VOICE_DIR/p01.wav…（接 layout_phrases.py）；打包時用 script.json 的話是 s01.wav…（接 run.py）。--scale 填 voice_match.py 印出的時間比例。
"""
import argparse, json, os, sys
import numpy as np, librosa, soundfile as sf
import common  # utf-8 console on Windows

ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
p = sub.add_parser("pack"); p.add_argument("rec"); p.add_argument("phrases"); p.add_argument("out"); p.add_argument("--segs")
u = sub.add_parser("unpack"); u.add_argument("wav"); u.add_argument("pos"); u.add_argument("voice_dir"); u.add_argument("--scale", type=float, default=1)
a = ap.parse_args(); GAP = .17


def fade(x, sr, sec):
    f = min(int(sec * sr), len(x) // 2); x = x.copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); return x


if a.cmd == "pack":
    P = json.load(open(a.phrases, encoding="utf-8-sig")); pre = "s" if isinstance(P, list) else "p"
    P = [{"id": x["id"], "t": x.get("new") or x.get("t") or ""} for x in (P if pre == "s" else P["phrases"])]; y, sr = librosa.load(a.rec, sr=None, mono=True); os.makedirs(a.out, exist_ok=True)
    top = librosa.stft(y[:sr * 60], n_fft=2048); f = librosa.fft_frequencies(sr=sr, n_fft=2048); S = (np.abs(top) ** 2).mean(1)
    if sr >= 32000 and 10 * np.log10(S[(f > 9000) & (f < 14000)].mean() / S[(f > 1000) & (f < 4000)].mean() + 1e-20) < -60:
        print("⚠ 錄音 8 kHz 以上幾乎沒有聲音（像藍牙耳機或通話模式錄的），換聲後會沙啞。建議換成手機內建錄音 App、不接藍牙耳機重錄，再花點數。")
    if a.segs: segs = json.load(open(a.segs))
    else:
        iv = librosa.effects.split(y, top_db=35, frame_length=2048, hop_length=512) / sr
        iv = [s for s in iv.tolist() if s[1] - s[0] > .08]; segs = [iv[0]]; gaps = sorted((b[0] - c[1] for c, b in zip(iv, iv[1:])), reverse=True)
        cut = gaps[len(P) - 2] if 1 < len(P) <= len(gaps) + 1 else 0
        for c, b in zip(iv, iv[1:]):
            if b[0] - c[1] >= max(cut, .3): segs.append(b)
            else: segs[-1] = [segs[-1][0], b[1]]
    for i, (s, e) in enumerate(segs): print(f"{i + 1:3d}  {s:6.2f}-{e:6.2f}  {P[i]['t'] if i < len(P) else '（多出來的）'}")
    if len(segs) != len(P): sys.exit(f"切出 {len(segs)} 段，但台詞有 {len(P)} 句。請聽錄音，把每句的時間寫成 segs.json，再用 --segs。")
    o, pos, t = [np.zeros(int(GAP * sr), np.float32)], [], GAP
    for q, (s, e) in zip(P, segs):
        x = fade(y[int(max(0, s - .04) * sr):int((e + .06) * sr)], sr, .02); o += [x, o[0]]; pos.append({"id": q["id"], "pre": pre, "start": round(t, 3), "end": round(t + len(x) / sr, 3)}); t += len(x) / sr + GAP
    sf.write(os.path.join(a.out, "packed.wav"), np.concatenate(o), sr); json.dump(pos, open(os.path.join(a.out, "packed.json"), "w"))
    print(f"wrote packed.wav，{t:.1f} 秒（換聲約 {t / 10:.0f} 點，以服務報價為準）。句子和時間對不對，請聽過再上傳。")
else:
    y, sr = librosa.load(a.wav, sr=None, mono=True); os.makedirs(a.voice_dir, exist_ok=True)
    for q in json.load(open(a.pos)):
        x = y[int(max(0, q["start"] - .06) * a.scale * sr):int((q["end"] + .06) * a.scale * sr)]
        x = librosa.effects.trim(x, top_db=35)[0] if len(x) else x
        if not len(x): sys.exit(f"第 {q['id']} 句是空的，換聲結果可能比原檔短")
        sf.write(os.path.join(a.voice_dir, f"{q.get('pre', 'p')}{q['id']:02d}.wav"), fade(x, sr, .012), sr)
    print("wrote", a.voice_dir)
