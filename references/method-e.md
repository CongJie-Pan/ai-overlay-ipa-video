# 做法 E：角色聽著配音生成

**做法 E：角色聽著配音生成（半寫實老師要像真人在講話，原片沒有真人，例：V067 小梅老師）**

嘴型、表情、手勢由 MiniMax H3 依配音一次生成，不用另外對嘴。V067（89.6 秒）實測：Higgsfield 2.6 點（配音）＋整支約 4.4 Colab 單位；第一次做另外花了約 7.5 單位試樣片、7 點找聲音。V067 第一支樣片用做法 D 的方式（動作片段＋程式畫嘴），被說「很像圖片，不像真人」，所以半寫實角色不要用 D。

- **E1. 角色圖**：先定案一張全身圖，再改成**身體、肩膀、臉都朝正中間、看著鏡頭**的 768×768 綠幕圖，大腿以上入鏡。需要兩張：雙手放下閉嘴微笑的站姿（每段的首尾），以及第一段的開場姿勢（可以和站姿同一張）。身體側一邊的版本被退過。
- **E2. 配音先定案**：動作是照配音生成的，之後改台詞或聲音就要整支重做。照「配音」（voice.md）做，排成 `out/voice.wav`。小梅的聲音做法見「配音」（voice.md）「用定案的聲音當樣本」。
- **E3. 放慢畫面**：配音念得比原片慢時，不要加快配音，改把背景分段放慢，讓每句對上畫面：
  ```
  uv run scripts/retime_bg.py 背景.mp4 anchors.json out/bg.mp4 --dur 89.6
  ```
- **E4. 切段**：每段最長 15.1 秒，切在句子之間。寫好 `segments.json`（格式見腳本開頭）後：
  ```
  uv run scripts/teacher_clips_h3.py plan out/voice.wav segments.json 小梅生成 --image 開場.png --last 站姿.png
  ```
  - `act` 寫這段的動作，配合台詞：提問時歪頭攤手，講兩個東西相連時雙手靠攏。只寫動作，不要寫出物品（鏈條、輪子），會被畫進畫面。
  - 手勢用張開的手掌，手肘靠近身體，手在下巴以下。語氣寫 calm、friendly。
  - **手勢逐句配合台詞**，照順序寫「說到哪一句時做什麼」。V007 樣片只寫一般的攤手，被說手勢太少；改成下面這樣就通過：開場打招呼揮手、說自己名字時手放胸口、介紹教具時手往旁邊攤、「一個問題」比一、「想想看」托下巴。
  - 半寫實老師可以比一：寫 only the index finger pointing straight up and the other fingers folded，手舉在肩膀旁。小Q 仍不要（D3）。
- **E5. 在 Colab 生成**：帳號和顯示卡的規則同 D3。把資料夾傳上去，執行 `python teacher_clips_h3.py setup`，再 `python teacher_clips_h3.py run 小梅生成/jobs.json`。A100 每段約 5 分鐘，L4 約 11–18 分鐘。
  - **先只做一段當樣片**給組員看，可以了再做其他段。
  - 手還舉著時，最後一格會突然跳成站姿（V067 0:24 看得到手瞬間放下）。腳本會自己偵測並補拍最後 56 格；還是不行，就把切換點移到原片換鏡頭的那一格。
  - 綠幕漂成別的顏色或變成黑板時不用重做，E6 處理得掉。
  - 跳出「我不是機器人」時請組員自己按。
- **E6. 去背並接成一支**：有補拍的段落用 `+` 接。
  ```
  uv run scripts/matte_clips.py out/overlay.mov s1.mp4 s2.mp4+s2_t51.mp4 s3.mp4
  ```
- **E7. 標記**：在 `out/bg.mp4` 上做下面的「標記教具」，得到 `out/bg_notes.mp4`。
- **E8. 音樂、字幕、合成**：
  ```
  uv run scripts/make_bgm.py out/voice.wav out --dur 89.6 --style calm
  uv run scripts/make_subs.py out/placed.json out/subs.ass
  uv run scripts/compose_sides.py out/bg_notes.mp4 out/overlay.mov out/mix.wav out/subs.ass 成品.mp4 --sides "0:右,27.6:左,84.7:右:溶"
  ```
  - 角色擋到正在講的教具時換到另一邊。盡量在原片換鏡頭的那一格換；沒有換鏡頭就用溶接。
  - V067 的字幕用 `--size 54 --marginv 40 --marginr 40 --maxchars 22`，位置比統一規格低，要記在試作紀錄。
- **E9. 檢查**：每 2 秒抽一格看，接縫和換邊的前後各 5 格逐格看（手被切掉、手勢瞬移、綠邊或紫邊）。嘴型同步 AI 看不出來，要請組員播放確認。
