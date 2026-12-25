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
    root=os.path.dirname(os.path.abspath(a.plan));plan=[x for x in json.load(open(a.plan,encoding="utf-8-sig")) if x[1]>a.t0 and x[0]<a.dur]
    if not plan:raise SystemExit("plan.json 在這段時間沒有任何片段")
    for x in plan:x[2]=os.path.join(root,x[2])
    now=[None,None,None]
    def load(k):  # 一次只留一段在記憶體，8 GB 的筆電也跑得動
        if now[0]!=k:
            now[:]=[None]*3;c=Cap(k);t=track(c.f);now[:]=[k,c,t]
            print(os.path.basename(k),len(t),"沒抓到眼睛",sum(x is None for x in t),"沒抓到嘴",sum(x is not None and x["m"] is None for x in t),flush=True)
        return now[1],now[2]
    q0=key(load(plan[0][2])[0].f[0]);ys=np.where(q0[...,3].max(1)>128)[0];sc=a.h/(ys[-1]-ys[0]);H0,W0=q0.shape[:2]
    W,H=int(W0*sc)//2*2,int((ys[-1]+14)*sc)//2*2
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","qtrle","-pix_fmt","argb",a.out],stdin=subprocess.PIPE)
    for i in range(round(a.t0*FPS),round(a.dur*FPS)):
        t=i/FPS;s=next((x for x in plan if x[0]<=t<x[1]),plan[-1]);u=(t-s[0])/(s[1]-s[0]);k=int(round(s[3]+u*(s[4]-s[3])));cap,T=load(s[2]);k=min(max(k,0),len(cap.f)-1);k=s[5].get(str(k),k) if len(s)>5 else k
        rg=key(cap.f[k]);x=T[k]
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
