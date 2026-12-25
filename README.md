# AI Overlay IPA Video：在教學影片上疊加會說話的 IPA 角色

邱瓊慧老師國科會計畫（以介面教學代理人為核心之 AI 強化自然科課堂導入影片研究）使用的影片製作技能（Agent Skill）。

它的用途是：在課堂導入影片上，加上一個會說話的教學代理人（IPA, Interface Pedagogical Agent），例如卡通老師、嚴肅男老師、Q 版機器人；並依角色改寫腳本、換配音、對嘴、重做字幕。原片沒有人出鏡時，角色疊在右下角；有真人主持人時，把真人換成角色。

這不是一般的程式套件，而是一份**給 AI 讀的工作流程**（`SKILL.md`）加上一組腳本。組員把這個資料夾交給自己的 AI，AI 會進入「引導模式」，依目前進度一步一步帶著完成，不需要另外看簡報。

> 目前版本：見 [`VERSION`](VERSION)。範例成果：V038〈認識槓桿〉、V008〈門把位置的槓桿原理〉的小梅老師、嚴肅男老師、Q 版機器人小Q。

---

## 🚀 開始使用

**建議：用 Claude Code 的專案，不用在電腦裝任何東西。** 四個步驟見 [`START_HERE.md`](START_HERE.md)。

AI 一開始會做「開工檢查」，列出你缺什麼（帳號、點數、原片、錄音），一項一項帶你補齊，再開始做影片。你只要看台詞、用手機錄音、看 10 秒樣片、看成品。

> 角色素材（角色圖、聲音樣本、小Q的動作片段）只附在負責人發的 `ai-overlay-ipa-video.skill` 裡，這個儲存庫沒有。

**想在自己的電腦做**，把這句貼給你的 AI：

> 幫我下載並使用這個技能，然後一步一步帶我做：https://github.com/CongJie-Pan/ai-overlay-ipa-video

| 你用的 AI | 會發生什麼 |
|---|---|
| **Claude Code、Codex、Antigravity（Gemini）** 等能在你電腦上執行指令的 AI | 全部自動，最推薦 |
| **Claude 的一般聊天**（網頁、桌面版、手機） | Claude 在自己的雲端環境下載，並給你一個技能檔，存起來下次就能直接用 |
| **ChatGPT、Gemini 網頁版** | 通常不能幫你安裝。它可以引導、改寫台詞、寫提示詞；安裝和合成要你在自己的電腦執行 |

想自己安裝，見下方「自己安裝」。

---

## 🤖 給 AI：使用者把這個網址交給你時，照這裡做

使用者多半不熟程式。用繁體中文、白話說明，一次只給一件事；你能做的就直接做，不要叫他自己打指令。

