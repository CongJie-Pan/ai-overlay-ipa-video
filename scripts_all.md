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
    "praat-parselmouth>=0.4.5",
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
height_D = 260        # 做法 D（全身卡通）角色高度 px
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
| V053 小Q・試作 7（定稿） | AI 生成的全身和手勢，畫面「很好」；聲音清理後可接受 | 製作端 |
| 小Q 聲音「甲3」 | 台灣人念再換成 Skye，並對齊原版音色 | 製作端 |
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
| V053 小Q・單張圖只動嘴 | 太單調，要有肢體動作、思考和表情 | 製作端 |
| V053 小Q・程式畫身體（試作 3、4） | 身體不好看 | 製作端 |
| V053 小Q・胸口藍點、眉毛 | 要忠於原本的設計 | 製作端 |
| V053 小Q・換聲後沒清理、音效疊到話上 | 聽起來有雜訊、不乾淨 | 製作端 |
| 開源對嘴 LongCat 試片 | 嘴型偏大、小Q 長出眉毛 | 製作端 |
| 配音・硬拉音高的活潑版 | 太 outgoing，平穩版比較舒服 | 製作端 |
| 小梅・套用「看見自然」哥哥的風格 | 和小梅一般老師的人設不合 | 製作端 |
| 試剪・自己加停格出題 | 要保持原片連續 | 製作端 |
| 台詞・「好朋友」「手牽手」「洗澡」 | 對六年級太幼稚 | 製作端 |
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
id = "noise"
method = ""
who = "人"
ask = "戴耳機聽，人聲乾淨嗎？（沒有沙沙聲、滴答聲，也沒有音效疊在說話上）"
why = "V053 試作 5、6 連續兩版被說聲音不乾淨。"

[[q]]
id = "body"
method = "D"
who = "人"
ask = "角色的手、眼睛和身體每一段都和角色圖一樣，手勢也配合當下的台詞嗎？"
why = "V053：AI 片段長出五根手指、眉毛、藍眼睛，還多畫一台腳踏車。"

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
- 做法（A／B／C／D）：
- 原片與範圍：
- 原片授權（能不能改作、出處）：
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
                 ("scipy", "scipy"), ("numpy", "numpy"), ("opencc", "opencc-python-reimplemented"), ("pyloudnorm", "pyloudnorm"), ("parselmouth", "praat-parselmouth")]:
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
ap.add_argument("--method", choices=["A", "B", "C", "D"]); ap.add_argument("--out", default="檢查")
a = ap.parse_args(); need_ffmpeg()
if not a.video and not a.text: sys.exit("請給成品影片，或用 --text 只查台詞和配音檔")
if a.video and not a.method: sys.exit("檢查成品要加 --method A、B、C 或 D")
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

## scripts/make_bgm.py

````python
#!/usr/bin/env python3
"""輕背景音樂＋音效，全部由程式合成（沒有用別人的音樂，沒有授權問題），並和配音混音。
用法: make_bgm.py voice.wav OUT_DIR --dur 42.5 [--sfx sfx.json] [--lufs -16]
sfx.json = [[秒, 種類, 音量], ...]，種類: pop（開場、換話題）、up／down（滑音）、ding（答對、驚喜）；音量約 0.2–0.45。
音效只放在沒有說話的空檔，疊在話上會像雜訊（V053 試作 5 被退回的原因之一）；疊到時會提醒。
輸出: mix.wav（整體響度 -16 LUFS）、music.wav、sfx.wav。音樂比人聲低 21 dB，說話時再降 5 dB。"""
import argparse,json,os,subprocess,numpy as np,librosa,soundfile as sf,pyloudnorm
from common import need_ffmpeg
from scipy.signal import butter,sosfiltfilt,fftconvolve
ap=argparse.ArgumentParser();ap.add_argument("voice");ap.add_argument("out");ap.add_argument("--dur",type=float,required=True);ap.add_argument("--sfx");ap.add_argument("--lufs",type=float,default=-16)
a=ap.parse_args();need_ffmpeg();od,D=a.out,a.dur;SR=48000;N=int(D*SR);rng=np.random.default_rng(1)
v,_=librosa.load(a.voice,sr=SR,mono=True);v=v.astype(float);v=np.pad(v,(0,max(0,N-len(v))))[:N]
hz=lambda m:440*2**((m-69)/12)
def put(b,x,t,g=1):
    i=int(t*SR);x=x[:max(0,len(b)-i)];b[i:i+len(x)]+=g*x
