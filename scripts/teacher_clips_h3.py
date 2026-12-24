#!/usr/bin/env python3
"""做法 E：角色「聽著配音」生成說話影片（嘴型、表情、手勢一次完成），用 MiniMax H3（ComfyUI）。
三個指令：
  plan   在自己的電腦執行，把整支配音切成每段不超過 15 秒，並寫出 jobs.json：
         uv run scripts/teacher_clips_h3.py plan out/voice.wav segments.json 小梅生成 --image 正面.png --last 站姿.png
  setup  只在 Colab 執行：安裝 ComfyUI、下載模型（約 42 GB，Hugging Face）：python teacher_clips_h3.py setup
  run    只在 Colab 執行：python teacher_clips_h3.py run 小梅生成/jobs.json
         生成後會檢查每段最後幾格；手突然跳回站姿的，自動補拍最後 56 格（<名稱>_t51.mp4），附新舊兩版的跳動值。

segments.json（在 plan 之前寫好）：
{"look": "角色外觀的英文描述，只寫想看到的樣子",
 "segments": [{"end": 14.4, "say": "這段的台詞", "tail": "這段最後約 2 秒的台詞", "act": "She opens one palm and nods."}, …]}
  who：最外層可加 "who": "He"（預設 She），提示詞的代名詞會一起換；takes：每段做幾個版本，預設 1。
  hands：最外層可加，取代預設的手勢描述，例如要讓手伸到身體外側、不被前面的教具擋住。
  free：這段結尾不用回到站姿時寫 "free": true（後面剛好換鏡頭，或是最後一段），手勢可以做到最後一格。
  end：這段大約結束的秒數，選在句子之間；程式會在前後 0.7 秒內找最安靜、而且格數符合模型要求的位置。
圖片：--image 是第一段的第一格，--last 是手放下的站姿，兩張都是 768×768 正面綠幕圖。
輸出：/content/out/<名稱>.mp4（768×768、24 fps、無聲），照順序接起來就對得上配音。"""
import argparse, glob, json, os, shutil, subprocess, sys, time, urllib.error, urllib.request
FPS, MAXLEN, TAIL, SNAP = 24, 362, 56, 11      # 段長必須是 17n+5 格，最長 362 格（15.1 秒）
C = "/content/ComfyUI"; M = C + "/models/"
MODELS = [("Comfy-Org/MiniMax-H3", "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors"),
          ("Comfy-Org/MiniMax-H3", "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"),
          ("Comfy-Org/MiniMax-H3", "vae/minimax_h3_video_vae_int8_convrot.safetensors"),
          ("Comfy-Org/MiniMax-H3", "vae/minimax_h3_audio_vae_fp32.safetensors"),
          ("lightx2v/Minimax-h3-Turbo", "minimax_h3_fl2v_turbo_8step_v1.2_768p_comfyui_bf16.safetensors")]
END = " Her elbows stay close to her body and her body keeps facing the camera. At the very end she lowers both arms calmly to her sides and smiles with closed lips."
BRIDGE = "She finishes her sentence while both arms glide smoothly and slowly down to her sides in one continuous relaxed movement, and then she stands with relaxed arms and smiles with closed lips."


HANDS = "Her hands keep gesturing with open palms as she explains, each hand with five natural fingers, staying below her chin. "


def male(t):
    """提示詞的女性代名詞換成男性。只換程式裡的固定句子，look、act、say 照使用者寫的。"""
    import re
    t = t.replace("and her hair sways slightly", "and he stays relaxed")
    return re.sub(r"\b(She|she|Her|her)\b", lambda m: dict(She="He", she="he", Her="His", her="his")[m[0]], t)


