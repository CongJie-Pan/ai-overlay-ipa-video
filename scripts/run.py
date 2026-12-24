#!/usr/bin/env python3
"""Run the whole workflow from one config file, or show where a project stands.
Usage:
  uv run --project <技能資料夾> <技能資料夾>/scripts/run.py config.toml --status   # 目前進度與下一步
  uv run --project <技能資料夾> <技能資料夾>/scripts/run.py config.toml            # 跑到能跑的最後一步
  ... run.py config.toml --steps subs,compose                                    # 只重跑某幾步

Defaults come from ipa_standard.toml (project-wide spec); config.toml values that differ are reported.
Relative paths in config.toml are relative to the config file's folder.
"""
import sys, os, json, glob, argparse, subprocess, tomllib
from pathlib import Path
from common import need_ffmpeg, duration

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
STEPS = ["voice", "character", "subs", "compose"]

ap = argparse.ArgumentParser(); ap.add_argument("config")
ap.add_argument("--steps", default=",".join(STEPS)); ap.add_argument("--status", action="store_true")
a = ap.parse_args()
cfg_path = Path(a.config).resolve(); base = cfg_path.parent
if not cfg_path.exists():
    sys.exit(f"找不到 {cfg_path}。請先把技能資料夾裡的 config_example.toml 複製到角色資料夾，改名 config.toml 再修改。")
C = tomllib.load(open(cfg_path, "rb"))
STD = tomllib.load(open(SKILL / "ipa_standard.toml", "rb"))
P = lambda v: str((base / v).resolve()) if v else ""
ch, sub, vo = C.get("character", {}), C.get("subtitles", {}), C.get("voice", {})
method = str(C.get("method", "")).upper()

# ---- project-wide spec: fill defaults, report deviations ----
spec = {"voice.lufs": (vo, "lufs", STD["voice"]["lufs"]),
        "character.height": (ch, "height", STD["character"]["height_B" if method == "B" else "height_A"])}
for k in ("size", "marginv", "marginr", "maxchars"):
    spec[f"subtitles.{k}"] = (sub, k, STD["subtitles"][k])
dev = []
for name, (sec, key, std) in spec.items():
    if key in sec and sec[key] != std: dev.append(f"{name} = {sec[key]}（統一規格 {std}）")
    sec.setdefault(key, std)
right, bottom = STD["character"]["right"], STD["character"]["bottom"]


def upload_hint():
    who = C.get("member") or "<你的名字>"
    return (f"第 10 步：上傳到 Google 雲端硬碟：與我共用 › ☆NSTC_IPA2026 › 研究二_影片材料_實驗 › IPA影片存檔 (組員製作) › {who} › {C.get('video_id', '<影片ID>')}_<角色>\\"
            "（成品 mp4、文案.md、試作紀錄、config.toml）")


def exists(p): return bool(p) and os.path.exists(p)


def status():
    """Print a checklist of the project and the single next step. Returns the next step id."""
    out = Path(P(C.get("out_dir", "out")))
    script, vdir = P(C.get("script", "script.json")), P(C.get("voice_dir", "voice"))
    S = json.load(open(script, encoding="utf-8-sig")) if exists(script) else []
    empty = [s["id"] for s in S if not (s.get("new") or "").strip()]
    missing = [s["id"] for s in S if not glob.glob(os.path.join(vdir, f's{s["id"]:02d}.*'))]
    final = P(C.get("output", str(out / "final.mp4")))
    if method == "A":
        char_src_ok, char_src = exists(P(ch.get("base"))), f'綠幕角色圖 {ch.get("base", "（未設定 character.base）")}'
    elif method == "B":
        g = P(ch.get("groups"))
        clips = [] if not exists(g) else [str((Path(g).parent / x["clip"]).resolve()) for x in json.load(open(g, encoding="utf-8-sig"))]
        char_src_ok = exists(g) and clips and all(map(exists, clips))
        char_src = f'groups.json 與所有說話片段（{len(clips)} 支）'
    else:
        char_src_ok, char_src = False, 'config.toml 的 method（填 "A" 或 "B"）'
    print(f"專案：{cfg_path.parent}\n做法：{method or '未設定'}")
    if exists(base / "handoff.md"): print("有交接檔 handoff.md，請先讀它和 brief.md")
    elif not exists(base / "brief.md"): print("還沒有開工簡報：把技能資料夾的 templates/brief.md 複製成 brief.md 填好")
    bg_todo = "第 1 步：準備背景影片（去聲音、去字幕）"
    vid = C.get("video_id")
    if vid:
        try:
            from lookup_video import lookup, STD as SRC
            row, src = lookup(vid)
            if row:
                print(f"影片：{vid} {row.get('影片名稱', '')}（{row.get('原始片長', '')}，{row.get('影片網址', '')}；來自{src}）")
                link = row.get(SRC.get("background_column", ""), "")
                bg_todo = (f"第 1 步：下載去字幕背景 {link}，存到 config.toml 的 background 路徑" if link
                           else "第 1 步：清單上還沒有去字幕背景，請找負責人產生（每支影片只做一次，所有角色共用）")
            else:
                print(f"影片清單裡找不到 {vid}，請確認 video_id")
        except SystemExit as e:
            print(e)
    items = [
        ("bg", exists(P(C.get("background"))), f'背景影片（去聲音、去字幕）{C.get("background", "")}', bg_todo),
        ("script", exists(script), "script.json（逐句時間表）", "第 2 步：轉錄原旁白（run.py 會自動執行，然後人工校對 orig）"),
        ("rewrite", bool(S) and not empty, f"改寫台詞 new（未填 {len(empty)} 句）" if S else "改寫台詞 new", "第 3 步：依角色改寫，填入 new，並自己逐句確認文案"),
        ("voice_files", bool(S) and not missing, f"配音檔 s01…（缺 {len(missing)} 句）" if S else "配音檔 s01…", "第 4 步：逐句生成配音，存成 voice/s01.mp3 …"),
        ("char_src", char_src_ok, char_src, "第 5 步：準備角色素材（做法 A：綠幕圖；做法 B：Veo 片段＋groups.json）"),
        ("voice", exists(out / "placed.json") and exists(out / "voice.wav"), "配音排好時間 out/voice.wav", "執行 run.py（自動）"),
        ("character", exists(out / "overlay.mov"), "角色動畫 out/overlay.mov", "執行 run.py（自動）"),
        ("subs", exists(out / "subs.ass"), "字幕 out/subs.ass", "執行 run.py（自動）"),
        ("compose", exists(final), f"成品 {Path(final).name}", "執行 run.py（自動）"),
    ]
    nxt = None
    for key, ok, label, todo in items:
        print(f"  [{'x' if ok else ' '}] {label}")
        if not ok and nxt is None: nxt = (key, todo)
    if dev: print("偏離統一規格：\n  " + "\n  ".join(dev))
    if nxt: print(f"\n下一步 → {nxt[1]}")
    else: print("\n下一步 → 第 6 步：對嘴（依角色選工具，見 SKILL.md；做法 A 不用做）；第 8 步：跑 check_output.py 並填完檢查表；第 9 步寫試作紀錄；" + upload_hint())
    return nxt[0] if nxt else "check"


