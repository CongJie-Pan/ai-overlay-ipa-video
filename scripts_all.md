# 所有腳本原始碼（給讀不到技能資料夾的 AI）

把下列每段存成同名檔案（連同資料夾）。檢查表功能另外需要 `VERSION`。

## pyproject.toml

````toml
[project]
name = "ai-overlay-ipa-video"
version = "0.6.0"
description = "Overlay a talking IPA character, new voice and new subtitles on a lesson video"
requires-python = ">=3.11"
dependencies = [
    "faster-whisper>=1.0",
    "librosa>=0.10",
    "soundfile>=0.12",
    "opencv-python-headless>=4.8",
    "scipy>=1.11",
    "numpy>=1.26",
    "opencc-python-reimplemented>=0.1.7",
    "pyloudnorm>=0.1.1",
    "openpyxl>=3.1",
]

[tool.uv]
package = false
````

## ipa_standard.toml

````toml
# 計畫統一規格（所有組員、所有 IPA 版本共用）。不要在這裡改個別影片的設定；
# 個別影片寫在自己的 config.toml。config.toml 若改到下列數值，run.py 會提醒「偏離統一規格」。
# 要改統一規格，請由負責人改這個檔案並升級 SKILL.md 的版本號。

[voice]
lufs = -16            # 配音整體響度（LUFS）；true peak 上限 -1.5 dBTP（轉成 AAC 後會略高，成品檢查到 -0.5 都算過）
tolerance = 0.5       # 成品檢查容許的誤差（±LUFS）

[character]
height_A = 215        # 做法 A（Q 版、簡單卡通）角色高度 px（以 1280×720 為準）
height_B = 300        # 做法 B（半身老師）角色高度 px
right    = 10         # 角色離右邊 px
bottom   = 6          # 角色離下邊 px

[subtitles]
size     = 60
marginv  = 95
marginr  = 120
maxchars = 13

[sources]
# 計畫影片清單（Google 試算表，需設為「知道連結的任何人都可檢視」）
sheet_id = "1_mSH2ClH5LsYYLnvdI0wqIoemNhT2KabYFjg_B7Cpio"
sheet_gid = "0"
# 試算表若加了這一欄，放「去字幕背景」影片的共用連結，組員就從這裡下載背景
background_column = "去字幕背景"
````

## config_example.toml

````toml
# 複製到你的角色資料夾（例如 dev\V038試作\機器人Q版\config.toml）再修改。
# 相對路徑以這個檔案所在的資料夾為準。Windows 路徑請用單引號：'D:\資料夾\檔案.mp4'

member     = '王小明'                           # 你的名字（共用雲端資料夾用）
video_id   = 'V038'                             # 計畫影片清單的 Video_ID（自動讀 Google 試算表）
video      = '../V038_原片_完整.mp4'            # 含原旁白的原片（只在還沒有 script.json 時用來轉錄）
background = '../V038_原片_完整_mute_no_sub.mp4' # 去聲音、去字幕的背景
script     = 'script.json'                      # 逐句時間表＋改寫台詞（new）
voice_dir  = 'voice'                            # s01.mp3、s02.mp3…
out_dir    = 'out'                              # 中間檔
output     = 'V038_機器人Q版.mp4'               # 成品
method     = 'A'                                # A：單張圖程式驅動嘴型；B：AI 說話影片＋DTW 對嘴
# duration = 76.1                               # 不填就用背景影片長度

[character]
base   = '綠幕角色圖.png'   # 做法 A：純綠幕角色圖
height = 215                # 角色高度（px，以 1280×720 為準）；Q 版 215、半身老師 300
# 做法 B 改用下面兩行：
# groups = 'groups.json'    # [{"clip": "片段/c0.mp4", "ids": [1, 2]}, …]，clip 路徑相對 groups.json
# crop   = '330,950,30,720' # 角色在 Veo 畫面中的範圍 x0,x1,y0,y1

[voice]
lufs = -16                  # 統一響度；做研究比較時所有版本請用同一個值

[subtitles]
size     = 60
marginv  = 95
marginr  = 120
maxchars = 13
# font     = 'Microsoft JhengHei'  # 不填就依作業系統自動選
# fontsdir = 'C:\Windows\Fonts'
````

## taste.md

````markdown
# 品味檔：什麼樣的成品會被接受或退回

開工前先讀。這裡只放**真的發生過的判斷**，每條附一句原因，不放 AI 自己猜的喜好。
學生的反應和製作端的判斷分開寫：兩者不一致時，提出來問負責人，不要自己選一邊。

## 接受
| 版本 | 哪裡好 | 誰的判斷 |
|---|---|---|
| V008 嚴肅男老師・新聞主播版 | 坐姿端正、雙手交握、不比讚不揮手，看起來才嚴肅 | 製作端 |
| V008 小Q・Wan 2.7 依配音生成 | 嘴型有變化、跟著聲音 | 製作端 |
| V008 小Q・有 Q 版身體 | 只有頭會很怪，視線也亂飄 | 製作端 |
| V008「我是你們的機器人小幫手……小Q！」 | 名字前後有停頓，聽得清楚 | 製作端 |
| V008 小梅老師・簡單淡入的紅門版 | 不完美，但比重做滑入自然 | 製作端 |
| V038 Q 版機器人 | 口語、有語助詞，投入和可信度最高 | 學生 |
| V038 卡通女老師的台灣真人聲音 | 三支裡聲音最清楚 | 學生 |

## 退回
| 版本 | 為什麼不行 | 誰的判斷 |
|---|---|---|
| V008 嚴肅男老師・第一版（影片編輯） | 跟著真人比讚、揮手，不嚴肅 | 製作端 |
| V008 嚴肅男老師・原片鋼琴配樂 | 配樂太活潑，很出戲 | 製作端 |
| V008 小Q・程式畫嘴型 | 口型太統一；側臉時有殘影、對不齊 | 製作端 |
| V008 小Q・「小Q！」單獨一段 | 念太快，和下一句黏在一起 | 製作端 |
| V008 小梅老師・重做滑入換照片 | 效果不好，退回上一版 | 製作端 |
| V038 嚴肅男老師 | 看起來很兇、一直講、沒有配樂更沉悶 | 學生 |
| V038 AI 配音的捲舌、大陸腔 | 有學生因此不想再看 | 學生 |
| V038 女老師只照念旁白 | 「不像教學」 | 學生 |