**1. 判斷你能做什麼**
- 能在使用者的電腦執行指令 → 做第 2 步。
- 只有自己的雲端沙盒（例：Claude 的一般聊天）→ 把 repo clone 到沙盒，在那裡做；如果能傳檔案給使用者，把整個資料夾（不含 `.git`）壓成 `ai-overlay-ipa-video.skill` 給他，說明存成技能後下次不用再下載。
- 完全不能執行指令 → 不要假裝已經安裝。讀 [`SKILL.md`](https://github.com/CongJie-Pan/ai-overlay-ipa-video/raw/main/SKILL.md)，直接跳到第 4 步，需要執行的部分請使用者照「自己安裝」做。

**2. 下載到你的技能資料夾**（已經有就不要重複下載，改用 `git -C <資料夾> pull --ff-only` 更新；更新失敗代表使用者改過檔案，先問他）

| 你是 | 資料夾 |
|---|---|
| Claude Code | `~/.claude/skills/ai-overlay-ipa-video` |
| Codex | `~/.agents/skills/ai-overlay-ipa-video` |
| Antigravity | `~/.gemini/config/skills/ai-overlay-ipa-video` |
| Gemini CLI | `~/.gemini/skills/ai-overlay-ipa-video` |
| 其他，或不確定 | 目前工作資料夾裡的 `.agents/skills/ai-overlay-ipa-video` |

```bash
git clone --depth 1 https://github.com/CongJie-Pan/ai-overlay-ipa-video <資料夾>
```

電腦沒有 git 時，下載 https://github.com/CongJie-Pan/ai-overlay-ipa-video/archive/refs/heads/main.zip，解壓縮後把 `ai-overlay-ipa-video-main` 改名成 `ai-overlay-ipa-video` 放到上面的位置。

**3. 安裝環境**：先告訴使用者「會在電腦安裝 uv 和 ffmpeg 兩個免費工具，約需幾分鐘」，他同意後在技能資料夾執行：
- Windows：`powershell -ExecutionPolicy Bypass -File setup_windows.ps1`
- macOS／Linux：`bash setup_mac_linux.sh`

看到「全部通過，可以開始。」才算完成。有「缺少」就照它的提示處理；找不到剛裝好的程式時，重開終端機再跑一次。

**4. 馬上開始引導，不用等重新啟動**：完整讀技能資料夾裡的 `SKILL.md`，從「第 0 步：開工檢查」開始。告訴使用者技能裝在哪裡（完整路徑），以及下次只要說「幫我把 V008 做成 Q 版機器人」就能用。

花點數的生成、覆蓋或刪除檔案、上傳到共用雲端之前，都要先問使用者。

---

## 特色

- **不綁定特定 AI**：Claude、ChatGPT／Codex、Gemini（Antigravity）都能用同一份 `SKILL.md`；不能執行程式的 AI 也能負責引導與改寫。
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

## 自己安裝

1. 下載：`git clone https://github.com/CongJie-Pan/ai-overlay-ipa-video`，或在 GitHub 頁面按 **Code → Download ZIP** 後解壓縮。
2. 在資料夾裡開終端機，執行（每台電腦只做一次）：
   - Windows：`powershell -ExecutionPolicy Bypass -File setup_windows.ps1`
   - macOS／Linux：`bash setup_mac_linux.sh`

   看到「**全部通過，可以開始。**」才算完成。
3. 把資料夾交給你的 AI，說：「請讀 SKILL.md，一步一步帶我做。」網頁版 AI 就上傳 `SKILL.md` 和 `scripts_all.md`。

<details>
<summary>安裝檔跑不動時，手動安裝</summary>

1. 安裝 [uv](https://docs.astral.sh/uv/getting-started/installation/)。
2. 安裝含字幕功能（libass）的 ffmpeg。Windows 請用 `winget install Gyan.FFmpeg`。
3. 在本資料夾執行：
   ```bash
   uv sync --frozen
   uv run scripts/check_env.py
   ```
</details>

---

## 流程總覽

| 步驟 | 內容 | 誰做 |
|---|---|---|
| 1 | 準備背景影片：從影片清單的「去字幕背景」連結下載 | 組員（背景由負責人統一製作） |
| 2 | 原旁白轉成逐句時間表（faster-whisper），人工校對 | 自動＋組員 |
| 3 | 依角色改寫腳本，**組員自己逐句確認** | AI＋組員 |
| 4 | 逐句配音（先試聽 3–6 個候選聲音再選定） | 組員（Higgsfield） |
| 5 | 角色畫面：做法 A／B／D（疊加），或做法 C（用 Flow 影片編輯把原片真人換成角色） | 組員（Flow）＋自動 |
| 6 | 對嘴（寫實角色 Sync Lipsync、簡單卡通 Wan 2.7） | 組員（Higgsfield）|
| 7 | 合成：排配音 → 角色動畫 → 字幕 → 合成 | 自動 |
| 8 | 跑 `check_output.py`，再把檢查表的是非題填完（過／不過） | 自動＋組員＋另一個 AI |
| 9 | 寫試作紀錄 | 組員 |
| 10 | 上傳到共用雲端自己名字的資料夾 | 組員 |

### 六種角色做法

- **做法 A：單張圖程式驅動**（適合 Q 版、簡單卡通）
  - 用一張綠幕角色圖，由程式依配音音量畫嘴巴開合、眨眼、輕微點頭。
  - 全片長相完全一致，免費、不需要生成影片。
- **做法 B：AI 說話影片＋DTW 對嘴**（適合寫實、半寫實老師）
  - 用 Veo 生成說話片段，每支都用**同一張圖當起始和結束影格**，解決片段之間長相不一致的問題。
  - 再用 DTW 把嘴型對到最終配音上。

- **做法 C：替換原片真人**（原片有主持人，例：V008 伯源哥哥 → 小梅老師）
  - 流程分成 14 小步（`references/method-c.md` C1–C14）：
    - 畫鏡頭表，只換主持人露臉的鏡頭。
    - 去字幕和名牌。
    - 片頭停格溶接，並用分離音軌去掉主持人的打招呼聲。
    - 用 Flow 或 Higgsfield Omni 影片編輯換成角色（全部鏡頭同一張參考圖，不要文字、不要聲音）。
    - `paste_labels.py` 貼回原片圖示。
    - **先選定聲音**，再用 `layout_phrases.py` 逐段排配音。
    - 保留原片背景音樂。
    - 每個鏡頭依角色選工具對嘴。
    - 全段上字幕，包括題目卡。
    - 組合成片後，照 `references/finish.md` 檢查。
  - V008 0:00–1:04 範例約花 130 Higgsfield 點＋90–100 Flow 點。

- **做法 D：AI 動作片段＋程式畫嘴**（卡通角色要有手勢和表情，例：V053 小Q）
  - 在 Colab 用開源模型把一張角色圖變成綠幕動作片段，再由程式去背、照配音畫嘴。
  - 小Q有 8 段現成動作，`run.py` 會依台詞自動挑選，不用 Colab；做新動作才需要。V053 第一次製作約花 4.5 Higgsfield 點＋9.8 Colab 單位。

- **做法 E：角色聽著配音生成**（半寫實老師，例：V067 小梅老師）
  - 在 Colab 用開源模型，把配音和角色圖一起交給模型，嘴型、表情、手勢一次生成，再去背疊到影片上。
  - V067（約 90 秒）整支約花 2.6 Higgsfield 點＋4.4 Colab 單位，不含試做。

- **做法 F：角色站在教具後面，取代真人**（鏡頭固定、真人被教具擋住一部分，例：V007 鮑爾教授）
  - 把原片拆成「沒有真人的背景」和「去背的教具」，角色夾在中間，用做法 E 的方法生成。
  - V007（43 秒）整支約花 1.1 Higgsfield 點＋3.6 Colab 單位，不含找聲音和試做；之後修腳踏車、重新生成轉踏板的手再花 0.8 單位。清背景要逐個鏡頭處理。

**標記（各做法共用）：** `annotate.py` 在講到的部位畫圈、標名稱、箭頭和動力傳遞順序，免費，預設要做。

> **對嘴的目標：** 角色的嘴型要跟著新配音，字幕最後才上。寫實角色用 Sync Lipsync 3，簡單卡通角色用 Wan 2.7，做法 A、D、E、F 不用做。

### 常用指令

```bash
# 查影片清單
uv run scripts/lookup_video.py V038

# 開工檢查：缺什麼、怎麼補
uv run scripts/start.py V053 --character xiaoq --member 王小明

# 先做 10 秒樣片
uv run --project <本資料夾> <本資料夾>/scripts/run.py <角色資料夾>/config.toml --sample 10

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
| `SKILL.md` | 引導流程：先補齊缺的東西，再分 4 步做完（給 AI 讀，刻意保持簡短） |
| `references/` | 每一步和每種做法的細節，需要時才讀 |
| `characters/` | 角色設定；素材檔只附在 `.skill` 裡 |
| `scripts/start.py` | 開工檢查：列出缺什麼、怎麼補，並建好專案資料夾 |
| `scripts/plan_moves.py` | 做法 D：依台詞自動挑小Q的動作 |
| `scripts/build_skill.py` | 負責人打包 `.skill` 用 |
| `START_HERE.md` | 組員入門：一句話開始 |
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
| `scripts/mascot_clips_h3.py` | 做法 D：在 Colab 生成角色動作片段 |
| `scripts/mascot_overlay.py` | 做法 D：動作片段去背、照配音畫嘴 |
| `scripts/teacher_clips_h3.py` | 做法 E：切段、在 Colab 依配音生成說話影片 |
| `scripts/matte_clips.py` | 做法 E：AI 去背並接成一支透明影片 |
| `scripts/prop_layer.py` | 做法 F：取乾淨畫面、描出教具零件、做去背的教具 |
| `scripts/compose_behind.py` | 做法 F：找換鏡頭的格、把角色夾在背景和教具中間 |
| `scripts/retime_bg.py` | 配音較慢時，分段放慢背景 |
| `scripts/compose_sides.py` | 合成，角色可以換邊站 |
| `scripts/annotate.py` | 標記教具：圈選、名稱、箭頭、順序條 |
| `scripts/make_bgm.py` | 合成背景音樂和音效並混音 |
| `scripts/record_pack.py` | 真人錄音換聲前打包、換聲後拆句 |
| `scripts/voice_match.py`、`scripts/voice_clean.py` | 換聲後對齊原版音色、清雜訊 |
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
- **發新版給組員**：執行 `python scripts/build_skill.py 輸出資料夾`，把產生的 `.skill` 發給組員上傳取代舊版。
- **整理組員回饋**：看各支試作紀錄的「這次學到的」，核可後更新 `taste.md`、`evals/questions.toml` 或 `SKILL.md`，並升 `VERSION`。

## 已知限制

- 做法 A、B、C 在 V038、V008 上驗證過，做法 D 只做過 V053 一支（v0.17 的自動版也只用 V053 的材料跑過，換聲那一步沒有重跑），做法 E 只做過 V067 一支，做法 F 只做過 V007 一支，標記做過這兩支；Windows 上的安裝腳本與 ChatGPT／Gemini 的引導效果尚待組員實測。
- 做法 A 的嘴型只跟音量開合，不分口型；只適用臉部簡單的卡通角色。
- 做法 B 合併多句的片段，在句間停頓時嘴巴可能沒有完全閉上。
- 字幕與角色位置以 1280×720、16:9 影片為準。
