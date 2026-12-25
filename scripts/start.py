#!/usr/bin/env python3
"""開工檢查：一開始就列出還缺什麼、怎麼補，並建好專案資料夾。每補好一項就再跑一次。
第一次:   start.py V053 --character xiaoq --member 王小明 [--root 要放影片專案的資料夾]
          （在 Claude Code 專案裡，--root 預設是專案的共用檔案區，換討論串也找得到）
之後:     start.py <專案資料夾>                       重新檢查，只做「下一個要補的」
記下回答: start.py <專案資料夾> --ok higgsfield=99    帳號、點數這類程式查不到的，問過組員再記
          可記: higgsfield（剩餘點數）、record、colab（剩餘單位）、license、drive；沒有就寫 =no
檔案已經在電腦上時加 --video 原片.mp4 --background 去字幕背景.mp4，會直接用那個位置，不複製。
"""
import argparse, json, math, shutil, subprocess, sys, tomllib, urllib.request
from pathlib import Path
import common  # utf-8 console on Windows
from common import duration

SKILL = Path(__file__).resolve().parent.parent
CHARS = {p.parent.name: tomllib.load(open(p, "rb")) for p in sorted((SKILL / "characters").glob("*/character.toml"))}
ap = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter, description=__doc__)
ap.add_argument("what", help="影片 ID（例 V053）或已經建好的專案資料夾")
ap.add_argument("--character", choices=list(CHARS), default="xiaoq"); ap.add_argument("--member", default="")
ap.add_argument("--root", default="/mnt/project-files" if Path("/mnt/project-files").is_dir() else "."); ap.add_argument("--video", default=""); ap.add_argument("--background", default="")
ap.add_argument("--ok", nargs="+", default=[], metavar="項目=值")
a = ap.parse_args()
q = lambda p: str(p).replace("'", "")  # TOML 單引號字串


def create():
    vid = a.what.upper(); C = CHARS[a.character]
    top = Path(a.root).resolve() / f"{vid}試作"; proj = top / C["name"]
    if (proj / "config.toml").exists(): return proj
    (proj / "voice").mkdir(parents=True, exist_ok=True)
    video = Path(a.video).resolve() if a.video else top / f"{vid}_原片.mp4"
    bg = Path(a.background).resolve() if a.background else top / f"{vid}_背景.mp4"
    lines = [f"member     = '{q(a.member)}'", f"video_id   = '{vid}'",
             f"video      = '{q(video)}'        # 有原旁白的原片", f"background = '{q(bg)}'        # 去聲音、去字幕的背景",
             "script     = 'script.json'", "voice_dir  = 'voice'", "out_dir    = 'out'",
             f"output     = '{vid}_{C['name']}.mp4'", f"method     = '{C['method']}'",
             "# cover    = '300,900,1320,176'   # 還沒有去字幕背景時，先遮住原字幕：x,y,寬,高（背景影片的像素）", "",
             "[character]", f"pack = '{a.character}'", "", "[music]", f"style = '{C.get('music', 'none')}'   # lively、calm 或 none", ""]
    (proj / "config.toml").write_text("\n".join(lines), encoding="utf-8")
    if not (proj / "brief.md").exists():
        t = (SKILL / "templates" / "brief.md").read_text(encoding="utf-8")
        t = t.replace("<影片ID>_<角色>", f"{vid}_{C['name']}").replace("- **組員／日期／技能版本**：", f"- **組員／日期／技能版本**：{a.member}／／{(SKILL / 'VERSION').read_text(encoding='utf-8').strip()}")
        (proj / "brief.md").write_text(t, encoding="utf-8")
    return proj


proj = Path(a.what)
if not (proj / "config.toml").exists():
    if proj.is_dir(): sys.exit(f"{proj} 裡沒有 config.toml。第一次請用影片 ID，例如：start.py V053 --character xiaoq --member 你的名字")
    proj = create()
proj = proj.resolve(); cfg = tomllib.load(open(proj / "config.toml", "rb"))
kind = cfg.get("character", {}).get("pack", ""); C = CHARS.get(kind)
if not C: sys.exit("這個專案沒有用角色素材包，請改用 run.py --status，或看 handoff.md。")
store = proj / "準備.json"; ans = json.load(open(store, encoding="utf-8")) if store.exists() else {}
KEYS = ("higgsfield", "record", "colab", "license", "drive")
for kv in a.ok:
    k, _, v = kv.partition("=")
    if k not in KEYS: sys.exit(f"--ok 只能記：{'、'.join(KEYS)}")
    ans[k] = v or "yes"
store.write_text(json.dumps(ans, ensure_ascii=False, indent=1), encoding="utf-8")


def number(v):
    try: return float(v)
    except (TypeError, ValueError): return None


here = lambda v: (proj / v).resolve() if v else None
video, bg = here(cfg.get("video")), here(cfg.get("background")); vid = cfg.get("video_id", "")
has_v, has_b = bool(video and video.exists()), bool(bg and bg.exists())
sec = 60.0; known = False
if (has_b or has_v) and shutil.which("ffprobe"):
    try: sec, known = duration(bg if has_b else video), True
    except Exception: sys.exit(f"讀不到影片：{bg if has_b else video}。檔案可能沒有下載完整。")
length = f"{sec:.0f} 秒" if known else "1 分鐘（先這樣估）"

row, note = {}, ""
try:
    from lookup_video import lookup, STD as SRC
    row, _ = lookup(vid); row = row or {}
    if not row: note = "影片清單裡找不到這個 ID，請確認"
except SystemExit as e: note = str(e)
link = row.get("去字幕背景", "")

items = []  # (完成, 名稱, 為什麼、怎麼補, 沒有也能先往下做)
def item(ok, name, fix, later=False): items.append((ok, name, fix, later))