def mallet(m,d=1.1):      # 柔和木琴
    t=np.arange(int(d*SR))/SR;f=hz(m);x=np.sin(2*np.pi*f*t)*np.exp(-t*5)+.22*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*22);return x*np.minimum(1,t/.004)
def pad(ms,d):
    t=np.arange(int(d*SR))/SR;e=np.minimum(1,t/.7)*np.minimum(1,(d-t)/.7);return e*sum(np.sin(2*np.pi*hz(m)*t+i)+.4*np.sin(2*np.pi*hz(m)*1.003*t) for i,m in enumerate(ms))/len(ms)
lp=lambda x,f:sosfiltfilt(butter(2,f,"low",fs=SR,output="sos"),x)
# 音樂：92 BPM，每和弦兩小節一半
bt=60/92;mu=np.zeros(N);CH=[(48,[60,64,67]),(45,[60,64,69]),(41,[60,65,69]),(43,[59,62,67])]
PAT=[0,None,2,None,1,None,2,1];k=0;t=0
while t<D:
    b,c=CH[k%4];put(mu,pad([x-12 for x in c]+[c[0]],bt*4+.7),t,.16);put(mu,mallet(b,1.6),t,.45);put(mu,mallet(b+7,1.2),t+2*bt,.25)
    for j,p in enumerate(PAT):
        if p is not None:put(mu,mallet(c[p]+12),t+j*bt/2+rng.uniform(0,.008),.26+.05*(j%4==0))
    t+=bt*4;k+=1
ir=rng.normal(0,1,int(1.1*SR))*np.exp(-np.arange(int(1.1*SR))/SR*6);ir=lp(ir,4000);ir/=np.sqrt((ir**2).sum())
mu=lp(mu+.22*fftconvolve(mu,ir)[:N],3800)
tt=np.arange(N)/SR;mu*=np.minimum(1,tt/.8)*np.clip((D-tt)/1.8,0,1)
# 音效：短、輕
fx=np.zeros(N)
def pop(f=520,d=.11):t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(f*t+f*2.2*t*t))*np.exp(-t*32)*np.minimum(1,t/.003)
def slide(f0,f1,d):t=np.linspace(0,1,int(d*SR));f=f0*(f1/f0)**t;return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t)**.8
KIND={"pop":lambda:pop(),"up":lambda:slide(420,760,.22),"down":lambda:slide(560,330,.4),"ding":lambda:mallet(88)}
E=[(t,KIND[k](),g) for t,k,g in (json.load(open(a.sfx,encoding="utf-8")) if a.sfx else [])]
for t,x,g in E:put(fx,x,t,g)
fx=fx+.12*fftconvolve(fx,ir)[:N]
# 音量：音樂比人聲低，說話時再往下壓
en=np.sqrt(np.maximum(0,lp(v**2,3)));act=en>.02;rv=np.sqrt((v[act]**2).mean());db=lambda x:10**(x/20)
mu*=rv*db(-21)/np.sqrt((mu[SR:-2*SR]**2).mean());
for t,x,g in E:
    i=int(t*SR);n=int(min(len(x),.25*SR))
    if act[i:i+n].mean()>.3:print(f"⚠ {t} 秒的音效疊到說話，請移到空檔")
