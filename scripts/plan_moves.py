#!/usr/bin/env python3
"""做法 D：依台詞自動挑角色的現成動作，寫出 mascot_overlay.py 要的 plan.json。
用法: plan_moves.py out/placed.json characters/xiaoq/character.toml out/plan.json --dur 42.5
- 台詞裡有 character.toml 的 words 就優先用那個動作，盡量不重複；第一句固定用第一個動作（打招呼）。
- 想自己指定，在 script.json 那一句加 "act": "think"，再重跑。每段動作的頭尾都是站姿，可以任意接。
"""
import argparse, json, math, tomllib
from pathlib import Path
import common  # utf-8 console on Windows

FPS = 24           # 動作片段的格數
LEAD = 0.3         # 動作比台詞早一點開始
FAST, SLOW = 0.75, 1.5  # 動作播放時間最多縮短、拉長到幾倍


def plan(lines, acts, dur):
    A = {x["id"]: x for x in acts}
    sec = {k: x["to"] / FPS for k, x in A.items()}
    for s in lines:
        if s.get("act") and s["act"] not in A:
            raise SystemExit(f'第 {s["id"]} 句的 act「{s["act"]}」沒有這個動作；可用：{"、".join(A)}')
    shortest = FAST * min(sec.values())
    cuts = [0.0] + [max(0.0, s["vstart"] - LEAD) for s in lines[1:]] + [dur]
    out, used, i = [], {k: 0 for k in A}, 0
    while i < len(lines):
        j, want = i, lines[i].get("act")
        need = FAST * sec[want] if want else shortest
        while j + 1 < len(lines) and cuts[j + 1] - cuts[i] < need: j += 1
        if len(lines) - 1 > j and dur - cuts[j + 1] < shortest: j = len(lines) - 1  # 結尾太短就併進來
        t0, t1 = cuts[i], cuts[j + 1]
        text = "".join(s.get("new") or s.get("orig") or "" for s in lines[i:j + 1])

        def score(k, d):
            hit = sum(len(w) for w in A[k].get("words", []) if w in text)
            last = 6 if out and out[-1][5] == k else 0
            return min(hit, 4) - 1.5 * used[k] - last - 4 * abs(math.log(d / sec[k]))

        first = True
        while t1 - t0 > 0.05:
            d = t1 - t0
            fit = [x for x in A if d >= FAST * sec[x]] or [min(A, key=sec.get)]  # 太長的動作塞不下，會快到不自然
            k = want if first and want else (acts[0]["id"] if not out else max(fit, key=lambda x: score(x, d)))
            if d > SLOW * sec[k]:  # 太長就接第二個動作，但要留夠時間給它
                d = min(sec[k] * 1.1, d - shortest) if d - sec[k] * 1.1 >= shortest else d
            out.append([round(t0, 3), round(t0 + d, 3), k, 0, A[k]["to"], k]); used[k] += 1
            t0 += d; first = False
        i = j + 1
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("placed", "character", "out"): ap.add_argument(k)
    ap.add_argument("--dur", type=float, required=True); a = ap.parse_args()
    toml = Path(a.character).resolve(); acts = tomllib.load(open(toml, "rb"))["acts"]
    lines = sorted(json.load(open(a.placed, encoding="utf-8-sig")), key=lambda s: s["vstart"])
    if not lines: raise SystemExit("placed.json 沒有任何句子")
    info = {x["id"]: x for x in acts}; res = []
    for t0, t1, k, f0, f1, _ in plan(lines, acts, a.dur):
        clip = toml.parent / "clips" / f"{k}.mp4"
        if not clip.exists(): raise SystemExit(f"找不到動作片段 {clip}。請向負責人要完整的技能檔（.skill），裡面有角色素材。")
        row = [t0, t1, str(clip), f0, f1]
        if info[k].get("skip"): row.append(info[k]["skip"])
        res.append(row); print(f'{t0:6.2f}-{t1:6.2f}  {k:6s} {info[k]["name"]}（{(t1 - t0) / (f1 / FPS):.2f} 倍時間）')
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
