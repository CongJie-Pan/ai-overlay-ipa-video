# 環境、資料夾、背景影片

## 建議環境：Claude Code 的專案（不用在電腦裝東西）
組員每人各做一次，專案不能共用給別人。AI 帶他一項一項做：

1. **確認有 Projects**：打開 https://claude.ai/code/projects/browse ，要看得到「New project」。需要 Claude 付費方案；個人方案還在分批開放，看不到就先加入候補，暫時改用下面「在自己的電腦做」。
2. **加入技能**：在 https://claude.ai/customize/skills/yours 上傳負責人發的 `ai-overlay-ipa-video.skill`（裡面有角色素材，GitHub 上沒有）。
3. **連接 Higgsfield**：在 https://claude.ai/customize/connectors 加入並登入自己的帳號。Google Drive 可以一起連，方便讀影片清單。
4. **建立專案**：按「New project」取名，在 Context 上傳原片（和去字幕背景）。不用加 GitHub 儲存庫。
5. **開始**：在專案裡說「用 ai-overlay-ipa-video 技能，一步一步帶我把 V053 做成小Q版」。

給 AI：
- 雲端環境預設會擋住一些網站，`start.py` 會列出要加哪些網址。有修改環境的工具就直接提出，請組員在卡片按同意；沒有就請他到專案設定的 Environment，把網址加進 Allowed domains。
- 沒有中文字型時執行 `apt-get update && apt-get install -y fonts-noto-cjk`。
- 專案資料夾放在共用檔案區（`start.py` 的預設），不要只放在 `/tmp` 或技能資料夾，不然換討論串就不見了。
- 組員上傳的錄音和影片可能沒有副檔名，直接用就可以。