duck=np.clip(lp(act.astype(float),1.2),0,1);mu*=db(-5*duck)
fx*=rv*db(-4)/max(abs(fx).max(),1e-9)
r=lambda x,m:20*np.log10(np.sqrt((x[m]**2).mean())/rv)
print("music vs voice dB: talking %.1f, gaps %.1f; sfx peak vs voice rms %.1f"%(r(mu,act),r(mu,~act),20*np.log10(max(abs(fx).max(),1e-9)/rv)))
os.makedirs(od,exist_ok=True);mix=v+mu+fx;mix*=10**((a.lufs-pyloudnorm.Meter(SR).integrated_loudness(mix))/20)
for n,x in(("mix",mix),("music",mu),("sfx",fx)):sf.write(f"{od}/{n}.wav",x,SR,subtype="FLOAT")
# 少數突出的峰值用限幅器壓到 -1.5 dBTP 以下，整體響度不變
t=f"{od}/_raw.wav";os.replace(f"{od}/mix.wav",t);subprocess.run(["ffmpeg","-v","error","-y","-i",t,"-af","aresample=192000,alimiter=limit=0.8:level=false,aresample=48000","-c:a","pcm_s16le",f"{od}/mix.wav"],check=True);os.remove(t)
y,_=sf.read(f"{od}/mix.wav");print("mix %.1f LUFS, peak %.1f dBFS"%(pyloudnorm.Meter(SR).integrated_loudness(y),20*np.log10(abs(y).max())))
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

## scripts/mascot_clips_h3.py

````python
"""做法 D：在 Colab 用 MiniMax H3（ComfyUI）把一張綠幕角色圖變成動作片段。只在 Colab 執行，不用裝在自己的電腦。
用法: python mascot_clips_h3.py 名稱:seed:步數:加速版 ...    例: python mascot_clips_h3.py c1:2:8:1 c2:2:8:1
事前準備: ComfyUI 在 /content/ComfyUI，4 個模型檔（共約 42 GB）從 https://huggingface.co/Comfy-Org/MiniMax-H3 下載，照原本的子資料夾放進 models/：
  diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors
  loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors
  text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors
  vae/minimax_h3_video_vae_int8_convrot.safetensors
768×768 綠幕全身角色圖存成 /content/ComfyUI/input/mascot.png。
輸出: /content/clips/<名稱>_s<seed>_<步數>t.mp4（24 fps）。新動作寫進 /content/clips.json：{"名稱": ["英文動作", 格數]}。
每段首尾都用同一張圖，所以片段可以任意接。下面 8 段動作取自 V053（8 步加速版）；外觀描述是最後定稿的寫法。"""
import json,os,sys,time,subprocess,urllib.request,urllib.error,glob,shutil
C='/content/ComfyUI'
# 只描述想要的樣子。寫「不要眉毛／藍眼睛」反而會長出來（V053 實測），所以這裡沒有否定句的外觀描述。
BASE=("The first and last pictures are the same drawing: a cute 2D cartoon mascot, a soft cream-white plush-like figure, full body, flat hand-drawn picture-book style, round head, rounded ears, tiny smile, plain round belly, short arms with mitten hands, short legs, thick black outlines, soft lavender shading. "
"Its eyes are two simple flat pure-black ovals, identical to the first picture in every frame; the eyes stay open the whole time. The face has only two eyes and one tiny mouth. "
"One continuous shot, locked static camera. The mascot stays in the same spot, same size, same drawing style and proportions from start to end; feet stay planted. The background is one flat solid pure green from edge to edge, and the mascot is the only thing in the picture. "
"The mouth stays a small closed smile. Smooth, lively, expressive cartoon acting with clear big arm gestures. The face keeps facing the viewer. The hands are always the same simple rounded mittens as in the first picture: one thumb and one solid rounded shape. Action: ")
END=' At the end it returns smoothly to the relaxed standing pose with both arms down, exactly like the last picture. Audio: silence.'
CL={
"c1": [
"it raises its arm on the left side of the picture and waves hello cheerfully for the first second and a half, eyes curving into happy arcs, then brings both hands together in front of its chest and opens both arms wide to the sides, presenting something big, leaning forward a little with excitement.",
107
],
"c2": [
"it turns its body slightly and points clearly with one arm up toward the upper left side of the picture, looking there with its eyes, nods its head twice while still pointing, then lowers the arm.",
107
],
"c3": [
"it brings its two mitten hands together in front of its chest, then rolls its two hands around each other in front of its belly like turning gears for two seconds, then raises one arm high and swings it in a big happy circle, bouncing slightly.",
141
],
"c4": [
"it hops a little in surprise with both arms lifting out to the sides; then it tilts its head to one side and rests one mitten under its chin, below the mouth, thinking, the whole mouth staying visible; then it opens the other arm toward the left side of the picture as if explaining, and slowly tilts its head the other way, still thinking.",
124
],
"c5": [
"it leans and points with one arm toward the left side of the picture, moving the arm slowly in a circle as if following a turning wheel; then both hands fly up in amazement; then it bounces with joy with both arms raised, eyes curving into happy arcs.",
158
],
"c6": [
"it holds both mitten fists forward side by side at chest height and rocks its whole body left and right and up and down in a quick happy rhythm, like marching on the spot, hands empty; then it points happily with one open arm toward the left side of the picture, eyes curving into happy arcs.",
107
],
"c7": [
"it stretches one arm out to the left side of the picture and leans that way, then stretches the other arm out to the right side of the picture and leans that way, then shrugs with both arms open and head tilted, curious.",
107
],
"c8": [
"it rolls both fists forward in circles in front of its belly while leaning its body to the left, then stops, then rolls both fists the opposite way while leaning back to the right, then gives a happy little wave with one hand.",
192
]
}
if os.path.exists('/content/clips.json'):CL.update(json.load(open('/content/clips.json')))
def wf(name,act,length,seed,steps,turbo,w=768,h=768):
    g={
    'v':['VAELoader',dict(vae_name='minimax_h3_video_vae_int8_convrot.safetensors')],
    'c':['CLIPLoader',dict(clip_name='qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors',type='minimax',device='default')],
    'u':['UNETLoader',dict(unet_name='minimax_h3_fl2va_pruned_int8_convrot.safetensors',weight_dtype='default')],
    'i':['LoadImage',dict(image='mascot.png')],
    'n':['RandomNoise',dict(noise_seed=seed)],
    's':['KSamplerSelect',dict(sampler_name='res_multistep')],
    'e':['MiniMaxH3ImageToVideo',dict(clip=['c',0],vae=['v',0],first_frame=['i',0],last_frame=['i',0],prompt=BASE+act+END,width=w,height=h,length=length)],
    'd':['VAEDecode',dict(samples=['k',0],vae=['v',0])],
    'cv':['CreateVideo',dict(images=['d',0],fps=24)],
    'o':['SaveVideo',dict(video=['cv',0],filename_prefix=name,format='auto',codec='auto')]}
    m='u'
    if turbo:
        g['l']=['LoraLoaderModelOnly',dict(model=['u',0],lora_name='minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors',strength_model=1.0)];m='l'
    g['b']=['BasicScheduler',dict(model=[m,0],scheduler='simple',steps=steps,denoise=1.0)]
    g['g']=['BasicGuider',dict(model=[m,0],conditioning=['e',0])]
    g['k']=['SamplerCustomAdvanced',dict(noise=['n',0],guider=['g',0],sampler=['s',0],sigmas=['b',0],latent_image=['e',1])]
    return {k:dict(class_type=a,inputs=b) for k,(a,b) in g.items()}
