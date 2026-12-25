#!/usr/bin/env python3
"""Run the whole workflow from one config file, or show where a project stands.
Usage:
  uv run --project <技能資料夾> <技能資料夾>/scripts/run.py config.toml --status   # 目前進度與下一步
  uv run --project <技能資料夾> <技能資料夾>/scripts/run.py config.toml            # 跑到能跑的最後一步
  ... run.py config.toml --steps subs,compose                                    # 只重跑某幾步
  ... run.py config.toml --sample 10                                             # 先做開頭約 10 秒的樣片（樣片.mp4）

做法 D 用角色素材包時（[character] pack = "xiaoq"），動作、嘴型、音樂都自動完成。
專案資料夾有 notes.json（標記教具，格式見 annotate.py）就會自動畫上去；有 sfx.json 就會加音效。

Defaults come from ipa_standard.toml (project-wide spec); config.toml values that differ are reported.
Relative paths in config.toml are relative to the config file's folder.
"""
import sys, os, json, glob, argparse, subprocess, tomllib
from pathlib import Path
from common import need_ffmpeg, duration

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
STEPS = ["voice", "character", "music", "subs", "compose", "check"]

ap = argparse.ArgumentParser(); ap.add_argument("config")
ap.add_argument("--steps", default=",".join(STEPS)); ap.add_argument("--status", action="store_true")
ap.add_argument("--sample", type=float, help="只做開頭幾秒當樣片")
a = ap.parse_args()
cfg_path = Path(a.config).resolve(); base = cfg_path.parent
if not cfg_path.exists():
    sys.exit(f"找不到 {cfg_path}。請先把技能資料夾裡的 config_example.toml 複製到角色資料夾，改名 config.toml 再修改。")
C = tomllib.load(open(cfg_path, "rb"))
STD = tomllib.load(open(SKILL / "ipa_standard.toml", "rb"))
P = lambda v: str((base / v).resolve()) if v else ""
ch, sub, vo = C.get("character", {}), C.get("subtitles", {}), C.get("voice", {})
method = str(C.get("method", "")).upper()
pack = SKILL / "characters" / ch["pack"] if ch.get("pack") else None  # 角色素材包
PACK = tomllib.load(open(pack / "character.toml", "rb")) if pack and (pack / "character.toml").exists() else {}
if pack and not PACK: sys.exit(f"沒有「{ch['pack']}」這個角色；可用：" + "、".join(p.parent.name for p in (SKILL / "characters").glob("*/character.toml")))
notes = base / "notes.json"

# ---- project-wide spec: fill defaults, report deviations ----
spec = {"voice.lufs": (vo, "lufs", STD["voice"]["lufs"]),
        "character.height": (ch, "height", STD["character"].get(f"height_{method}", STD["character"]["height_A"]))}
for k in ("size", "marginv", "marginr", "maxchars"):
    spec[f"subtitles.{k}"] = (sub, k, STD["subtitles"][k])
own_subs = set(sub)  # 使用者自己在 config.toml 設的
dev = []
for name, (sec, key, std) in spec.items():
    if key in sec and sec[key] != std: dev.append(f"{name} = {sec[key]}（統一規格 {std}）")
    sec.setdefault(key, std)
right, bottom = STD["character"]["right"], STD["character"]["bottom"]


def upload_hint():
    who = C.get("member") or "<你的名字>"
    return (f"上傳到 Google 雲端硬碟：與我共用 › ☆NSTC_IPA2026 › 研究二_影片材料_實驗 › IPA影片存檔 (組員製作) › {who} › {C.get('video_id', '<影片ID>')}_<角色>\\"
            "（成品 mp4、文案.md、試作紀錄、config.toml）")


def exists(p): return bool(p) and os.path.exists(p)


def missing_clips():
    return [x["id"] for x in PACK.get("acts", []) if not (pack / "clips" / f'{x["id"]}.mp4').exists()]