def plan(a):
    import numpy as np, soundfile as sf
    S = json.load(open(a.segments, encoding="utf-8-sig")); y, sr = sf.read(a.voice); y = y.mean(1) if y.ndim > 1 else y
    os.makedirs(a.out, exist_ok=True); n0, jobs = 0, []; total = len(y) / sr
    loud = lambda f: float(np.sqrt((y[max(0, int((f / FPS - .06) * sr)):int((f / FPS + .06) * sr)] ** 2).mean())) if f / FPS < total else 0.
    for i, s in enumerate(S["segments"]):
        last = i == len(S["segments"]) - 1; want = (total if last else s["end"]) * FPS - n0
        ok = range(22, MAXLEN + 1, 17)
        if last: c = [n for n in ok if n >= want][:1]
        else: c = sorted((n for n in ok if abs(n - want) <= .7 * FPS), key=lambda n: (round(loud(n0 + n), 3), abs(n - want)))[:1]
        if not c: sys.exit(f"第 {i + 1} 段約 {want / FPS:.1f} 秒，超過上限 {MAXLEN / FPS:.1f} 秒或太短，請改 end")
        n = c[0]; name = f"s{i + 1}"; b, e = round(n0 / FPS * sr), round((n0 + n) / FPS * sr); x = y[b:e]
        sf.write(f"{a.out}/{name}.wav", np.pad(x, (0, e - b - len(x))), sr)
        print(f"{name}: {n0 / FPS:6.2f}–{(n0 + n) / FPS:6.2f} 秒，{n} 格" + ("　⚠ 切點正在說話，請調整 end" if not last and loud(n0 + n) > .02 else ""))
        he = S.get("who", "She") == "He"; T = S.get("takes", 1); free = bool(s.get("free"))
        for k in range(T):
            jobs.append(dict(name=name + (f"_v{k + 1}" if T > 1 else ""), image=os.path.basename(a.image if i == 0 else a.last), last=None if free else os.path.basename(a.last), audio=f"{name}.wav",
                             len=n, seed=21 + i + 100 * k, look=S["look"], act=s["act"] + ("" if free else male(END) if he else END), say=s["say"], tail=s.get("tail", s["say"][-12:]), he=he, hands=S.get("hands")))
        n0 += n
    for p in {a.image, a.last}: shutil.copy(p, a.out)
    json.dump(jobs, open(f"{a.out}/jobs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("把整個資料夾上傳到 Colab：", a.out)


def setup():
    from concurrent.futures import ThreadPoolExecutor
    if not os.path.isdir(C): subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/Comfy-Org/ComfyUI", C], check=True)
    pip = subprocess.Popen([sys.executable, "-m", "pip", "install", "-q", "-r", C + "/requirements.txt"], stdin=subprocess.DEVNULL)
    from huggingface_hub import hf_hub_download
    def get(x): hf_hub_download(*x, local_dir=M if "/" in x[1] else M + "loras"); print("[E] 下載完成", x[1], flush=True)
    with ThreadPoolExecutor(5) as t: list(t.map(get, MODELS))
    if pip.wait(): sys.exit("ComfyUI 套件安裝失敗")
    print("[E] SETUP_DONE", flush=True)


def graph(j):
    v = male if j.get("he") else str                # str：不改
    P = (v("integrated_multimodal_description: [Shot 1] The first picture shows ") + j["look"] + v(". One continuous shot, locked static camera, medium shot. She stands in the same spot with the same drawing style, face, clothes and proportions the whole time, her body, shoulders and face pointing straight at the camera. The background is one flat solid pure green chroma-key screen (#00FF00) from edge to edge, the same bright green from the first frame to the last frame, and she is the only thing in the picture. "
         "She is a real, warm classroom teacher talking to her students in Taiwanese Mandarin, and she is alive in every moment: her lips move naturally and moderately with each syllable of the speech, her eyebrows lift on important words, her eyes look straight into the lens and keep eye contact with the viewer, blinking naturally, her cheeks rise into a smile between phrases, her head nods and tilts, her shoulders and weight shift gently, she breathes, and her hair sways slightly. ")
         + ("" if j.get("bridge") else j["hands"].strip() + " " if j.get("hands") else v(HANDS))
         + j["act"] + v(' She says in a calm, friendly voice: "') + j["say"] + v('" overall_soundscape: only her clear close voice in a quiet room. non_diegetic_music: N/A'))
    f = [os.path.basename(m[1]) for m in MODELS]
    g = {"u": ("UNETLoader", dict(unet_name=f[0], weight_dtype="default")), "c": ("CLIPLoader", dict(clip_name=f[1], type="minimax", device="default")),
         "v": ("VAELoader", dict(vae_name=f[2])), "av": ("VAELoader", dict(vae_name=f[3])), "l": ("LoraLoaderModelOnly", dict(model=["u", 0], lora_name=f[4], strength_model=1.0)),
         "i": ("LoadImage", dict(image=j["image"])), "i2": ("LoadImage", dict(image=j["last"])), "a": ("LoadAudio", dict(audio=j["audio"])),
         "n": ("RandomNoise", dict(noise_seed=j["seed"])), "s": ("KSamplerSelect", dict(sampler_name="res_multistep")),
         "e": ("MiniMaxH3ImageToVideo", dict(clip=["c", 0], vae=["v", 0], first_frame=["i", 0], last_frame=["i2", 0], prompt=P, width=768, height=768, length=j["len"])),
         # 把配音放進生成過程：嘴型、表情和手勢都跟著聲音
         "g2": ("MiniMaxH3AddGuide", dict(positive=["e", 0], latent=["e", 1], audio_vae=["av", 0], audio=["a", 0], frame_idx=0)),
         "b": ("BasicScheduler", dict(model=["l", 0], scheduler="simple", steps=8, denoise=1.0)), "g": ("BasicGuider", dict(model=["l", 0], conditioning=["g2", 0])),
         "k": ("SamplerCustomAdvanced", dict(noise=["n", 0], guider=["g", 0], sampler=["s", 0], sigmas=["b", 0], latent_image=["e", 1])),
         "d": ("VAEDecode", dict(samples=["k", 0], vae=["v", 0])), "cv": ("CreateVideo", dict(images=["d", 0], fps=FPS)),
         "o": ("SaveVideo", dict(video=["cv", 0], filename_prefix=j["name"], format="auto", codec="auto"))}
    if not j.get("last"): del g["i2"], g["e"][1]["last_frame"]
    return {k: dict(class_type=t, inputs=x) for k, (t, x) in g.items()}


def req(p, d=None):
    r = urllib.request.Request("http://127.0.0.1:8188" + p, data=None if d is None else json.dumps(d).encode(), headers={"Content-Type": "application/json"})
    try: return json.loads(urllib.request.urlopen(r, timeout=30).read())
    except urllib.error.HTTPError as e: return dict(err=e.read().decode()[:3000])


def start_comfy():
    def up():
        try: req("/queue"); return True
        except Exception: return False
    if up(): return
    # stdin 要關掉，否則 Colab 的格子會卡住
    subprocess.Popen([sys.executable, "main.py", "--disable-auto-launch"], cwd=C, stdin=subprocess.DEVNULL, stdout=open("/content/comfy.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(90):
        if up(): return
        time.sleep(2)
    sys.exit("ComfyUI 沒有啟動，看 /content/comfy.log")


def make(j):
    t = time.time(); r = req("/prompt", dict(prompt=graph(j)))
    if "prompt_id" not in r: print("[E] 失敗", j["name"], json.dumps(r)[:1800], flush=True); return None
    while r["prompt_id"] not in (h := req("/history/" + r["prompt_id"])): time.sleep(2)
    st = h[r["prompt_id"]]["status"]; f = sorted(glob.glob(f"{C}/output/{j['name']}_*.mp4")); o = f"/content/out/{j['name']}.mp4"
    print("[E]", j["name"], st["status_str"], f"{time.time() - t:.0f} 秒", "" if f else json.dumps(st)[-1500:], flush=True)
    return shutil.copy(f[-1], o) if f else None


def frames(p):
    import cv2
    v = cv2.VideoCapture(p); Q = []
    while (r := v.read())[0]: Q.append(r[1])
    return Q


def jump(Q, n):
    """最後 n 格裡，相鄰兩格差最多的值。正常動作約 3–8；手突然跳回站姿時超過 11。"""
    import cv2
    return max(float(cv2.absdiff(Q[i], Q[i - 1])[:, 150:620].mean()) for i in range(len(Q) - n, len(Q)))


def run(a):
    import cv2
    J = json.load(open(a.jobs, encoding="utf-8-sig")); d = os.path.dirname(os.path.abspath(a.jobs)); inp = C + "/input/"; os.makedirs("/content/out", exist_ok=True)
    for f in glob.glob(d + "/*.png") + glob.glob(d + "/*.wav"): shutil.copy(f, inp)
    start_comfy()
    for j in J:
        if not (o := make(j)) or not j.get("last"): continue      # free 的段落不回站姿，不用檢查結尾
        Q = frames(o); k = jump(Q, 14); print(f"[E] {j['name']} 結尾跳動 {k:.1f}", "正常" if k < SNAP else "，手突然放下，補拍", flush=True)
        if k < SNAP: continue
        s = len(Q) - TAIL; cv2.imwrite(f"{inp}{j['name']}_t.png", Q[s])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s / FPS:.4f}", "-i", inp + j["audio"], f"{inp}{j['name']}_t.wav"], stdin=subprocess.DEVNULL, check=True)
        for seed in (51, 52):
            b = make(dict(j, name=f"{j['name']}_t{seed}", image=f"{j['name']}_t.png", audio=f"{j['name']}_t.wav", len=TAIL, seed=seed, bridge=1, act=male(BRIDGE) if j.get("he") else BRIDGE, say=j["tail"]))
            if b and (k := jump(frames(b), TAIL - 1)) < SNAP: print(f"[E] {j['name']} 補拍可用（{k:.1f}）：用 _t{seed} 取代最後 {TAIL} 格", flush=True); break
        else: print(f"[E] {j['name']} 補拍兩次都不行：把切換點移到原片換鏡頭的那一格，或換 seed 重做", flush=True)
    print("[E] ALL_DONE", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True); s.add_parser("setup")
    p = s.add_parser("plan"); p.add_argument("voice"); p.add_argument("segments"); p.add_argument("out"); p.add_argument("--image", required=True); p.add_argument("--last", required=True)
    s.add_parser("run").add_argument("jobs"); a = ap.parse_args(); setup() if a.cmd == "setup" else globals()[a.cmd](a)