def req(p,d=None):
    r=urllib.request.Request('http://127.0.0.1:8188'+p,data=None if d is None else json.dumps(d).encode(),headers={'Content-Type':'application/json'})
    try:return json.loads(urllib.request.urlopen(r,timeout=30).read())
    except urllib.error.HTTPError as e:return dict(err=e.read().decode()[:3000])
def up():
    try:req('/queue');return True
    except Exception:return False
if not up():
    subprocess.Popen(f'cd {C} && nohup python main.py --disable-auto-launch > /content/comfy.log 2>&1',shell=True,start_new_session=True)
    for _ in range(90):
        if up():break
        time.sleep(2)
os.makedirs('/content/clips',exist_ok=True)
for a in sys.argv[1:]:
    n,seed,steps,turbo=a.split(':');act,L=CL[n];t=time.time();tag=f'{n}_s{seed}_{steps}{"t" if turbo=="1" else ""}'
    r=req('/prompt',dict(prompt=wf(tag,act,L,int(seed),int(steps),turbo=='1')))
    if 'prompt_id' not in r:print('[H3] FAIL',tag,json.dumps(r)[:2500],flush=True);continue
    while 1:
        h=req('/history/'+r['prompt_id'])
        if r['prompt_id'] in h:break
        time.sleep(2)
    st=h[r['prompt_id']]['status'];f=sorted(glob.glob(f'{C}/output/{tag}_*.mp4'))
    if f:shutil.copy(f[-1],f'/content/clips/{tag}.mp4')
    print('[H3]',tag,st['status_str'],'%.0fs'%(time.time()-t),'' if f else json.dumps(st)[-1800:],flush=True)