## 在自己的電腦做
- 組員只要對 AI 說「幫我下載並使用這個技能：https://github.com/CongJie-Pan/ai-overlay-ipa-video」；AI 照 `README.md` 開頭的「給 AI」做。技能資料夾已經在電腦上時，不用再下載一次，直接執行下面的安裝。
- 本文提到的腳本或檔案在技能資料夾裡找不到時（例如帳號裡的技能只更新了 SKILL.md），從上面的儲存庫下載最新版來用，不要自己重寫。
- 對組員說明路徑時，給完整的實際路徑（例：`C:\Users\小華\.claude\skills\ai-overlay-ipa-video`），不要只說 `~`。
- Windows：在技能資料夾開終端機，執行 `powershell -ExecutionPolicy Bypass -File setup_windows.ps1`（用 winget 裝 uv 與完整版 ffmpeg，再 `uv sync --frozen`、跑環境檢查）。
- macOS／Linux：`bash setup_mac_linux.sh`。
- 手動安裝：
  1. 安裝 [uv](https://docs.astral.sh/uv/)。
  2. 安裝含 libass 的 ffmpeg（Windows 用 Gyan.FFmpeg）。
  3. 在技能資料夾執行 `uv sync --frozen`。
  4. 執行 `uv run scripts/check_env.py`。
- 之後所有指令都用 `uv run --project <技能資料夾> <技能資料夾>/scripts/<腳本>`；在技能資料夾內可簡寫成 `uv run scripts/<腳本>`。下文的 `run.py` 皆指這種寫法。
- 生成服務（V038 實際用過、效果最好的）：
  - 角色圖、說話影片：Google Flow（Nano Banana 生圖、Veo 3.1 Fast 圖生影片）。
  - 配音：Higgsfield 的 `text2speech_v2`，引擎選 MiniMax（中文最自然）。V038 嚴肅男老師用 Holden、活潑角色用 Skye。
- **影片清單**：計畫的 Google 試算表（ID 寫在 `ipa_standard.toml` 的 `[sources]`），需設為「知道連結的任何人都可檢視」。讀不到時，`lookup_video.py --xlsx 來源與篩選.xlsx` 改讀本機檔。
- **去燒錄字幕：組員不用安裝。** 同一支影片的去字幕背景所有角色共用，由負責人統一用 video-subtitle-remover（YaoFANGUK，本機 GPU）製作，放到共用雲端，並把連結填進試算表的「去字幕背景」欄。`--status` 會顯示下載連結；沒有連結時，提示組員找負責人。

## 資料夾慣例
```
dev\<影片ID>試作\
├─ <ID>_原片_完整.mp4 / _mute.mp4 / _mute_no_sub.mp4
├─ <角色名>\
│   ├─ brief.md           ← 開工簡報（templates/brief.md）
│   ├─ handoff.md         ← 交接，換對話前重寫（templates/handoff.md）
│   ├─ 檢查\              ← check_output.py 產生的檢查表與對照圖
│   ├─ config.toml        ← 從 config_example.toml 複製
│   ├─ script.json        ← 逐句時間表＋改寫台詞
│   ├─ 文案.md
│   ├─ voice\s01.mp3 …
│   ├─ 綠幕角色圖.png（做法 A）／ 片段\ ＋ groups.json（做法 B）
│   ├─ out\               ← 中間檔（自動產生）
│   └─ 成品 mp4
└─ <ID>_試作紀錄.md
```

## 準備背景影片
**組員：** 從試算表「去字幕背景」欄的連結下載背景，存到 `config.toml` 的 `background` 路徑即可，然後跳到「逐句時間表」（script.md）。

**負責人（每支影片一次）：**
1. 轉出無聲版：`ffmpeg -i 原片.mp4 -an -c:v copy 原片_mute.mp4`。
2. 原片有燒錄字幕時，用 video-subtitle-remover 去字幕得到 `_mute_no_sub.mp4`（新字幕和原字幕不同，一定要去掉）。沒有 GPU 或沒裝這個工具時，用它的 LaMa 修補模型在 CPU 上只修字的筆劃（不要整塊框起來修），V053、V007、V067 都這樣做，看不到殘影；約 70 秒的影片要跑 30 分鐘以上。都做不到時，才用半透明深色字幕條蓋住原字幕。
   - 標題、零件名稱、題目卡是內容，要保留，先列出範圍再跑。
   - 跑完用程式逐格找殘留，再抽格和原片對照。
3. 上傳到共用雲端，把連結填進試算表「去字幕背景」欄。

`config.toml` 要填 `video_id`、`video`（含原旁白的原片，轉錄用）與 `background`。

## 不同 AI 的用法
| 使用的 AI | 入口 | 能做的事 | 組員要自己做的事 |
|---|---|---|---|
| Claude（建議）（含 Claude Code） | 把資料夾存成技能，或讀 `CLAUDE.md` | 執行腳本；可透過 Claude in Chrome 操作 Flow、透過 Higgsfield 連接器生成配音 | 試聽選聲音、確認文案、允許 Chrome 下載 |
| ChatGPT／Codex | Codex 讀 `AGENTS.md`；ChatGPT 上傳 `SKILL.md`＋`scripts_all.md` | Codex 能在本機執行；ChatGPT 網頁版負責引導、改寫、寫提示詞 | 在 Flow／Higgsfield 網頁生成素材；ChatGPT 網頁版時，自己在終端機執行指令並貼回結果 |
| Gemini（Antigravity、Gemini CLI） | 把資料夾放進技能資料夾，或讀 `GEMINI.md`；網頁版上傳 `SKILL.md` | Antigravity／CLI 能在本機執行；網頁版負責引導 | 同上 |
| 其他不能執行程式的 AI | 上傳 `SKILL.md`＋`scripts_all.md` | 引導、改寫腳本、寫 Flow 提示詞 | 自己執行指令並貼回結果 |

組員入門說明見 `START_HERE.md`。

## 檔案
- `scripts/`：
  - `run.py`：一鍵執行與 `--status`。
  - `lookup_video.py`：讀線上影片清單。
  - `check_env.py`。
  - `transcribe.py`、`place_voice.py`、`make_subs.py`、`puppet.py`、`veo_lipsync.py`、`compose.py`。
  - 做法 C：`layout_phrases.py`（逐段排配音、整組調速、統一響度）、`paste_labels.py`（把原片圖示貼回 AI 重畫的畫面）、`paste_prop.py`（把原片教具畫面貼回，保留角色的手）。
  - 做法 D：`mascot_clips_h3.py`（在 Colab 生成動作片段）、`mascot_overlay.py`（去背、照配音畫嘴）、`make_bgm.py`（合成音樂音效並混音）。
  - 做法 F：`prop_layer.py`（取乾淨畫面、描零件、做去背的教具）、`compose_behind.py`（找換鏡頭的格、把角色夾在背景和教具中間）。生成和去背用做法 E 的腳本。
  - 做法 E：`teacher_clips_h3.py`（切段；在 Colab 依配音生成說話影片，自動補拍接縫）、`matte_clips.py`（AI 去背並接成一支）、`retime_bg.py`（分段放慢背景）、`compose_sides.py`（角色換邊站的合成）。
  - 標記：`annotate.py`（圈選、名稱、箭頭、順序條，會跟著鏡頭移動）。
  - 真人錄音換聲：`record_pack.py`（打包、拆句）、`voice_match.py`（對齊原版音色）、`voice_clean.py`（清雜訊）。
  - `check_output.py`：成品檢查（過／不過）並產生檢查表、接縫圖、教具對照圖。
  - `build_scripts_all.py`：負責人改完腳本後重新產生 `scripts_all.md`。
  - `common.py`：跨作業系統的字型、路徑處理。
- `evals/questions.toml`：檢查用的是非題題庫。`taste.md`：被接受與退回的版本和原因。`templates/`：開工簡報與交接範本。
- `ipa_standard.toml`：統一規格。`config_example.toml`：專案設定範本。
- `pyproject.toml`、`uv.lock`、`.python-version`：固定環境。
- `setup_windows.ps1`、`setup_mac_linux.sh`：一鍵安裝。
- `scripts_all.md`：所有腳本原始碼，給讀不到資料夾的 AI。
