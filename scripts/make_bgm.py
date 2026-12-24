#!/usr/bin/env python3
"""輕背景音樂＋音效，全部由程式合成（沒有用別人的音樂，沒有授權問題），並和配音混音。
用法: make_bgm.py voice.wav OUT_DIR --dur 42.5 [--sfx sfx.json] [--lufs -16] [--style lively|calm]
sfx.json = [[秒, 種類, 音量], ...]，種類: pop（開場、換話題）、up／down（滑音）、ding（答對、驚喜）；音量約 0.2–0.45。
音效只放在沒有說話的空檔，疊在話上會像雜訊（V053 試作 5 被退回的原因之一）；疊到時會提醒。
--style lively 是小Q用的輕快木琴，calm 是小梅用的平穩柔和電鋼琴（V067）。
輸出: mix.wav（整體響度 -16 LUFS）、music.wav、sfx.wav。音樂比人聲低 21 dB，說話時再降 5 dB。"""
import argparse,json,os,subprocess,numpy as np,librosa,soundfile as sf,pyloudnorm
from common import need_ffmpeg
from scipy.signal import butter,sosfiltfilt,fftconvolve
ap=argparse.ArgumentParser();ap.add_argument("voice");ap.add_argument("out");ap.add_argument("--dur",type=float,required=True);ap.add_argument("--sfx");ap.add_argument("--style",choices=["lively","calm"],default="lively");ap.add_argument("--lufs",type=float,default=-16)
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
def ep(m,d):              # 柔和電鋼琴
    t=np.arange(int(d*SR))/SR;f=hz(m);return np.sin(2*np.pi*f*t+.55*np.exp(-t*5)*np.sin(2*np.pi*f*t))*np.exp(-t*1.9)*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.2)
if a.style=="calm":       # 76 BPM，每拍一個音
    bt=60/76;CH=[(36,[55,60,64]),(36,[55,59,64]),(41,[57,60,64]),(43,[59,62,67]),(40,[55,59,64]),(45,[57,60,64]),(38,[57,60,65]),(43,[55,59,65])];PT=[[0,1,2,1],[0,2,1,None],[0,1,2,None],[0,None,2,1]]
    while t<D:
        b,c=CH[k%8];put(mu,pad(c,bt*4+1.2),t,.2);put(mu,ep(b,3.2),t,.42)
        for j,p in enumerate(PT[k%4]):
            if p is not None:put(mu,ep(c[p]+12,2.6),t+j*bt+rng.uniform(0,.012),.2+.05*(j==0))
        t+=bt*4;k+=1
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
E=[(t,KIND[k](),g) for t,k,g in (json.load(open(a.sfx,encoding="utf-8-sig")) if a.sfx else [])]
for t,x,g in E:put(fx,x,t,g)
fx=fx+.12*fftconvolve(fx,ir)[:N]
# 音量：音樂比人聲低，說話時再往下壓
en=np.sqrt(np.maximum(0,lp(v**2,3)));act=en>.02;rv=np.sqrt((v[act]**2).mean());db=lambda x:10**(x/20)
mu*=rv*db(-18 if a.style=="calm" else -21)/np.sqrt((mu[SR:-2*SR]**2).mean());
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