print('[H3] ALLDONE',flush=True)
````

## scripts/mascot_overlay.py

````python
#!/usr/bin/env python3
"""做法 D：AI 生成的綠幕動作片段 → 去背、擦掉 AI 畫的嘴、照配音逐格畫嘴，輸出透明疊加影片。
用法: mascot_overlay.py voice.wav plan.json overlay.mov --dur 42.5 [--height 390] [--fps 30]
plan.json = [[開始秒, 結束秒, "片段.mp4", 片段起始格, 片段結束格], ...]
  片段路徑相對 plan.json；片段會自動變速填滿這段時間。最後可加 {"55": 56}，表示第 55 格改用第 56 格（跳過怪異的單格）。
--height 是輸出影片的像素（1920×1080 用 390，1280×720 用 260）。
只適用淺色臉、兩顆黑色橢圓眼睛、一張小嘴的角色（例：小Q）；會順便擦掉多長出的眉毛、補黑眼睛反光。
輸出接 compose.py 疊到背景上。V053 驗證過（768×768、24 fps 的片段）。"""
import argparse,json,os,subprocess,math
import numpy as np,cv2,librosa
from common import need_ffmpeg
ap=argparse.ArgumentParser()
for k in("voice","plan","out"):ap.add_argument(k)
ap.add_argument("--dur",type=float,required=True);ap.add_argument("--t0",type=float,default=0);ap.add_argument("--height",dest="h",type=int,default=390);ap.add_argument("--fps",type=int,default=30)
a=ap.parse_args();need_ffmpeg();FPS=a.fps;S=16
y,SR=librosa.load(a.voice,sr=24000);hop=SR//FPS
rms=librosa.feature.rms(y=y,frame_length=hop*2,hop_length=hop)[0]
env=np.clip(rms/(np.percentile(rms[rms>1e-3],88)+1e-6),0,1)**.8;env=np.convolve(env,[.2,.6,.2],"same")
cen=librosa.feature.spectral_centroid(y=y,sr=SR,n_fft=2048,hop_length=hop)[0];on=env>.15
lo,hi=np.percentile(cen[on],[15,85]);wid=np.convolve(np.clip((cen-lo)/(hi-lo),0,1),[.25,.5,.25],"same")
def key(f):
    f=f.astype(np.int16);b,g,r=f[...,0],f[...,1],f[...,2];m=np.maximum(b,r);d=g-m
    al=np.clip(255-(d.astype(np.int32)-18)*255//110,0,255).astype(np.uint8);g=np.minimum(g,m)
    n,lab,st,_=cv2.connectedComponentsWithStats((al>40).astype(np.uint8))
    if n>2:
        k=1+int(np.argmax(st[1:,4]));keep=cv2.dilate((lab==k).astype(np.uint8),np.ones((5,5),np.uint8));al=al*keep
    return np.dstack([b,g,r,al]).clip(0,255).astype(np.uint8)
def face(rg):
    """找兩眼和嘴（頭部輪廓內的獨立黑塊）"""
    dk=((rg[...,:3].max(2)<95)&(rg[...,3]>200)).astype(np.uint8);n,lab,st,ce=cv2.connectedComponentsWithStats(dk)
    H=rg.shape[0];ys=np.where(rg[...,3].max(1)>128)[0];top=ys[0]
    c=[(i,*st[i],*ce[i]) for i in range(1,n) if 25<st[i][4]<6000 and top+30<ce[i][1]<top+.62*(ys[-1]-top)]
    return lab,c
class Cap:
    def __init__(s,p):
        v=cv2.VideoCapture(p);s.f=[]
        if not v.isOpened():raise SystemExit(f"讀不到片段：{p}")
        while 1:
            ok,f=v.read()
            if not ok:break
            s.f.append(f)
INK=(24,22,24,255);RED=(110,110,235,255);q=lambda p:(int(round(p[0]*S)),int(round(p[1]*S)))
def mouth(rg,c,ang,sc,e,w,erase):
    (mx,my)=c;out=rg
    if erase is not None:
        m=cv2.dilate(erase,np.ones((9,9),np.uint8));x,y,ww,hh=cv2.boundingRect(m);p=14
        y0,y1,x0,x1=max(0,y-p),y+hh+p,max(0,x-p),x+ww+p
        out[y0:y1,x0:x1,:3]=cv2.inpaint(out[y0:y1,x0:x1,:3].copy(),m[y0:y1,x0:x1],5,cv2.INPAINT_TELEA)
    A=math.degrees(ang)
    if e<=.15:
        cv2.ellipse(out,q((mx,my-6*sc)),q((21*sc,14*sc)),A,15,165,INK,max(2,int(8*sc)),cv2.LINE_AA,4);return
    mw,mh=(17+12*w+4*e)*sc,(5+17*e)*(1.12-.25*w)*sc
    cc=(mx,my+mh*.35)
    if w>.35:
        th=np.linspace(0,np.pi,24);P=[(-mw+2*mw*u,-3*sc*math.sin(math.pi*u)) for u in np.linspace(0,1,12)]+[(mw*math.cos(t),mh*1.7*math.sin(t)) for t in th]
        ca,sa=math.cos(ang),math.sin(ang);P=np.array([q((mx+u*ca-v*sa,my+u*sa+v*ca)) for u,v in P],np.int32)
        cv2.fillPoly(out,[P],(40,30,70,255),cv2.LINE_AA,4)
        if mh>10*sc:cv2.ellipse(out,q((mx-mh*1.1*sa,my+mh*1.1*ca)),q((mw*.5,mh*.32)),A,0,360,RED,-1,cv2.LINE_AA,4)
        cv2.polylines(out,[P],True,INK,max(2,int(7*sc)),cv2.LINE_AA,4)
    else:
        cv2.ellipse(out,q(cc),q((mw,mh)),A,0,360,(40,30,70,255),-1,cv2.LINE_AA,4)
        if mh>10*sc:cv2.ellipse(out,q((cc[0],cc[1]+mh*.45)),q((mw*.6,mh*.32)),A,0,360,RED,-1,cv2.LINE_AA,4)
        cv2.ellipse(out,q(cc),q((mw,mh)),A,0,360,INK,max(2,int(7*sc)),cv2.LINE_AA,4)
def fill(m):
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);o=np.zeros_like(m);cv2.drawContours(o,c,-1,255,-1);return o
def track(fr):
    """逐格找嘴的位置與臉的傾斜；找不到就內插"""
    T=[];pm=None;A0=None
    for f in fr:
        rg=key(f);lab,c=face(rg);best=None
        eyes=[z for z in c if z[5]>120]
        for i in range(len(eyes)):
            for j in range(i+1,len(eyes)):
                A,B=sorted((eyes[i],eyes[j]),key=lambda z:z[6]);dx,dy=B[6]-A[6],B[7]-A[7]
                if 70<dx<190 and abs(dy)<.45*dx and .4<A[5]/B[5]<2.5:
                    mid=((A[6]+B[6])/2,(A[7]+B[7])/2);s=-abs(dx-122)-(0 if pm is None else .5*math.hypot(mid[0]-pm[0],mid[1]-pm[1]))
                    if best is None or s>best[0]:best=(s,A,B,mid)
        if best is None:T.append(None);continue
        _,A,B,mid=best;pm=mid;ang=math.atan2(B[7]-A[7],B[6]-A[6]);mo=None
        for z in c:
            if z[0] in(A[0],B[0]):continue
            u=(z[6]-mid[0])*math.cos(ang)+(z[7]-mid[1])*math.sin(ang);v=-(z[6]-mid[0])*math.sin(ang)+(z[7]-mid[1])*math.cos(ang)
            if abs(u)<45 and 12<v<95 and (mo is None or z[5]>mo[5]):mo=z
        bw=np.zeros(lab.shape,np.uint8);alt=None
        if mo is None:
            i16=rg.astype(np.int16);red=(i16[...,2]-i16[...,0]>80)&(rg[...,2]>120);Y,X=np.mgrid[0:lab.shape[0],0:lab.shape[1]]
            U=(X-mid[0])*math.cos(ang)+(Y-mid[1])*math.sin(ang);V=-(X-mid[0])*math.sin(ang)+(Y-mid[1])*math.cos(ang);red&=(abs(U)<45)&(V>5)&(V<85)
            if red.sum()>40:
                g=cv2.dilate(red.astype(np.uint8)*255,np.ones((17,17),np.uint8));g[V>V[red].max()+4]=0;alt=((X[red].mean(),Y[red].mean()-6),g)
        for z in c:
            if z[0] in(A[0],B[0]) or z[5]>500:continue
            u=(z[6]-mid[0])*math.cos(ang)+(z[7]-mid[1])*math.sin(ang);v=-(z[6]-mid[0])*math.sin(ang)+(z[7]-mid[1])*math.cos(ang)
            if abs(u)<105 and -75<v<-20:bw[lab==z[0]]=255
        ey=fill(((lab==A[0])|(lab==B[0])).astype(np.uint8)*255);ey=ey if min(A[5],B[5])>450 else None
        if A0 is None:A0=(A[5]+B[5])/2
        hf=[(z[0],(z[1]+z[3]/2,z[2]+z[4]/2),z[4]) for z in(A,B)] if .3*A0<(A[5]+B[5])/2<.86*A0 and min(A[5]/(A[3]*A[4]),B[5]/(B[3]*B[4]))>.6 else None
        T.append(dict(hf=hf,lab0=lab if hf else None,bw=bw if bw.any() else None,ey=ey,mid=mid,ang=ang,d=math.hypot(B[6]-A[6],B[7]-A[7]),m=(alt[0] if alt else None) if mo is None else (mo[6],mo[7]),lab=(alt[1] if alt else None) if mo is None else fill((lab==mo[0]).astype(np.uint8)*255)))
    return T
