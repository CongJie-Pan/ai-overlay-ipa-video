# AI Overlay IPA Video：在教學影片上疊加會說話的 IPA 角色

邱瓊慧老師國科會計畫（以介面教學代理人為核心之 AI 強化自然科課堂導入影片研究）使用的影片製作技能（Agent Skill）。

它的用途是：在課堂導入影片上，加上一個會說話的教學代理人（IPA, Interface Pedagogical Agent），例如卡通老師、嚴肅男老師、Q 版機器人；並依角色改寫腳本、換配音、對嘴、重做字幕。原片沒有人出鏡時，角色疊在右下角；有真人主持人時，把真人換成角色。

這不是一般的程式套件，而是一份**給 AI 讀的工作流程**（`SKILL.md`）加上一組腳本。組員把這個資料夾交給自己的 AI，AI 會進入「引導模式」，依目前進度一步一步帶著完成，不需要另外看簡報。

> 目前版本：見 [`VERSION`](VERSION)。範例成果：V038〈認識槓桿〉的嚴肅男老師、Q 版機器人版本。

---

## 特色

- **不綁定特定 AI**：Claude、ChatGPT／Codex、Gemini／Gemini CLI 都能用同一份 `SKILL.md`；不能執行程式的 AI 也能負責引導與改寫。
- **每位組員環境相同**：用 [uv](https://docs.astral.sh/uv/) 與 `uv.lock` 固定 Python 3.12 和所有套件版本，一鍵安裝。
- **研究條件一致**：響度（-16 LUFS）、角色大小與位置、字幕樣式都寫在 `ipa_standard.toml`；偏離時會提醒。
- **AI 引導、不用簡報**：`run.py --status` 會列出進度清單和「下一步」，AI 每次只帶一個步驟；換對話、換 AI 都能接著做。
- **一鍵合成**：素材備齊後，一個指令完成排配音、角色動畫、字幕、合成。
- **自動讀影片清單**：直接讀計畫的 Google 試算表，確認影片資訊與去字幕背景的下載連結。

## 建議工作環境（建議，非強制）

| 用途 | 建議 | 說明 |
|---|---|---|
| AI | **Claude** | 能直接執行腳本，也能透過 Claude in Chrome 操作 Google Flow、透過 Higgsfield 連接器生成配音 |
| 配音 | **Higgsfield**（MiniMax 引擎），建議 **Starter 方案**（US$15／月） | 中文最自然；免費方案只有 7 點，做不完一支影片 |
| 角色圖、說話影片 | **Google Flow**（Nano Banana、Veo 3.1 Fast） | 生成綠幕角色圖與說話片段 |

用其他 AI 或服務也可以，流程相同，只是部分步驟要自己在網頁上操作。

---

## 快速開始（組員）

### 1. 下載

```bash
git clone <本 repo 網址>
```

或在 GitHub 頁面按 **Code → Download ZIP** 後解壓縮。

### 2. 安裝（每台電腦只做一次）

- **Windows**：在資料夾空白處按右鍵 →「在終端機中開啟」，執行：
  ```powershell
  powershell -ExecutionPolicy Bypass -File setup_windows.ps1
  ```
- **macOS／Linux**：
  ```bash
  bash setup_mac_linux.sh
  ```

安裝程式會用 winget／Homebrew 裝好 uv 和 ffmpeg，再依 `uv.lock` 安裝套件，最後執行環境檢查。看到「**全部通過，可以開始。**」才算完成。

<details>
<summary>手動安裝</summary>

1. 安裝 [uv](https://docs.astral.sh/uv/getting-started/installation/)。
2. 安裝含字幕功能（libass）的 ffmpeg。Windows 請用 `winget install Gyan.FFmpeg`。
3. 在本資料夾執行：
   ```bash
   uv sync --frozen
   uv run scripts/check_env.py
   ```
</details>

### 3. 交給 AI 開始做

- **Claude**：把資料夾存成技能，或在 Claude Code 中打開本資料夾。
- **Codex／Gemini CLI**：在本資料夾啟動，它會讀 `AGENTS.md`／`GEMINI.md`。
- **網頁版 AI**：上傳 `SKILL.md` 和 `scripts_all.md`。

然後對 AI 說：

> 請完整閱讀 SKILL.md，進入「引導模式」，一步一步帶我把〈影片 ID〉做成〈角色〉版本的 IPA 影片。每次只給我一個步驟，等我回報結果再繼續。

---

## 流程總覽

| 步驟 | 內容 | 誰做 |
|---|---|---|
| 1 | 準備背景影片：從影片清單的「去字幕背景」連結下載 | 組員（背景由負責人統一製作） |
| 2 | 原旁白轉成逐句時間表（faster-whisper），人工校對 | 自動＋組員 |
| 3 | 依角色改寫腳本，**組員自己逐句確認** | AI＋組員 |
| 4 | 逐句配音（先試聽 3–6 個候選聲音再選定） | 組員（Higgsfield） |
| 5 | 角色畫面：做法 A／B（疊加），或做法 C（用 Flow 影片編輯把原片真人換成角色） | 組員（Flow）＋自動 |
| 6 | 對嘴（寫實角色 Sync Lipsync、簡單卡通 Wan 2.7） | 組員（Higgsfield）|
| 7 | 合成：排配音 → 角色動畫 → 字幕 → 合成 | 自動 |
| 8 | 跑 `check_output.py`，再把檢查表的是非題填完（過／不過） | 自動＋組員＋另一個 AI |
| 9 | 寫試作紀錄 | 組員 |
| 10 | 上傳到共用雲端自己名字的資料夾 | 組員 |

### 三種角色做法

- **做法 A：單張圖程式驅動**（適合 Q 版、簡單卡通）
  - 用一張綠幕角色圖，由程式依配音音量畫嘴巴開合、眨眼、輕微點頭。
  - 全片長相完全一致，免費、不需要生成影片。
- **做法 B：AI 說話影片＋DTW 對嘴**（適合寫實、半寫實老師）
  - 用 Veo 生成說話片段，每支都用**同一張圖當起始和結束影格**，解決片段之間長相不一致的問題。
  - 再用 DTW 把嘴型對到最終配音上。

- **做法 C：替換原片真人**（原片有主持人，例：V008 伯源哥哥 → 小梅老師）
  - 流程分成 14 小步（SKILL.md「做法 C」C1–C14）：
    - 畫鏡頭表，只換主持人露臉的鏡頭。
    - 去字幕和名牌。
    - 片頭停格溶接，並用分離音軌去掉主持人的打招呼聲。
    - 用 Flow 或 Higgsfield Omni 影片編輯換成角色（全部鏡頭同一張參考圖，不要文字、不要聲音）。
    - `paste_labels.py` 貼回原片圖示。
    - **先選定聲音**，再用 `layout_phrases.py` 逐段排配音。
    - 保留原片背景音樂。
    - 每個鏡頭依角色選工具對嘴。
    - 全段上字幕，包括題目卡。
    - 組合成片後，照第 8 步檢查。
  - V008 0:00–1:04 範例約花 130 Higgsfield 點＋90–100 Flow 點。

> **對嘴的目標：** 角色的嘴型要跟著新配音，字幕最後才上。寫實角色用 Sync Lipsync 3，簡單卡通角色用 Wan 2.7，做法 A 不用做。

### 常用指令

```bash
# 查影片清單
uv run scripts/lookup_video.py V038

# 看進度和下一步
uv run --project <本資料夾> <本資料夾>/scripts/run.py <角色資料夾>/config.toml --status

# 一鍵合成
uv run --project <本資料夾> <本資料夾>/scripts/run.py <角色資料夾>/config.toml

# 影片還沒做之前，先檢查台詞用語和配音檔
uv run scripts/check_output.py --text phrases.json --voice-dir voice

# 檢查成品（過／不過），並產生檢查表
uv run --project <本資料夾> <本資料夾>/scripts/check_output.py 成品.mp4 --ref 背景.mp4 --text script.json --voice-dir voice --method A

# 只重做字幕與合成
uv run --project <本資料夾> <本資料夾>/scripts/run.py <角色資料夾>/config.toml --steps subs,compose
```

---

## 成果存放

完成後上傳到 Google 雲端硬碟：

**與我共用 › ☆NSTC_IPA2026 › 研究二_影片材料_實驗 › IPA影片存檔 (組員製作)**

```
IPA影片存檔 (組員製作)/
└─ <你的名字>/
    └─ <影片ID>_<角色>/              例：V038_機器人Q版
        ├─ <影片ID>_<角色>_<名字>.mp4
        ├─ 文案.md
        ├─ <影片ID>_試作紀錄.md
        └─ config.toml
```

- 只放在自己名字的資料夾。
- 重做時檔名加 `_v2`、`_v3`，不覆蓋舊版。
- 成果由組員自行負責確認。

---

## 檔案說明

| 檔案 | 用途 |
|---|---|
| `SKILL.md` | 完整工作流程與「引導模式」規則（給 AI 讀） |
| `START_HERE.md` | 組員入門三步驟 |
| `AGENTS.md`、`GEMINI.md`、`CLAUDE.md` | 各家 AI 的入口，都指向 `SKILL.md` |
| `templates/brief.md`、`templates/handoff.md` | 開工簡報、換對話時的交接範本 |
| `taste.md` | 被接受與退回的版本和原因，開工前先讀 |
| `evals/questions.toml` | 成品檢查的是非題題庫 |
| `ipa_standard.toml` | 計畫統一規格（響度、角色、字幕、影片清單來源） |
| `config_example.toml` | 每支影片／角色的設定範本 |
| `pyproject.toml`、`uv.lock`、`.python-version` | 固定的 Python 環境 |
| `setup_windows.ps1`、`setup_mac_linux.sh` | 一鍵安裝 |
| `scripts_all.md` | 所有腳本原始碼合併檔（給讀不到資料夾的 AI） |
| `scripts/run.py` | 一鍵執行與進度檢查（`--status`） |
| `scripts/check_env.py` | 環境檢查 |
| `scripts/lookup_video.py` | 讀線上影片清單 |
| `scripts/transcribe.py` | 原旁白轉逐句時間表 |
| `scripts/place_voice.py` | 配音依原句時間排放、統一響度 |
| `scripts/puppet.py` | 做法 A：程式驅動角色 |
| `scripts/veo_lipsync.py` | 做法 B：Veo 片段 DTW 對嘴 |
| `scripts/make_subs.py` | 產生字幕（ASS） |
| `scripts/compose.py` | 最終合成 |
| `scripts/layout_phrases.py` | 做法 C：逐段排配音（對準原片開口、整組調速、統一響度） |
| `scripts/paste_labels.py` | 做法 C：把原片固定圖示貼回 AI 重畫的畫面 |
| `scripts/paste_prop.py` | 做法 C：把原片教具畫面貼回，保留角色的手 |
| `scripts/check_output.py` | 成品檢查，產生檢查表、接縫圖、教具對照圖 |
| `scripts/build_scripts_all.py` | 重新產生 `scripts_all.md` |
| `scripts/common.py` | 跨作業系統共用函式（字型、路徑） |

---

## 給負責人（維護）

- **去字幕背景**
  - 每支影片只做一次，所有角色共用。
  - 用 [video-subtitle-remover](https://github.com/YaoFANGUK/video-subtitle-remover) 製作 `_mute_no_sub.mp4`。
  - 上傳到共用雲端，把連結填進影片清單試算表的「**去字幕背景**」欄。
- **影片清單**：試算表需設為「知道連結的任何人都可檢視」；ID 寫在 `ipa_standard.toml` 的 `[sources]`。
- **改統一規格**：改 `ipa_standard.toml`，並更新 `VERSION`。
- **改套件**：改 `pyproject.toml` 後執行 `uv lock`，`uv.lock` 要一起提交。
- **改腳本、題庫、範本或品味檔**：執行 `python scripts/build_scripts_all.py` 重新產生 `scripts_all.md`。
- **整理組員回饋**：看各支試作紀錄的「這次學到的」，核可後更新 `taste.md`、`evals/questions.toml` 或 `SKILL.md`，並升 `VERSION`。

## 已知限制

- 目前只在 V038、V008 上完整驗證過；Windows 上的安裝腳本與 ChatGPT／Gemini 的引導效果尚待組員實測。
- 做法 A 的嘴型只跟音量開合，不分口型；只適用臉部簡單的卡通角色。
- 做法 B 合併多句的片段，在句間停頓時嘴巴可能沒有完全閉上。
- 字幕與角色位置以 1280×720、16:9 影片為準。