env = subprocess.run([sys.executable, str(SKILL / "scripts" / "check_env.py")], capture_output=True, text=True, encoding="utf-8")
lack = [x for x in env.stdout.splitlines() if x.startswith("[缺少]")]
item(env.returncode == 0, "電腦工具（ffmpeg、字型、套件）", "由 AI 安裝，先說一聲再裝：" + ("；".join(lack) or env.stderr.strip()[-200:]))
HOSTS = {"huggingface.co": "下載語音辨識模型", "us.aws.cdn.hf.co": "下載語音辨識模型", "upload.higgsfield.ai": "上傳錄音",
         "d8j0ntlcm91z4.cloudfront.net": "下載換聲結果", "docs.google.com": "讀影片清單"}
def blocked(h):  # 只看雲端環境的網路規則有沒有擋；網站自己回錯誤不算
    try: urllib.request.urlopen(f"https://{h}/", timeout=10)
    except Exception as e: return "Tunnel connection failed" in str(e)
    return False
deny = [h for h in HOSTS if blocked(h)]
item(not deny, "雲端環境的網路設定", "在 Claude Code 專案的雲端環境，把這些網址加進 Allowed domains：" + "、".join(f"{h}（{HOSTS[h]}）" for h in deny)
     + "。AI 能提出修改時，跳出卡片請組員按同意", all(h == "docs.google.com" for h in deny))
need = ["base.png"] + ([C["voice_ref"]] if C.get("voice_ref") else []) + [f"clips/{x['id']}.mp4" for x in C.get("acts", [])]
gone = [f for f in need if not (SKILL / "characters" / kind / f).exists()]
item(not gone, f"{C['name']}的素材（角色圖、聲音樣本{'、動作片段' if C.get('acts') else ''}）",
     f"缺 {len(gone)} 個檔案。AI 從 https://github.com/CongJie-Pan/ai-overlay-ipa-video 重新下載技能，把 characters/ 補齊")
item(has_v, "原片（有原旁白）", f"從 {row.get('影片網址') or '影片清單的網址'} 取得，要做的那一段存成 {video}。裁切可以用 ai-editing-ipa-video 技能")
item(has_b and bg != video, "去字幕背景（同一段、沒有字幕和聲音）",
     (f"從 {link} 下載，存成 {bg}" if link else f"影片清單沒有連結，請向負責人要，存成 {bg}") + "。試作不用等：先用原片，把原字幕那一條遮住（config.toml 的 background 改成原片，再設 cover）", True)
if kind == "xiaoq": pts = max(1, math.ceil(sec / 10)) + 2; why = "換聲約每 10 秒 1 點，另留重做的份"
else: pts = max(2, math.ceil(sec / 30)) + 3; why = "配音約每 30 秒 1 點，另留試聽和重做的份"
have = number(ans.get("higgsfield"))
item(have is not None and have >= pts, f"Higgsfield 帳號，{length}的影片準備約 {pts} 點（{why}）",
     (f"目前剩 {have:g} 點，不夠" if have is not None else "到 higgsfield.ai 註冊或登入，看剩餘點數；AI 有 Higgsfield 連接器時直接查餘額") + "。要付費時由組員自己決定和付款")
if kind == "xiaoq":
    item(ans.get("record", "no") != "no", "可以錄音的人（台灣口音，自己念就可以）",
         "手機內建錄音 App、不接藍牙耳機、安靜的房間；錄音會上傳到 Higgsfield 換成小Q的聲音，要念的人同意")
else:
    unit = max(5, math.ceil(sec * 0.09) + 4); cu = number(ans.get("colab"))
    item(cu is not None and cu >= unit, f"Google Colab，準備約 {unit} 個運算單位（生成角色動作，要 A100 或 L4 顯示卡）",
         (f"目前剩 {cu:g} 單位，不夠。" if cu is not None else "到 colab.research.google.com 登入，看「資源」裡的剩餘單位。") + "不想付費就改做小Q，不需要 Colab")
item(ans.get("license", "no") != "no", "原片可以改作（授權）", "試作不用等。看影片頁面的授權標示，沒有標示就問負責人；確認前不要公開或給學生看", True)
item(ans.get("drive", "no") != "no", "共用雲端「IPA影片存檔 (組員製作)」打得開", "打不開就請負責人分享給你的 Google 帳號；試作不用等，要交成果時再上傳", True)

print(f"\n開工檢查：{vid} {row.get('影片名稱', '')} × {C['name']}（做法 {C['method']}）\n專案資料夾：{proj}")
if note: print(f"⚠ {note}")
if row and row.get("初步決策", "保留") != "保留": print(f"⚠ 影片清單的初步決策是「{row['初步決策']}」（{row.get('排除或待評估原因', '')}），先和負責人確認要不要做")
print()
for ok, name, fix, later in items:
    print(f"  {'✓' if ok else '○' if later else '✗'} {name}" + ("" if ok else f"\n      → {fix}"))
stop = [x for x in items if not x[0] and not x[3]]; wait = [x for x in items if not x[0] and x[3]]
print(f"\n{sum(x[0] for x in items)}/{len(items)} 項已備齊。✗ 要先補，○ 可以邊做邊等。")
if stop: print(f"下一個要補的 → {stop[0][1]}\n  {stop[0][2]}"); sys.exit(1)
print("可以開工了。" + (f"還在等：{'、'.join(x[1] for x in wait)}。" if wait else ""))
if C["method"] == "D": print(f'下一步 → uv run --project "{SKILL}" "{SKILL / "scripts" / "run.py"}" "{proj / "config.toml"}" --status')
else: print(f'下一步 → 照 references/method-{C["method"].lower()}.md 做，進度寫在 handoff.md')