## 從這些看出的規則
- 教具要忠於原片，修不好時選**最不顯眼**的做法，不要加新的特效。
- 角色的動作、台詞、配樂要是同一種個性。
- 慢一點、有停頓，比塞滿好。

## 怎麼更新
- 每次接受或退回一個版本，就在該支影片的試作紀錄寫一句原因；負責人核可後才搬進這裡。
- 難以決定時，把舊版和新版改名成「甲」「乙」，不說哪個是新的，問「哪個比較好、為什麼」。
- 控制在一頁多一點。同類的合併，過時的刪掉。
````

## evals/questions.toml

````toml
# 成品檢查題庫（給人和另一個 AI 看的部分；程式能查的在 scripts/check_output.py）。
# 規則：
#   - 只用是非題，不打 1–5 分。沒把握就算「不過」。
#   - 每一題都來自真的發生過的錯。新的錯出現兩次以上，由負責人加一題。
#   - who = "人"：做影片的組員自己看。who = "另一個 AI"：不能是做這支影片的那個對話。
#   - method：適用做法；空字串代表全部都要查。

[[q]]
id = "prop"
method = "C"
who = "人"
ask = "教具畫面（平板照片、白板字、器材）的內容和切換時間，都和原片一致嗎？"
why = "V008 小梅老師：AI 把門把從中間畫到旁邊，和影片主題相反。"

[[q]]
id = "seam"
method = "C"
who = "人"
ask = "每個接縫前後 5 格都沒有露出真人，也沒有跳動嗎？（看接縫圖）"
why = "V008 曾漏出 3 格真人，正常播放看不出來。"

[[q]]
id = "extra"
method = ""
who = "人"
ask = "畫面上沒有 AI 自己多畫的東西嗎？（亂碼字、名牌、多出來的照片、手、按鈕）"
why = "V008：名牌沒去乾淨被畫成亂碼字；綠門和紅門之間多出一張照片。"

[[q]]
id = "same_face"
method = ""
who = "人"
ask = "角色從頭到尾是同一張臉、同一套衣服、同樣大小嗎？"
why = "V038 舊做法每段各自生成，片段之間長相和大小不同。"

[[q]]
id = "lips"
method = ""
who = "另一個 AI"
ask = "逐段量測，配音開口和嘴型的時間差都在 0.15 秒以內嗎？"
why = "V008 小Q 用 Sync Lipsync 時慢了 0.2–0.4 秒。"

[[q]]
id = "lips_shape"
method = ""
who = "人"
ask = "嘴型有變化、停頓時會閉上、最後一句也還在動嗎？"
why = "V008 小Q：程式畫的嘴型太統一；Wan 2.7 版最後一句嘴巴停住。"

[[q]]
id = "accent"
method = ""
who = "人"
ask = "整支聽完，沒有捲舌、兒化音、大陸讀音或念錯的字嗎？"
why = "V038 訪談：口音是學生的第一道門檻，有學生因此不想再看。"

[[q]]
id = "pace"
method = ""
who = "人"
ask = "名字和短句後面有停頓，聽起來不趕嗎？"
why = "V008「小Q！」只有 0.4 秒，緊接下一句很突兀。"

[[q]]
id = "teaching"
method = ""
who = "另一個 AI"
ask = "台詞是老師在對學生說話，每 2–3 句有提問或請學生做事，而不是旁白在解說嗎？"
why = "V038 訪談：只照念旁白的版本被說「她就是陳述，不像教學」。"

[[q]]
id = "content"
method = ""
who = "另一個 AI"
ask = "內容、順序和科學名詞都和原片一致，沒有多加或漏掉知識嗎？"
why = "研究要比較不同 IPA，內容不能是另一個變因。"

[[q]]
id = "subs"
method = ""
who = "人"
ask = "有配音的地方都有字幕（含題目卡），沒有把一個詞拆成兩行，也沒有壓到角色或畫面重點嗎？"
why = "V008 題目卡漏上字幕；V038 出現「施力／點」。"

[[q]]
id = "bgm"
method = ""
who = "人"
ask = "配樂和角色搭得起來，而且沒有整段靜音嗎？"
why = "V008 嚴肅老師配活潑鋼琴很出戲；V038 完全沒配樂又太沉悶。"

[[q]]
id = "send"
method = ""
who = "人"
ask = "不用再修，就可以直接放給國小學生看嗎？"
why = "最後一題。這題不過，請寫一句原因。"
````

## templates/brief.md

````markdown
# 開工簡報：<影片ID>_<角色>

> AI 依組員的回答填好，給組員看過、說「可以」才開工。成品不滿意時，先改這一頁再重做，下次才不會犯同樣的錯。

- **組員／日期／技能版本**：
- **AI 能不能在電腦上執行指令**：
- **可用的服務與點數**：（Higgsfield 剩幾點、Flow 剩幾點）

## 目標
（要做什麼、給誰看、為什麼。例：把 V008 0:00–1:04 的主持人換成嚴肅男老師，給國小六年級學生看，用來和小梅老師、小Q 比較。）

## 背景
- 做法（A／B／C）：
- 原片與範圍：
- 先讀的檔案：`taste.md`、同一支影片其他角色的試作紀錄與 `文案.md`

## 完成的樣子
- 片長、響度、字幕依 `ipa_standard.toml`。
- 角色的樣子和語氣：（一個喜歡的例子、一個不要的例子）
- 不能被 AI 改到的教具畫面：

## 要避免
（把上一版被退回的原因、`taste.md` 裡和這個角色有關的項目，一條一條寫進來。）
-

## 怎麼檢查
- `check_output.py` 沒有「不過」，檢查表的是非題全部填完。
- 這支影片特別要看的地方：

## 可以自己決定／要先問
- AI 可以自己決定：檔名、中間檔、重跑免費的步驟、修正不影響意思的錯字。
- 一定要先問組員：花點數的生成（先報價）、改台詞的意思、換聲音或角色、覆蓋或刪除檔案、上傳到共用雲端。
````

## templates/handoff.md

````markdown
# 交接：<影片ID>_<角色>（<日期時間>）