if __name__=="__main__":
    root=os.path.dirname(os.path.abspath(a.plan));plan=[x for x in json.load(open(a.plan,encoding="utf-8")) if x[1]>a.t0 and x[0]<a.dur]
    if not plan:raise SystemExit("plan.json 在這段時間沒有任何片段")
    for x in plan:x[2]=os.path.join(root,x[2])
    caps={p[2]:Cap(p[2]) for p in plan};tr={k:track(v.f) for k,v in caps.items()}
    q0=key(next(iter(caps.values())).f[0]);ys=np.where(q0[...,3].max(1)>128)[0];sc=a.h/(ys[-1]-ys[0]);H0,W0=q0.shape[:2]
    W,H=int(W0*sc)//2*2,int((ys[-1]+14)*sc)//2*2
    for k,t in tr.items():print(k,len(t),"沒抓到眼睛",sum(x is None for x in t),"沒抓到嘴",sum(x is not None and x["m"] is None for x in t))
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","qtrle","-pix_fmt","argb",a.out],stdin=subprocess.PIPE)
    for i in range(round(a.t0*FPS),round(a.dur*FPS)):
        t=i/FPS;s=next((x for x in plan if x[0]<=t<x[1]),plan[-1]);u=(t-s[0])/(s[1]-s[0]);k=int(round(s[3]+u*(s[4]-s[3])));k=min(max(k,0),len(caps[s[2]].f)-1);k=s[5].get(str(k),k) if len(s)>5 else k
        rg=key(caps[s[2]].f[k]);T=tr[s[2]];x=T[k]
        e=env[min(i,len(env)-1)];w=wid[min(i,len(wid)-1)]
        if x is not None:
            if x["bw"] is not None:
                m=cv2.dilate(x["bw"],np.ones((9,9),np.uint8));rg[...,:3]=cv2.inpaint(rg[...,:3].copy(),m,5,cv2.INPAINT_TELEA)
            if x["ey"] is not None:
                br=(rg[...,:3].max(2)>=95)&(cv2.erode(x["ey"],np.ones((3,3),np.uint8))>0);rg[br,:3]=(12,14,14)
            if x["hf"] is not None:
                m=cv2.dilate(np.isin(x["lab0"],[h[0] for h in x["hf"]]).astype(np.uint8)*255,np.ones((9,9),np.uint8));rg[...,:3]=cv2.inpaint(rg[...,:3].copy(),m,5,cv2.INPAINT_TELEA)
                for _,pp,hh in x["hf"]:cv2.ellipse(rg,q(pp),q((13,max(7,hh*.45))),math.degrees(x["ang"]),0,360,(12,14,14,255),-1,cv2.LINE_AA,4)
            ds=x["d"]/122.;pos=(x["mid"][0]-math.sin(x["ang"])*46*ds,x["mid"][1]+math.cos(x["ang"])*46*ds)
            if x["m"] is not None:pos=x["m"]
            if x["lab"] is not None:mouth(rg,pos,x["ang"],1.2*ds,e,w,x["lab"])
        A=rg[...,3:4].astype(np.float32)/255;pm=np.dstack([rg[...,:3]*A,rg[...,3]]).astype(np.uint8)
        o=cv2.resize(pm[:ys[-1]+14],(W,H),interpolation=cv2.INTER_AREA).astype(np.float32);al=np.maximum(o[...,3:4],1);o[...,:3]=np.minimum(255,o[...,:3]*255/al)
        p.stdin.write(o.astype(np.uint8).tobytes())
    p.stdin.close();p.wait();print("size",W,H)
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