if a.status:
    status(); sys.exit(0)

need_ffmpeg()
steps = [s.strip() for s in a.steps.split(",") if s.strip()]
for s in steps:
    if s not in STEPS: sys.exit(f"未知步驟 {s}；可用：{', '.join(STEPS)}")
if dev: print("⚠ 偏離統一規格：" + "；".join(dev) + "（若是刻意的，請寫進試作紀錄）")


def run(script, *args):
    cmd = [sys.executable, str(HERE / script), *map(str, args)]
    print("\n▶", script, " ".join(map(str, args)), flush=True)
    r = subprocess.run(cmd, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if r.returncode: sys.exit(f"{script} 失敗（代碼 {r.returncode}），請看上面的訊息。")


out = Path(P(C.get("out_dir", "out"))); out.mkdir(parents=True, exist_ok=True)
if not exists(P(C.get("background"))): sys.exit("找不到背景影片（config.toml 的 background）。")
bg = P(C["background"]); dur = float(C.get("duration") or duration(bg))
script = P(C.get("script", "script.json")); voice_dir = P(C.get("voice_dir", "voice"))
print(f"背景 {bg}\n片長 {dur:.2f} 秒；輸出資料夾 {out}")

if not os.path.exists(script):
    if not C.get("video"): sys.exit("沒有 script.json，也沒有設定 video（含原旁白的原片）可以轉錄。")
    run("transcribe.py", P(C["video"]), script)
    sys.exit(f"\n已產生 {script}。請對照原片修正 orig、填好 new（改寫後的台詞），確認後再執行一次。")
S = json.load(open(script, encoding="utf-8-sig"))
empty = [s["id"] for s in S if not (s.get("new") or "").strip()]
if empty: sys.exit(f"script.json 這些句子還沒填 new：{empty}。填好再執行。")
missing = [s["id"] for s in S if not glob.glob(os.path.join(voice_dir, f's{s["id"]:02d}.*'))]
if missing and "voice" in steps:
    sys.exit("這些句子還沒有配音檔（放在 {}）：{}".format(voice_dir, ", ".join(f"s{m:02d}" for m in missing)))

placed = out / "placed.json"; voice = out / "voice.wav"; overlay = out / "overlay.mov"; ass = out / "subs.ass"

if "voice" in steps:
    run("place_voice.py", script, voice_dir, out, "--dur", dur, "--lufs", vo["lufs"])

if "character" in steps:
    if method == "A":
        run("puppet.py", P(ch["base"]), voice, out, "--dur", dur, "--height", ch["height"])
    elif method == "B":
        groups = json.load(open(P(ch["groups"]), encoding="utf-8-sig"))
        gdir = Path(P(ch["groups"])).parent
        for g in groups: g["clip"] = str((gdir / g["clip"]).resolve())
        gfile = out / "groups_resolved.json"; json.dump(groups, open(gfile, "w", encoding="utf-8"), ensure_ascii=False)
        run("veo_lipsync.py", gfile, placed, voice, out, "--dur", dur, "--height", ch["height"], "--crop", ch.get("crop", "330,950,30,720"))
    else:
        sys.exit('config.toml 的 method 要填 "A"（單張圖程式驅動）或 "B"（AI 說話影片＋DTW）。')

if "subs" in steps:
    args = [placed, ass]
    for k in ("size", "marginv", "marginr", "maxchars", "font"):
        if sub.get(k) not in (None, ""): args += [f"--{k}", sub[k]]
    run("make_subs.py", *args)

if "compose" in steps:
    final = P(C.get("output", str(out / "final.mp4")))
    args = [bg, overlay, voice, ass, final, "--dur", dur, "--right", right, "--bottom", bottom]
    if sub.get("fontsdir"): args += ["--fontsdir", P(sub["fontsdir"])]
    run("compose.py", *args)
    print(f"\n完成：{final}\n下一步 → 第 6 步：對嘴（依角色選工具，見 SKILL.md；做法 A 不用做）；第 8 步：跑 check_output.py 並填完檢查表；第 9 步寫試作紀錄；" + upload_hint())