def after():
    """成品做好以後還要做什麼"""
    lips = "" if method in ("A", "D") else "對嘴（references/finish.md）；"
    return (f"{lips}請組員從頭到尾看一次，問要改哪裡。試作做到這裡就可以；要當正式版，再填完 檢查/檢查表.md、寫試作紀錄，並" + upload_hint())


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
    elif method == "D":
        miss = missing_clips()
        char_src_ok, char_src = bool(PACK) and not miss, f'{PACK.get("name", "角色")}的動作片段' + (f"（缺 {len(miss)} 段）" if miss else "")
    else:
        char_src_ok, char_src = False, 'config.toml 的 method（填 "A"、"B" 或 "D"；C、E、F 看 handoff.md）'
    print(f"專案：{cfg_path.parent}\n做法：{method or '未設定'}")
    if exists(base / "handoff.md"): print("有交接檔 handoff.md，請先讀它和 brief.md")
    elif not exists(base / "brief.md"): print("還沒有開工簡報：先跑 start.py，或把 templates/brief.md 複製成 brief.md 填好")
    bg_todo = "準備背景影片（去聲音、去字幕），放到 config.toml 的 background 路徑"
    vid = C.get("video_id")
    if vid:
        try:
            from lookup_video import lookup, STD as SRC
            row, src = lookup(vid)
            if row:
                print(f"影片：{vid} {row.get('影片名稱', '')}（{row.get('原始片長', '')}，{row.get('影片網址', '')}；來自{src}）")
                link = row.get(SRC.get("background_column", ""), "")
                bg_todo = (f"下載去字幕背景 {link}，存到 config.toml 的 background 路徑" if link
                           else "清單上還沒有去字幕背景，請找負責人產生（每支影片只做一次，所有角色共用）；等的時候可以先做台詞和錄音")
            else:
                print(f"影片清單裡找不到 {vid}，請確認 video_id")
        except SystemExit as e:
            print(e)
    items = [
        ("bg", exists(P(C.get("background"))), f'背景影片（去聲音、去字幕）{C.get("background", "")}', bg_todo),
        ("script", exists(script), "script.json（逐句時間表）", "轉錄原旁白（執行 run.py 會自動做），再對照原片修正 orig"),
        ("rewrite", bool(S) and not empty, f"改寫台詞 new（未填 {len(empty)} 句）" if S else "改寫台詞 new", "依角色改寫，填入 new，請組員逐句確認（references/script.md）"),
        ("voice_files", bool(S) and not missing, f"配音檔 s01…（缺 {len(missing)} 句）" if S else "配音檔 s01…", "配音，存成 voice/s01.mp3 …（references/voice.md）"),
        ("char_src", char_src_ok, char_src, "準備角色素材（做法 A：綠幕圖；做法 B：Veo 片段＋groups.json；做法 D：向負責人要完整的技能檔 .skill）"),
        ("sample", exists(base / "樣片.mp4") or exists(final), "10 秒樣片", "執行 run.py config.toml --sample 10，給組員看過、說可以才做整支"),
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
    else: print("\n下一步 → " + after())
    return nxt[0] if nxt else "check"


if a.status:
    status(); sys.exit(0)

need_ffmpeg()
steps = [s.strip() for s in a.steps.split(",") if s.strip()]
for s in steps:
    if s not in STEPS: sys.exit(f"未知步驟 {s}；可用：{', '.join(STEPS)}")
if dev: print("⚠ 偏離統一規格：" + "；".join(dev) + "（若是刻意的，請寫進試作紀錄）")


def video_size(path):
    v = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate", "-of", "json", path],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    n, d = v["avg_frame_rate"].split("/")
    return v["width"], v["height"], float(n) / float(d)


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
if a.sample:  # 只留整句都在樣片長度內的句子；片長取最後一句說完後一點
    keep = [s for i, s in enumerate(S) if s["start"] < a.sample - 1]
    nxt = next((s["start"] for s in S if s["start"] >= a.sample - 1), dur)
    S, dur = keep, min(dur, max(a.sample, nxt - 0.1))
    if not S: sys.exit("這段時間沒有台詞，請把 --sample 加長")
    out = out / "樣片"; out.mkdir(parents=True, exist_ok=True); script = str(out / "script.json")
    json.dump(S, open(script, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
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
    elif method == "D":
        if not PACK or missing_clips():
            sys.exit("找不到角色的動作片段。請向負責人要完整的技能檔（.skill），或照 references/method-d.md 自己生成。")
        w, h, fps = video_size(bg); moves = out / "plan.json"
        run("plan_moves.py", placed, pack / "character.toml", moves, "--dur", dur)
        run("mascot_overlay.py", voice, moves, overlay, "--dur", dur, "--height", round(ch["height"] * h / 720), "--fps", round(fps))
    else:
        sys.exit('config.toml 的 method 要填 "A"（單張圖程式驅動）、"B"（AI 說話影片＋DTW）或 "D"（現成動作＋程式畫嘴）。')

music = C.get("music", {}).get("style") or PACK.get("music")
if "music" in steps and music and music != "none":
    sfx = ["--sfx", base / "sfx.json"] if exists(base / "sfx.json") else []
    run("make_bgm.py", voice, out, "--dur", dur, "--style", music, "--lufs", vo["lufs"], *sfx)

if "subs" in steps:
    args = [placed, ass]
    for k in ("size", "marginv", "marginr", "maxchars", "font"):
        if sub.get(k) not in (None, ""): args += [f"--{k}", sub[k]]
    if C.get("cover") and "marginv" not in own_subs:  # 遮原字幕時，新字幕放在遮住的那一條中間
        _, y, _, h = [int(v) for v in C["cover"].split(",")]; H = video_size(bg)[1]
        args += ["--marginv", max(10, round((H - y - h / 2) * 720 / H - sub["size"] / 2))]
    run("make_subs.py", *args)

if "compose" in steps:
    final = P(C.get("output", str(out / "final.mp4")))
    if a.sample: final = str(base / "樣片.mp4")
    if C.get("cover"):  # 還沒有去字幕背景時的替代：把原字幕那一條糊掉、壓暗
        x, y, w, h = [int(v) for v in C["cover"].split(",")]; covered = out / "bg_cover.mp4"
        print("\n▶ 遮住原字幕（替代做法，正式版請換成去字幕背景）", flush=True)
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", bg, "-t", f"{dur:.3f}", "-filter_complex",
                            f"[0:v]split[a][b];[b]crop={w}:{h}:{x}:{y},boxblur=20:3,drawbox=color=black@0.65:t=fill[c];[a][c]overlay={x}:{y},format=yuv420p",
                            "-an", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", str(covered)])
        if r.returncode: sys.exit("遮字幕失敗，請檢查 config.toml 的 cover（x,y,寬,高，背景影片的像素）。")
        bg = str(covered)
    if exists(notes):
        run("annotate.py", bg, notes, out / "bg_notes.mp4"); bg = str(out / "bg_notes.mp4")
    mix = out / "mix.wav" if music and music != "none" and exists(out / "mix.wav") else voice
    args = [bg, overlay, mix, ass, final, "--dur", dur, "--right", right, "--bottom", bottom]
    if sub.get("fontsdir"): args += ["--fontsdir", P(sub["fontsdir"])]
    run("compose.py", *args)
    print(f"\n完成：{final}")
    if a.sample: print("下一步 → 請組員看樣片：聲音、動作、字幕、有沒有擋到教具。說可以才做整支。")

if "check" in steps and not a.sample and exists(P(C.get("output", str(out / "final.mp4")))):
    final = P(C.get("output", str(out / "final.mp4")))
    cmd = [sys.executable, str(HERE / "check_output.py"), final, "--ref", P(C["background"]), "--text", script, "--voice-dir", voice_dir,
           "--placed", str(placed), "--method", method, "--out", str(base / "檢查")] + (["--dur", str(dur)] if C.get("duration") else [])
    print("\n▶ check_output.py", flush=True)
    bad = subprocess.run(cmd, env={**os.environ, "PYTHONIOENCODING": "utf-8"}).returncode
    print("\n下一步 → " + ("先修好上面「不過」的項目，再" if bad else "") + after())
