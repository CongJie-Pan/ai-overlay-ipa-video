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
