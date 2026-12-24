#!/usr/bin/env python3
"""Pass/fail check of a finished IPA video: automatic checks + a sheet of yes/no questions for people.
Usage:
  check_output.py --text phrases.json [--voice-dir voice]      # 影片還沒做：只查台詞和配音檔
  check_output.py 成品.mp4 --ref 原片或背景.mp4 --text phrases.json --voice-dir voice --method C
                  [--placed out/placed.json] [--seams 14.3,25.2,34.4] [--compare 36,38.5] [--out 檢查]

  --ref      片長要和它相同（或用 --dur 秒數）；--compare 也用它當對照。要和成品從同一個時間點開始。
  --text     phrases.json（做法 C）或 script.json（做法 A／B）
  --seams    鏡頭接縫的秒數，每個接縫輸出前後各 5 格的圖
  --compare  教具出現的秒數，輸出「原片｜成品」對照圖
Writes <out>/檢查表.md (plus images). Exit code 1 if any automatic check fails.
"""
import sys, os, re, json, glob, argparse, subprocess, tomllib, datetime
from pathlib import Path
from common import need_ffmpeg, duration

SKILL = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("video", nargs="?")
ap.add_argument("--ref"); ap.add_argument("--dur", type=float); ap.add_argument("--text"); ap.add_argument("--voice-dir")
ap.add_argument("--placed"); ap.add_argument("--seams", default=""); ap.add_argument("--compare", default="")
ap.add_argument("--method", choices=["A", "B", "C", "D", "E", "F"]); ap.add_argument("--out", default="檢查")
a = ap.parse_args(); need_ffmpeg()
if not a.video and not a.text: sys.exit("請給成品影片，或用 --text 只查台詞和配音檔")
if a.video and not a.method: sys.exit("檢查成品要加 --method A、B、C、D、E 或 F")
if a.video and not os.path.exists(a.video): sys.exit(f"找不到 {a.video}")
if a.compare and not a.ref: sys.exit("--compare 需要 --ref（對照用的原片）")
STD = tomllib.load(open(SKILL / "ipa_standard.toml", "rb"))
out = Path(a.out)
# OpenCC 會把這些正確的台灣用詞也換掉（台→臺、打開→開啟…），比對時保留原樣
KEEP = re.compile("(台|通過|項目|腳本|導入|綁定|像素|對話框|打開|點擊|轉回|念)")
rows = []  # (狀態, 項目, 結果)；True 過、False 不過、None 沒查


def ff(*args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


if a.video:
    out.mkdir(parents=True, exist_ok=True)
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", a.video],
                                     capture_output=True, text=True, encoding="utf-8").stdout or "{}").get("streams", [])
    v = next((s for s in info if s["codec_type"] == "video"), None)
    au = next((s for s in info if s["codec_type"] == "audio"), None)
    if not v: sys.exit(f"{a.video} 讀不到畫面")
    fps = (lambda n, d: float(n) / float(d))(*v["avg_frame_rate"].split("/"))
    dur = duration(a.video)

    # 1 畫面尺寸
    rows.append(((v["width"], v["height"]) in ((1280, 720), (1920, 1080)), "畫面 1280×720 或 1920×1080", f'{v["width"]}×{v["height"]}'))
    # 2 片長
    want = a.dur or (duration(a.ref) if a.ref else None)
    rows.append((None, "片長和原片相同", "沒有給 --ref 或 --dur") if want is None else
                (abs(dur - want) <= 0.3, "片長和原片相同（±0.3 秒）", f"成品 {dur:.2f} 秒，應為 {want:.2f} 秒"))
    # 3 響度與整段無聲
    if not au:
        rows.append((False, "有聲音", "成品沒有音軌"))
    else:
        lufs = STD["voice"]["lufs"]
        log = ff("-i", a.video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
        I, TP = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", log), re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", log)
        i, tp = float(I[-1]), float(TP[-1])
        tol = STD["voice"].get("tolerance", 0.5)
        rows.append((abs(i - lufs) <= tol, f"響度 {lufs} LUFS（±{tol}）", f"{i:.1f} LUFS"))
        rows.append((tp <= -0.5, "沒有爆音（true peak ≤ -0.5 dBTP）", f"{tp:.1f} dBTP"))
        log = ff("-i", a.video, "-vn", "-af", "silencedetect=noise=-50dB:d=2", "-f", "null", "-").stderr
        sil = [(float(s), float(d)) for s, d in re.findall(r"silence_start: (-?[\d.]+)[\s\S]*?silence_duration: ([\d.]+)", log)]
        sil = [(s, d) for s, d in sil if s + d < dur - 0.5]  # 片尾淡出不算
        rows.append((not sil, "中間沒有 2 秒以上完全無聲", "、".join(f"{max(s, 0):.1f} 秒起 {d:.1f} 秒" for s, d in sil) or "沒有"))