> 一頁以內。每次結束對話前由 AI 重寫這一頁；新對話先讀 `brief.md` 和這一頁，再跑 `--status`。

## 做到哪裡
- 已完成：
- 正在做：
- 下一步（只寫一件）：

## 決定了什麼、為什麼
- 聲音：（名稱、`voice_id`、引擎、為什麼選它）
- 角色圖：（檔名）
- 其他：

## 試過但不行
- （方法 → 哪裡不行）

## 重要檔案
- 目前最好的版本：
- 不要再用的版本：

## 點數
- 已花：　　剩下：

## 等人決定
-
````

## scripts/check_env.py

````python
#!/usr/bin/env python3
"""Check that this computer can run the workflow. Run first:  uv run scripts/check_env.py"""
import sys, os, glob, shutil, subprocess, importlib
from common import IS_WIN, IS_MAC, default_font, default_fontsdir

ok = True
def item(good, msg, fix=""):
    global ok; ok &= good
    print(("[OK]   " if good else "[缺少] ") + msg + ("" if good or not fix else f"\n       → {fix}"))

item(sys.version_info >= (3, 11), f"Python {sys.version.split()[0]}", "需要 3.11 以上；uv 會自動處理：uv python install 3.12")
for mod, pkg in [("faster_whisper", "faster-whisper"), ("librosa", "librosa"), ("soundfile", "soundfile"), ("cv2", "opencv-python-headless"),
                 ("scipy", "scipy"), ("numpy", "numpy"), ("opencc", "opencc-python-reimplemented"), ("pyloudnorm", "pyloudnorm")]:
    try: importlib.import_module(mod); item(True, f"套件 {pkg}")
    except Exception: item(False, f"套件 {pkg}", "在技能資料夾執行 uv sync")

fix_ff = "Windows: winget install Gyan.FFmpeg ／ macOS: brew install ffmpeg ／ Linux: sudo apt install ffmpeg；裝完重開終端機"
has_ff = bool(shutil.which("ffmpeg")) and bool(shutil.which("ffprobe"))
item(has_ff, "ffmpeg / ffprobe", fix_ff)
if has_ff:
    flt = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    item(" subtitles " in flt, "ffmpeg 字幕濾鏡（libass）", "這個 ffmpeg 沒有 libass，請改裝完整版（Windows 用 Gyan.FFmpeg 的 full build）")
    enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    item("libx264" in enc and "qtrle" in enc, "ffmpeg 編碼器 libx264、qtrle", "請改裝完整版 ffmpeg")

font = default_font(); fd = default_fontsdir()
if IS_WIN:
    found = bool(glob.glob(os.path.join(fd, "msjh*.tt*")))
elif shutil.which("fc-list"):
    found = font.lower() in subprocess.run(["fc-list"], capture_output=True, text=True).stdout.lower()
else:
    found = os.path.isdir(fd)
item(found, f"字幕字型 {font}（{fd}）", "安裝 Noto Sans CJK TC，或用 make_subs.py --font 指定已安裝的中文字型")
print("\n全部通過，可以開始。" if ok else "\n請先補齊上面標「缺少」的項目。")
sys.exit(0 if ok else 1)
````

## scripts/check_output.py

````python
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
ap.add_argument("--method", choices=["A", "B", "C"]); ap.add_argument("--out", default="檢查")
a = ap.parse_args(); need_ffmpeg()
if not a.video and not a.text: sys.exit("請給成品影片，或用 --text 只查台詞和配音檔")
if a.video and not a.method: sys.exit("檢查成品要加 --method A、B 或 C")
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
    rows.append((v["width"] == 1280 and v["height"] == 720, "畫面 1280×720", f'{v["width"]}×{v["height"]}'))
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
    T = json.load(open(a.text, encoding="utf-8"))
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
    PL = sorted(json.load(open(a.placed, encoding="utf-8")), key=lambda p: p["vstart"])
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
````

## scripts/common.py

````python
"""Shared helpers: OS-aware fonts, ffmpeg filter path escaping, ffprobe duration."""
import os, sys, json, shutil, subprocess, platform
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

IS_WIN = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"


def need_ffmpeg():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"找不到 {tool}。請先安裝 ffmpeg（Windows: winget install Gyan.FFmpeg；macOS: brew install ffmpeg），再重開終端機。")


def default_font():
    if IS_WIN:
        return "Microsoft JhengHei"
    if IS_MAC:
        return "PingFang TC"
    return "Noto Sans CJK TC"


def default_fontsdir():
    if IS_WIN:
        return os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    if IS_MAC:
        return "/System/Library/Fonts"
    return "/usr/share/fonts"


def filter_path(p):
    """Quote a file path for use inside an ffmpeg filter option (handles D:\\, spaces, Chinese, quotes)."""
    s = str(Path(p).resolve()).replace("\\", "/")
    s = s.replace("'", r"'\''").replace(":", r"\:")
    return f"'{s}'"


def duration(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(video)],
                         capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])
````

## scripts/compose.py

````python
#!/usr/bin/env python3
"""Final video: background (original without sound and burned-in subtitles)
+ transparent character overlay (bottom-right) + new voice + new subtitles.
Usage: compose.py BG.mp4 overlay.mov voice.wav subs.ass OUT.mp4 [--dur SEC] [--fontsdir DIR] [--right 10] [--bottom 6]
Works on Windows, macOS and Linux (paths with drive letters, spaces or Chinese are fine).
"""
import argparse, subprocess
from common import need_ffmpeg, default_fontsdir, filter_path, duration

ap = argparse.ArgumentParser()
for k in ("bg", "overlay", "voice", "ass", "out"): ap.add_argument(k)
ap.add_argument("--dur", type=float); ap.add_argument("--fontsdir", default=default_fontsdir())
ap.add_argument("--right", type=int, default=10); ap.add_argument("--bottom", type=int, default=6)
a = ap.parse_args(); need_ffmpeg()
dur = a.dur or duration(a.bg)
vf = (f"[0:v][1:v]overlay=x=W-w-{a.right}:y=H-h-{a.bottom}:eof_action=pass,"
      f"subtitles=filename={filter_path(a.ass)}:fontsdir={filter_path(a.fontsdir)},format=yuv420p[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.bg, "-i", a.overlay, "-i", a.voice, "-filter_complex", vf,
                "-map", "[o]", "-map", "2:a", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.3f}", a.out], check=True)