## scripts/record_pack.py

````python
#!/usr/bin/env python3
"""真人錄音 → 換聲（Higgsfield voice_change）前後的切句。把句子緊接在一起再換聲，只為說話的秒數付點數。
1) 打包: record_pack.py pack 錄音.mp3 phrases.json OUT [--segs segs.json]
   依停頓切成和 phrases.json 一樣多句，輸出 OUT/packed.wav（上傳去換聲）和 OUT/packed.json（每句位置）。
   錄音有重念、切出的句數對不上時會列出每段時間；把正確的寫成 segs.json：[[開始,結束], ...]（每句一組）再跑一次。
2) 拆開: record_pack.py unpack 換聲後.wav OUT/packed.json VOICE_DIR [--scale 1]
   輸出 VOICE_DIR/p01.wav…，接 layout_phrases.py。--scale 填 voice_match.py 印出的時間比例。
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
    P = json.load(open(a.phrases, encoding="utf-8"))["phrases"]; y, sr = librosa.load(a.rec, sr=None, mono=True); os.makedirs(a.out, exist_ok=True)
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
        x = fade(y[int(max(0, s - .04) * sr):int((e + .06) * sr)], sr, .02); o += [x, o[0]]; pos.append({"id": q["id"], "start": round(t, 3), "end": round(t + len(x) / sr, 3)}); t += len(x) / sr + GAP
    sf.write(os.path.join(a.out, "packed.wav"), np.concatenate(o), sr); json.dump(pos, open(os.path.join(a.out, "packed.json"), "w"))
    print(f"wrote packed.wav，{t:.1f} 秒（換聲約 {t / 10:.0f} 點，以服務報價為準）。句子和時間對不對，請聽過再上傳。")
else:
    y, sr = librosa.load(a.wav, sr=None, mono=True); os.makedirs(a.voice_dir, exist_ok=True)
    for q in json.load(open(a.pos)):
        x = y[int(max(0, q["start"] - .06) * a.scale * sr):int((q["end"] + .06) * a.scale * sr)]
        x = librosa.effects.trim(x, top_db=35)[0] if len(x) else x
        if not len(x): sys.exit(f"第 {q['id']} 句是空的，換聲結果可能比原檔短")
        sf.write(os.path.join(a.voice_dir, f"p{q['id']:02d}.wav"), fade(x, sr, .012), sr)
    print("wrote", a.voice_dir)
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

## scripts/voice_clean.py

````python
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
````

## scripts/voice_match.py

````python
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
````