# 4 台詞：空白、大陸用字
lines = []
if a.text:
    T = json.load(open(a.text, encoding="utf-8-sig"))
    if isinstance(T, dict) or (T and "t" in T[0]):  # phrases.json（含沒有 groups 的舊格式）
        T = T["phrases"] if isinstance(T, dict) else T
        lines, pre = [(p["id"], p.get("sub") or p.get("t") or "") for p in T], "p"
    else:
        lines, pre = [(s["id"], s.get("new") or "") for s in T], "s"
    empty = [i for i, t in lines if not t.strip()]
    rows.append((not empty, "每句都有台詞", f"空白：{empty}" if empty else f"{len(lines)} 句"))
    import opencc
    cc = opencc.OpenCC("s2twp")
    tw = lambda t: "".join(x if KEEP.fullmatch(x) else cc.convert(x) for x in KEEP.split(t))
    diff = [(i, t, tw(t)) for i, t in lines if tw(t) != t]
    rows.append((not diff, "台灣用字用語（OpenCC）", "；".join(f"{i}：{x} → {y}" for i, x, y in diff) or "沒有差異"))
    # 5 配音檔：缺檔、靜音
    if a.voice_dir:
        miss, quiet = [], []
        for i, _ in lines:
            f = sorted(glob.glob(os.path.join(glob.escape(a.voice_dir), f"{pre}{i:02d}.*")))
            if not f: miss.append(i); continue
            m = re.search(r"max_volume: (-?[\d.]+|-inf) dB", ff("-i", f[0], "-af", "volumedetect", "-f", "null", "-").stderr)
            if not m or float(m[1]) < -60: quiet.append(i)
        rows.append((not miss and not quiet, "每段配音都在而且有聲音",
                     "；".join(filter(None, [f"缺檔：{miss}" if miss else "", f"靜音：{quiet}" if quiet else ""])) or f"{len(lines)} 段"))
    else: rows.append((None, "每段配音都在而且有聲音", "沒有給 --voice-dir"))
else:
    rows += [(None, "台灣用字用語（OpenCC）", "沒有給 --text"), (None, "每段配音都在而且有聲音", "沒有給 --text")]
# 6 配音排程
if a.video and a.placed:
    PL = sorted(json.load(open(a.placed, encoding="utf-8-sig")), key=lambda p: p["vstart"])
    bad = [f'{p["id"]} 和 {q["id"]} 重疊' for p, q in zip(PL, PL[1:]) if q["vstart"] < p["vend"] - 0.02]
    bad += [f'{p["id"]} 超過片尾' for p in PL if p["vend"] > dur + 0.05]
    rows.append((not bad, "配音沒有重疊或超過片尾", "；".join(bad) or f"{len(PL)} 段"))

def report():
    for ok, n, d in rows: print({True: "[過]  ", False: "[不過]", None: "[沒查]"}[ok], n, "—", d)
    bad, skip = sum(ok is False for ok, *_ in rows), sum(ok is None for ok, *_ in rows)
    print(f"\n程式檢查：{sum(ok is True for ok, *_ in rows)} 過、{bad} 不過、{skip} 沒查")
    return 1 if bad else 0


if not a.video: sys.exit(report())

# ---- 給人看的圖 ----
pics = []
nums = lambda s: [float(x) for x in s.split(",") if x.strip()]
for t in nums(a.seams):
    n = round(t * fps); f = out / f"接縫_{t:g}.jpg"
    s = max(n - 5, 0) / fps
    ff("-y", "-ss", f"{max(s - 0.5 / fps, 0):.4f}", "-i", a.video, "-frames:v", 1, "-vf", "scale=426:-2,tile=5x2:padding=4", "-q:v", 3, f)
    pics.append((f, f"接縫 {t:g} 秒（由左到右、由上到下，前後各 5 格）"))
for t in nums(a.compare):
    f = out / f"對照_{t:g}.jpg"
    ff("-y", "-ss", t, "-i", a.ref, "-ss", t, "-i", a.video, "-filter_complex",
       "[0:v]scale=960:540,setsar=1[l];[1:v]scale=960:540,setsar=1[r];[l][r]hstack", "-frames:v", 1, "-q:v", 3, f)
    pics.append((f, f"{t:g} 秒：左原片、右成品"))
gone = [str(f) for f, _ in pics if not f.exists()]
if gone: rows.append((False, "檢查圖", "沒有產生：" + "、".join(gone) + "（秒數可能超過片長）"))

# ---- 檢查表 ----
Q = [q for q in tomllib.load(open(SKILL / "evals" / "questions.toml", "rb"))["q"] if not q["method"] or a.method in q["method"]]
mark = {True: "過", False: "**不過**", None: "沒查"}
cell = lambda s: str(s).replace("|", "｜").replace("\n", " ")
md = [f"# 檢查表：{Path(a.video).name}", "", f"檢查時間 {datetime.datetime.now():%Y-%m-%d %H:%M}；技能版本 {(SKILL / 'VERSION').read_text(encoding='utf-8').strip()}；做法 {a.method}", "",
      "## 程式檢查", "", "| 項目 | 結果 | 說明 |", "|---|---|---|"]
md += [f"| {cell(n)} | {mark[ok]} | {cell(d)} |" for ok, n, d in rows]
md += ["", "## 是非題（填「過」或「不過」，沒把握就算不過；不過要寫一句原因）", "", "| 題目 | 誰看 | 為什麼問 | 結果 | 原因 |", "|---|---|---|---|---|"]
md += [f'| {cell(q["ask"])} | {q["who"]} | {cell(q["why"])} |  |  |' for q in Q]
if pics: md += ["", "## 對照圖", ""] + [x for f, c in pics if f.exists() for x in (c, f"![{c}](<{f.name}>)", "")]
sheet = out / "檢查表.md"
if sheet.exists():  # 不蓋掉已經填好的
    k = 2
    while (out / f"檢查表_{k}.md").exists(): k += 1
    sheet = out / f"檢查表_{k}.md"
sheet.write_text("\n".join(md) + "\n", encoding="utf-8")

rc = report()
print(f"檢查表 → {sheet}（還有 {len(Q)} 題是非題要人或另一個 AI 填）")
sys.exit(rc)