print("wrote", a.out)
````

## scripts/layout_phrases.py

````python
#!/usr/bin/env python3
"""Lay out a voice track phrase by phrase (method C: replacing an on-screen presenter).
Usage: layout_phrases.py phrases.json VOICE_DIR OUT_DIR --dur 64.2 [--lufs -16] [--gap 0.12]

phrases.json:
{
 "groups": [ {"name": "鏡頭2", "start": 34.40, "end": 48.45}, ... ],     # one per segment / shot
 "phrases": [ {"id": 1, "group": "鏡頭2", "t": "嘿！", "at": 34.45}, ... ]  # at = original phrase onset (s)
}
VOICE_DIR has p01.mp3, p02.mp3 … (one file per phrase id; split sentences at commas!).
Each phrase starts at max(its "at", previous phrase end + gap); if a group would run past its
"end", the whole group is sped up evenly (ffmpeg atempo, never librosa stretch) until it fits.
Writes OUT_DIR/voice.wav (two-pass loudnorm, -16 LUFS, -1.5 dBTP) and OUT_DIR/placed.json
(vstart/vend per phrase, usable by make_subs.py).
"""
import os, json, glob, argparse, subprocess, tempfile
import numpy as np, librosa, soundfile as sf
import common  # utf-8 console on Windows
from common import need_ffmpeg

ap = argparse.ArgumentParser(); ap.add_argument("phrases"); ap.add_argument("voice_dir"); ap.add_argument("out")
ap.add_argument("--dur", type=float, required=True); ap.add_argument("--lufs", type=float, default=-16)
ap.add_argument("--gap", type=float, default=0.12)
a = ap.parse_args(); need_ffmpeg(); SR = 48000; tmp = tempfile.mkdtemp(); os.makedirs(a.out, exist_ok=True)
C = json.load(open(a.phrases, encoding="utf-8")); P = {p["id"]: p for p in C["phrases"]}

def load(i):
    f = (sorted(glob.glob(os.path.join(a.voice_dir, f"p{i:02d}.*"))) or [None])[0]
    if not f: raise SystemExit(f"缺少配音檔 p{i:02d}.mp3（{P[i]['t']}）")
    y, _ = librosa.load(f, sr=SR, mono=True); return librosa.effects.trim(y, top_db=35)[0]

def tempo(y, r):
    if r <= 1.001: return y
    i, o = os.path.join(tmp, "a.wav"), os.path.join(tmp, "b.wav"); sf.write(i, y, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", i, "-af", f"atempo={r:.4f}", o], check=True)
    return librosa.load(o, sr=SR)[0]

Y = {i: load(i) for i in P}
track = np.zeros(int(a.dur * SR), np.float32); placed = []
for g in C["groups"]:
    ids = [p["id"] for p in C["phrases"] if p["group"] == g["name"]]
    def lay(r):
        out, t = [], g["start"]
        for i in ids:
            st = max(P[i]["at"], t if out else g["start"]); d = len(Y[i]) / SR / r
            out.append((i, st, st + d)); t = st + d + a.gap
        return out
    r = 1.0
    while ids and lay(r)[-1][2] > g["end"] and r < 1.6: r += 0.01
    print(f'{g["name"]}: tempo {r:.2f}' + (" ⚠ 超過 1.25 會聽起來太趕，請縮短台詞" if r > 1.25 else ""))
    for i, st, _ in lay(r):
        y = tempo(Y[i], r); s = int(st * SR); track[s:s + len(y)] += y[:len(track) - s]
        placed.append({"id": i, "group": g["name"], "orig": P[i]["t"], "new": P[i].get("sub", P[i]["t"]),
                       "vstart": round(st, 3), "vend": round(st + len(y) / SR, 3)})
        print(f'   {st:6.2f}-{st + len(y) / SR:6.2f}  {P[i]["t"]}')
raw = os.path.join(tmp, "raw.wav"); sf.write(raw, track, SR, subtype="FLOAT")
ln = f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11"
txt = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", ln + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(txt[txt.rindex("{"):txt.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
                "-ar", "48000", "-c:a", "pcm_s16le", os.path.join(a.out, "voice.wav")], check=True)
json.dump(placed, open(os.path.join(a.out, "placed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", os.path.join(a.out, "voice.wav"))
````

## scripts/lookup_video.py

````python
#!/usr/bin/env python3
"""Look up one Video_ID in the project video list (Google Sheet, read live; falls back to a local xlsx).
Usage: lookup_video.py V038 [--xlsx 來源與篩選.xlsx] [--json]
Prints title, URL, platform, length, IPA form, decision, and the shared link of the
subtitle-free background (column 去字幕背景) when the sheet has it.
"""
import sys, csv, io, json, argparse, tomllib, urllib.request
from pathlib import Path
import common  # utf-8 console on Windows

STD = tomllib.load(open(Path(__file__).resolve().parent.parent / "ipa_standard.toml", "rb"))["sources"]


def from_sheet():
    url = f'https://docs.google.com/spreadsheets/d/{STD["sheet_id"]}/export?format=csv&gid={STD["sheet_gid"]}'
    with urllib.request.urlopen(url, timeout=20) as r:
        if "text/csv" not in r.headers.get("Content-Type", ""):
            raise RuntimeError("試算表沒有開放「知道連結的任何人都可檢視」")
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))


def from_xlsx(path):
    import openpyxl
    rows, header = [], None
    for row in openpyxl.load_workbook(path, data_only=True).active.iter_rows(values_only=True):
        if header is None and row and row[0] == "Video_ID": header = [str(c or "") for c in row]; continue
        if header and row and row[0]: rows.append({h: ("" if v is None else str(v)) for h, v in zip(header, row)})
    return rows


def lookup(vid, xlsx=None):
    src = "Google 試算表"
    try:
        rows = from_sheet()
    except Exception as e:
        if not xlsx: raise SystemExit(f"讀不到線上試算表（{e}）。可加 --xlsx 指定本機的 來源與篩選.xlsx。")
        rows, src = from_xlsx(xlsx), f"本機 {xlsx}"
    hit = [r for r in rows if r.get("Video_ID", "").strip().upper() == vid.upper()]
    return (hit[0] if hit else None), src


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("video_id"); ap.add_argument("--xlsx"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    row, src = lookup(a.video_id, a.xlsx)
    if not row: sys.exit(f"{src} 裡找不到 {a.video_id}")
    if a.json: print(json.dumps(row, ensure_ascii=False, indent=1)); sys.exit()
    print(f"來源：{src}")
    for k, v in row.items():
        if v: print(f"  {k}：{v}")
    bc = STD.get("background_column")
    if bc not in row: print(f"  （試算表還沒有「{bc}」欄）")
    elif not row[bc]: print(f"  {bc}：尚未產生 → 請找負責人去字幕")
````

## scripts/make_subs.py

````python
#!/usr/bin/env python3
"""Burn-in subtitle file (ASS) from placed.json, using the "new" text (falls back to "orig").
Usage: make_subs.py placed.json out.ass [--size 60] [--marginv 95] [--marginr 120] [--maxchars 13] [--font NAME]
Default font: Microsoft JhengHei (Windows) / PingFang TC (macOS) / Noto Sans CJK TC (Linux).
Style: Traditional Chinese, one line at a time, white text, black outline, bold, wider spacing.
"""
import json, re, argparse
from common import default_font
ap = argparse.ArgumentParser(); ap.add_argument("placed"); ap.add_argument("out")
ap.add_argument("--size", type=int, default=60); ap.add_argument("--marginv", type=int, default=95)
ap.add_argument("--marginr", type=int, default=120); ap.add_argument("--maxchars", type=int, default=13)
ap.add_argument("--font", default=default_font())
a = ap.parse_args()
P = json.load(open(a.placed, encoding="utf-8"))
def parts_of(t, lim):
    parts = [t]
    while max(len(p) for p in parts) > lim:
        new = []
        for p in parts:
            if len(p) <= lim: new.append(p); continue
            cand = [m.end() for m in re.finditer(r"[！？，、；]", p) if 0 < m.end() < len(p)]
            k = min(cand, key=lambda q: abs(q - len(p) / 2)) if cand else len(p) // 2
            new += [p[:k], p[k:]]
        parts = new
    return parts
cues = []
for s in P:
    txt = re.sub(r"[，。]$", "", (s.get("new") or s["orig"]).strip())
    ps = parts_of(txt, a.maxchars); tl = sum(map(len, ps)); t0 = s["vstart"]
    for p in ps:
        t1 = t0 + (s["vend"] - s["vstart"]) * len(p) / tl
        cues.append([t0, t1, re.sub(r"[，、；]$", "", p)]); t0 = t1
for i in range(len(cues) - 1): cues[i][1] = min(cues[i + 1][0], cues[i][1] + 0.4)
if cues: cues[-1][1] += 0.4
ts = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
with open(a.out, "w", encoding="utf-8") as f:
    f.write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,{a.font},{a.size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,5,0,1,4,0,2,40,{a.marginr},{a.marginv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
    for st, en, t in cues: f.write(f"Dialogue: 0,{ts(st)},{ts(en)},D,,0,0,0,,{t}\n")
print(len(cues), "cues")
````

## scripts/paste_labels.py

````python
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
````

## scripts/paste_prop.py

````python
#!/usr/bin/env python3
"""把原片教具畫面（平板、白板等）貼回 AI 生成的鏡頭，保留角色擋在前面的手。

AI 重畫整個畫面時，教具上的照片或文字可能被改掉（V008 小梅老師：門把在中間的門被畫成門把在旁邊）。
做法：對每個「教具畫面不變的時段」，用原片多格取中位數做出乾淨底圖（去掉主持人的手），
再貼到 AI 鏡頭同一位置；角色的手用膚色＋與 AI 底圖的差異偵測，留在前面。

用法：
  uv run scripts/paste_prop.py 鏡頭2_角色.mp4 鏡頭2_原片720.mp4 鏡頭2_教具貼回.mp4 \
      --box 815,350,1075,700 --phase 38:341:60:341 [--phase ...] [--fade 12]

  --box    教具（含外框）範圍 x0,y0,x1,y1，兩支影片的教具位置要差不多（先截圖比對）。
  --phase  輸出起格:終格:原片底圖起格:原片底圖終格。底圖時段內教具畫面要固定不變，
           手可以出現（取中位數會去掉），但不能一直擋住同一處。
           起格請用「原片」教具畫面切換的那一格，不要用 AI 版切換的時間。
  --fade   每段開頭淡入的格數（預設 12，約 0.5 秒）。
兩支影片要同鏡頭、同長度、同為 24 fps。
"""
import argparse, cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("ai"); ap.add_argument("orig"); ap.add_argument("out")
ap.add_argument("--box", required=True)
ap.add_argument("--phase", action="append", required=True)
ap.add_argument("--fade", type=int, default=12)
a = ap.parse_args()
x0, y0, x1, y1 = map(int, a.box.split(","))

def load(p):
    c = cv2.VideoCapture(p); F = []
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(f)
    return F, c.get(cv2.CAP_PROP_FPS)

A, fps = load(a.ai); O, _ = load(a.orig)
n = min(len(A), len(O))

def plate(F, s, e):
    return np.median(np.stack([f[y0:y1, x0:x1] for f in F[s:e:3]]), 0).astype(np.uint8)

def hull(p):
    g = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY); d = (g < 70).astype(np.uint8)
    k_, l, st, _ = cv2.connectedComponentsWithStats(d)
    if k_ < 2: return np.ones(g.shape, np.uint8)
    k = max(range(1, k_), key=lambda k: st[k][4])
    h = cv2.convexHull(cv2.findNonZero((l == k).astype(np.uint8)))
    m = np.zeros(g.shape, np.uint8); cv2.fillConvexPoly(m, h, 1); return m

out = [f.copy() for f in A[:n]]
for ph in a.phase:
    s, e, ps, pe = map(int, ph.split(":")); e = min(e, n)
    po = plate(O, ps, min(pe, n)); pa = plate(A, max(s, 0), e)
    region = cv2.dilate(np.maximum(hull(po), hull(pa)), np.ones((5, 5), np.uint8), iterations=2)
    soft = cv2.GaussianBlur(region.astype(np.float32), (0, 0), 2)
    for i in range(s, e):
        z = A[i][y0:y1, x0:x1]
        hsv = cv2.cvtColor(z, cv2.COLOR_BGR2HSV)
        skin = (hsv[..., 0] >= 4) & (hsv[..., 0] <= 22) & (hsv[..., 1] >= 35) & (hsv[..., 1] <= 170) & (hsv[..., 2] >= 150)
        moved = np.abs(z.astype(int) - pa.astype(int)).max(2) > 30
        hand = cv2.morphologyEx((skin & moved).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        hand = cv2.GaussianBlur(cv2.dilate(hand, np.ones((5, 5), np.uint8), iterations=2).astype(np.float32), (0, 0), 2)
        ramp = min(1.0, (i - s + 1) / max(1, a.fade))
        al = (soft * (1 - hand) * ramp)[..., None]
        out[i][y0:y1, x0:x1] = (z * (1 - al) + po * al).astype(np.uint8)

w = cv2.VideoWriter(a.out, cv2.VideoWriter_fourcc(*"mp4v"), fps or 24, (out[0].shape[1], out[0].shape[0]))
for f in out: w.write(f)
w.release()
print(f"wrote {a.out} ({n} frames); check the phase starts frame by frame")
````

## scripts/place_voice.py

````python
#!/usr/bin/env python3
"""Place one TTS file per sentence at the original sentence start (keeps the original rhythm).
Usage: place_voice.py script.json VOICE_DIR OUT_DIR [--dur 76.1] [--lufs -16]
VOICE_DIR has s01.mp3/wav, s02... (one file per sentence id).
Never stretches; only speeds up (ffmpeg atempo) a line that would run into the next one.
Loudness: every sentence and the whole track are normalized to the same LUFS, so different
IPA versions (voices / services) play at the same loudness — keep the default for research comparisons.
Writes OUT_DIR/voice.wav and OUT_DIR/placed.json.
"""
import os, glob, json, argparse, subprocess, tempfile
import warnings
import numpy as np, librosa, soundfile as sf, pyloudnorm as pyln
from common import need_ffmpeg

ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("voice_dir"); ap.add_argument("out")
ap.add_argument("--dur", type=float, required=True); ap.add_argument("--gap", type=float, default=0.12)
ap.add_argument("--lufs", type=float, default=-16.0)
a = ap.parse_args(); need_ffmpeg(); os.makedirs(a.out, exist_ok=True); SR = 48000
meter = pyln.Meter(SR); warnings.filterwarnings("ignore", message="Possible clipped")
S = json.load(open(a.script, encoding="utf-8")); S.sort(key=lambda s: s["start"])
track = np.zeros(int(a.dur * SR), np.float32); placed = []; missing = []
tmp = tempfile.mkdtemp(prefix="pv_")
for i, s in enumerate(S):
    f = (sorted(glob.glob(os.path.join(a.voice_dir, f's{s["id"]:02d}.*'))) or [None])[0]
    if not f: missing.append(s["id"]); continue
    y, _ = librosa.load(f, sr=SR, mono=True); y, _ = librosa.effects.trim(y, top_db=35)
    nxt = S[i + 1]["start"] - a.gap if i + 1 < len(S) else a.dur - 0.3
    r = len(y) / SR / (nxt - s["start"])
    if r > 1.0:
        ta, tb = os.path.join(tmp, "a.wav"), os.path.join(tmp, "b.wav")
        sf.write(ta, y, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ta, "-af", f"atempo={min(r, 2.0):.4f}", tb], check=True)
        y, _ = librosa.load(tb, sr=SR)
    if len(y) / SR >= 0.5:
        y = pyln.normalize.loudness(y, meter.integrated_loudness(y), a.lufs)
    else:
        y = y / (np.abs(y).max() + 1e-6) * 0.5
    st = int(s["start"] * SR); track[st:st + len(y)] += y[:len(track) - st]
    placed.append({**s, "vstart": s["start"], "vend": round(s["start"] + len(y) / SR, 3), "tempo": round(max(1, r), 2)})
    print(f'{s["id"]:2d} {s["start"]:6.2f}-{placed[-1]["vend"]:6.2f} tempo {max(1, r):.2f}')
raw, fin = os.path.join(tmp, "raw.wav"), os.path.join(a.out, "voice.wav")
sf.write(raw, track.astype(np.float32), SR, subtype="FLOAT")
# ffmpeg loudnorm, two passes: exact integrated loudness with a true-peak limit of -1.5 dBTP
ln = f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11"
txt = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", ln + ":print_format=json", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
m = json.loads(txt[txt.rindex("{"):txt.rindex("}") + 1])
ln2 = (f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
       f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ln2, "-ar", str(SR), "-c:a", "pcm_s16le", fin], check=True)
y2, _ = sf.read(fin)
json.dump(placed, open(os.path.join(a.out, "placed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"loudness {meter.integrated_loudness(y2):.1f} LUFS, peak {20*np.log10(np.abs(y2).max()+1e-9):.1f} dBFS")
if missing: print("缺少這些句子的配音檔:", ", ".join(f"s{m:02d}" for m in missing))
````

## scripts/puppet.py

````python
#!/usr/bin/env python3
"""Method A — one character image, mouth/blink/bob drawn from the voice volume.
Best for simple cartoon characters (dark eyes + small dark mouth on a light face), e.g. a Q-style robot.
Usage: puppet.py base_green.png voice.wav OUT_DIR --dur 76.1 [--height 215]
base_green.png: the character on a pure green background (1st frame of a Veo clip works).
Writes OUT_DIR/overlay.mov (transparent, 24 fps).
"""
import common  # utf-8 console on Windows
import os, glob, argparse, subprocess
import numpy as np, cv2, librosa
ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("voice"); ap.add_argument("out")
ap.add_argument("--dur", type=float, required=True); ap.add_argument("--height", type=int, default=215)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); FPS = 24
y, SR = librosa.load(a.voice, sr=48000); hop = SR // FPS
rms = librosa.feature.rms(y=y, frame_length=hop * 2, hop_length=hop)[0]
env = np.clip(rms / (np.percentile(rms[rms > 1e-3], 85) + 1e-6), 0, 1) ** 0.7
env = np.convolve(env, [0.25, 0.5, 0.25], mode="same")
talk = np.convolve((env > 0.15).astype(float), np.ones(12) / 12, mode="same")
im = cv2.imread(a.base)
alpha = 255 - cv2.inRange(cv2.cvtColor(im, cv2.COLOR_BGR2HSV), (35, 80, 80), (85, 255, 255))
dark = ((cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) < 70) & (alpha > 128)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
comps = sorted([(st[i][4], i) for i in range(1, n)], reverse=True)
feats = sorted([i for _, i in comps[1:4]], key=lambda i: st[i][1])   # largest = outline; next 3 = 2 eyes + mouth
eyes, mouth = sorted(feats[:2], key=lambda i: st[i][0]), feats[2]
mk = lambda i, g=9: cv2.dilate((lab == i).astype(np.uint8) * 255, np.ones((g, g), np.uint8))
no_mouth = cv2.inpaint(im, mk(mouth), 7, cv2.INPAINT_TELEA)
eye_mask = cv2.bitwise_or(mk(eyes[0]), mk(eyes[1]))
closed = cv2.inpaint(im, eye_mask, 7, cv2.INPAINT_TELEA); closed_nm = cv2.inpaint(no_mouth, eye_mask, 7, cv2.INPAINT_TELEA)
sx, sy, sw, sh, _ = st[mouth]; mcx, mcy = sx + sw // 2, sy + sh // 2
ys, xs = np.where(alpha > 128); x0, y0, x1, y1 = xs.min() - 30, ys.min() - 30, xs.max() + 30, ys.max() + 8
x0, y0 = max(0, x0), max(0, y0); W = int(round((x1 - x0) * a.height / (y1 - y0) / 2) * 2)
INK = (25, 25, 30); fd = os.path.join(a.out, "pf"); os.makedirs(fd, exist_ok=True)
for f in glob.glob(os.path.join(fd, "*.png")): os.remove(f)
for k in range(int(a.dur * FPS)):
    t = k / FPS; e = env[min(k, len(env) - 1)]; tk = talk[min(k, len(talk) - 1)]
    blink = (t % 3.7) < 0.12; op = e > 0.15
    b = (closed_nm if blink else no_mouth).copy() if op else (closed if blink else im).copy()
    if blink:
        for i in eyes:
            ex, ey, ew, eh, _ = st[i]; cv2.ellipse(b, (ex + ew // 2, ey + int(eh * .6)), (ew // 2 + 2, 6), 0, 0, 180, INK, 7, cv2.LINE_AA)
    if op:
        w, h = int(sw * (0.7 + 0.45 * e)), int(10 + 48 * e); c = (mcx, mcy + h // 3)
        cv2.ellipse(b, c, (w // 2, h // 2), 0, 0, 360, (40, 30, 70), -1, cv2.LINE_AA)
        if h > 14: cv2.ellipse(b, (c[0], c[1] + h // 4), (w // 3, h // 5), 0, 0, 360, (110, 110, 235), -1, cv2.LINE_AA)
        cv2.ellipse(b, c, (w // 2, h // 2), 0, 0, 360, INK, 4, cv2.LINE_AA)
    rgba = cv2.merge([*cv2.split(b), alpha])
    M = cv2.getRotationMatrix2D((float(mcx), float(y1)), 2.5 * tk * np.sin(t * 2 * np.pi * .45), 1.0)
    M[1, 2] -= 6 * e + 3 * tk * np.sin(t * 2 * np.pi * 1.6)
    rgba = cv2.warpAffine(rgba, M, (im.shape[1], im.shape[0]), borderValue=(0, 0, 0, 0))
    bb, g, r, al = cv2.split(rgba); g = np.minimum(g, np.maximum(bb, r))
    cv2.imwrite(os.path.join(fd, f"{k:05d}.png"), cv2.resize(cv2.merge([bb, g, r, al])[y0:y1, x0:x1], (W, a.height), interpolation=cv2.INTER_AREA))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(fd, "%05d.png"), "-c:v", "qtrle", "-pix_fmt", "argb", os.path.join(a.out, "overlay.mov")], check=True)
print("overlay.mov", W, a.height)
````

## scripts/run.py

````python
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
    S = json.load(open(script, encoding="utf-8")) if exists(script) else []
    empty = [s["id"] for s in S if not (s.get("new") or "").strip()]
    missing = [s["id"] for s in S if not glob.glob(os.path.join(vdir, f's{s["id"]:02d}.*'))]
    final = P(C.get("output", str(out / "final.mp4")))
    if method == "A":
        char_src_ok, char_src = exists(P(ch.get("base"))), f'綠幕角色圖 {ch.get("base", "（未設定 character.base）")}'
    elif method == "B":
        g = P(ch.get("groups"))
        clips = [] if not exists(g) else [str((Path(g).parent / x["clip"]).resolve()) for x in json.load(open(g, encoding="utf-8"))]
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
S = json.load(open(script, encoding="utf-8"))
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
        groups = json.load(open(P(ch["groups"]), encoding="utf-8"))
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
````

## scripts/transcribe.py

````python
#!/usr/bin/env python3
"""Transcribe the original narration into sentences with timestamps (Traditional Chinese).
Usage: transcribe.py VIDEO script.json [--model small]
Writes [{"id":1,"start":1.76,"end":5.60,"orig":"...","new":""}, ...]
Check and fix the text by hand afterwards; then fill "new" with the rewritten line.
"""
import common  # utf-8 console on Windows
import sys, json, re, subprocess, argparse
import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--model", default="small")
a = ap.parse_args()
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
audio = np.frombuffer(pcm, np.float32)
m = WhisperModel(a.model, device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, language="zh", word_timestamps=True, initial_prompt="以下是繁體中文的句子。")
words = [w for s in segs for w in s.words]
try:
    from opencc import OpenCC; cc = OpenCC("s2twp").convert
except Exception:
    cc = lambda x: x
out, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    gap = words[i + 1].start - w.end if i + 1 < len(words) else 9
    if re.search(r"[。！？；，,.!?]$", w.word.strip()) and gap > 0.25 or gap > 0.45:
        txt = cc("".join(x.word for x in cur).strip())
        out.append({"id": len(out) + 1, "start": round(cur[0].start, 2), "end": round(cur[-1].end, 2), "orig": txt, "new": ""})
        cur = []
json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for s in out: print(f'{s["id"]:2d} {s["start"]:6.2f}-{s["end"]:6.2f} {s["orig"]}')
````

## scripts/veo_lipsync.py

````python
#!/usr/bin/env python3
"""Method B — talking clips from a video AI (e.g. Veo), mouth timing aligned to the final voice by DTW.
Each clip must say the SAME words as the final voice for its sentence group, and should start AND end
on the same character image (start frame = end frame), so clips join without the character changing.
Usage: veo_lipsync.py groups.json placed.json voice.wav OUT_DIR --dur 76.1 [--height 300] [--crop x0,x1,y0,y1]
groups.json: [{"clip": "path/c0.mp4", "ids": [1, 2]}, ...]  (ids = sentence ids that clip speaks)
Writes OUT_DIR/overlay.mov.
"""
import common  # utf-8 console on Windows
import os, glob, json, argparse, subprocess
import numpy as np, cv2, librosa
from scipy.ndimage import uniform_filter1d
ap = argparse.ArgumentParser(); ap.add_argument("groups"); ap.add_argument("placed"); ap.add_argument("voice"); ap.add_argument("out")
ap.add_argument("--dur", type=float, required=True); ap.add_argument("--height", type=int, default=300)
ap.add_argument("--crop", default="330,950,30,720")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); FPS, FSR, HOP = 24, 16000, 160
X0, X1, Y0, Y1 = map(int, a.crop.split(","))
P = {s["id"]: s for s in json.load(open(a.placed, encoding="utf-8"))}
G = json.load(open(a.groups, encoding="utf-8"))
load = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(FSR), "-"], capture_output=True).stdout, np.float32).copy()
def feats(y):
    m = librosa.feature.mfcc(y=y, sr=FSR, n_mfcc=13, hop_length=HOP, n_fft=512)
    e = np.log(librosa.feature.rms(y=y, frame_length=512, hop_length=HOP) + 1e-4)
    f = np.vstack([m[1:], 2 * e]); return (f - f.mean(1, keepdims=True)) / (f.std(1, keepdims=True) + 1e-6)
voice = load(a.voice); clips = []
for g in G:
    y = load(g["clip"]); iv = librosa.effects.split(y, top_db=30, frame_length=1024, hop_length=HOP)
    vs, ve = iv[0][0] / FSR, iv[-1][1] / FSR; ts, te = P[g["ids"][0]]["vstart"], P[g["ids"][-1]]["vend"]
    _, wp = librosa.sequence.dtw(X=feats(voice[int(ts * FSR):int(te * FSR)]), Y=feats(y[int(vs * FSR):int(ve * FSR)]))
    wp = wp[::-1]; u = np.arange(0, te - ts, 1 / FPS)
    v = np.maximum.accumulate(uniform_filter1d(np.interp(u, wp[:, 0] * HOP / FSR, wp[:, 1] * HOP / FSR), 5))
    cap = cv2.VideoCapture(g["clip"]); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    clips.append(dict(fr=fr, n=len(fr), vs=vs, ve=ve, ts=ts, te=te, u=u, v=np.clip(v, 0, ve - vs) + vs))
    print(os.path.basename(g["clip"]), f"speech {vs:.2f}-{ve:.2f} -> {ts:.2f}-{te:.2f}")
N = int(a.dur * FPS); sched = [None] * N
for gi, c in enumerate(clips):
    for j, t in enumerate(c["u"]):
        k = int(round((c["ts"] + t) * FPS))
        if 0 <= k < N: sched[k] = (gi, c["v"][j])
def fill(n0, n1, prev, nxt):  # tail of prev clip (back to neutral pose), hold, head of next clip
    if n1 <= n0: return
    tail = clips[prev]["n"] / FPS - clips[prev]["ve"] if prev is not None else 0
    head = clips[nxt]["vs"] if nxt is not None else 0
    g = (n1 - n0) / FPS; k = min(1.0, g / (tail + head)) if tail + head > 0 else 1.0
    for n in range(n0, n1):
        t = (n - n0) / FPS
        if prev is not None and t < tail * k: sched[n] = (prev, clips[prev]["ve"] + t / k)
        elif nxt is not None and t >= g - head * k: sched[n] = (nxt, (t - (g - head * k)) / k)
        else: sched[n] = (nxt, 0.0) if nxt is not None else (prev, clips[prev]["n"] / FPS - .05)
B = [(int(round(c["ts"] * FPS)), int(round(c["te"] * FPS))) for c in clips]
fill(0, B[0][0], None, 0)
for i in range(len(clips) - 1): fill(B[i][1], B[i + 1][0], i, i + 1)
fill(B[-1][1], N, len(clips) - 1, None)
def key(im):
    al = 255 - cv2.inRange(cv2.cvtColor(im, cv2.COLOR_BGR2HSV), (35, 70, 70), (85, 255, 255))
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((2, 2), np.uint8)), (3, 3), 0)
    b, g, r = cv2.split(im); return cv2.merge([b, np.minimum(g, np.maximum(b, r)), r, al])
get = lambda gi, t: clips[gi]["fr"][min(clips[gi]["n"] - 1, max(0, int(round(t * FPS))))]
W = int(round((X1 - X0) * a.height / (Y1 - Y0) / 2) * 2); fd = os.path.join(a.out, "fr"); os.makedirs(fd, exist_ok=True)
for f in glob.glob(os.path.join(fd, "*.png")): os.remove(f)
last, prev = -99, None
for n in range(N):
    gi, t = sched[n]; im = get(gi, t)
    if n and sched[n - 1][0] != gi: last, prev = n, sched[n - 1]
    if n - last < 6 and prev:  # 0.25 s cross-fade at clip switches
        w = (n - last + 1) / 7; im = cv2.addWeighted(get(prev[0], prev[1] + (n - last + 1) / FPS), 1 - w, im, w, 0)
    cv2.imwrite(os.path.join(fd, f"{n:05d}.png"), cv2.resize(key(im)[Y0:Y1, X0:X1], (W, a.height), interpolation=cv2.INTER_AREA))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(fd, "%05d.png"), "-c:v", "qtrle", "-pix_fmt", "argb", os.path.join(a.out, "overlay.mov")], check=True)
print("overlay.mov", W, a.height)
````
