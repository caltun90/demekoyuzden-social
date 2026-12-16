# AVM arka planı (kodla, çizgi stili): dünya 1080x1920, görüntü 2x
import cv2, numpy as np
S=2; Wd,Hd=1080,1920
im=np.zeros((Hd*S,Wd*S,3),np.uint8)
OUT=(30,22,44)[::-1]
def R(x0,y0,x1,y1,c,o=True,t=5):
    cv2.rectangle(im,(int(x0*S),int(y0*S)),(int(x1*S),int(y1*S)),c[::-1],-1)
    if o: cv2.rectangle(im,(int(x0*S),int(y0*S)),(int(x1*S),int(y1*S)),OUT,t*S//2,cv2.LINE_AA)
R(0,0,1080,1920,(206,216,226),False)
# tavan
R(0,0,1080,330,(226,232,238),False); cv2.line(im,(0,330*S),(1080*S,330*S),OUT,4*S//2)
for x in (140,420,700,980):
    cv2.ellipse(im,(x*S,330*S),(60*S,22*S),0,0,180,(150,230,255),-1,cv2.LINE_AA); cv2.ellipse(im,(x*S,330*S),(60*S,22*S),0,0,180,OUT,3*S,cv2.LINE_AA)
def dukkan(x0,y0,x1,y1,c,tente):
    R(x0,y0,x1,y1,(236,226,210))
    R(x0+10,y0+10,x1-10,y0+60,c)            # boş tabela
    R(x0+26,y0+90,x1-26,y1,(190,224,236))   # vitrin camı
    for k in range(3):
        cv2.line(im,(int((x0+40+k*30)*S),int((y0+110)*S)),(int((x0+20+k*30)*S),int((y0+170)*S)),(255,255,255),5*S,cv2.LINE_AA)
    xs=np.linspace(x0,x1,7)
    for i in range(6):
        cc=tente if i%2==0 else (245,240,230)
        pts=np.array([[xs[i],y0+60],[xs[i+1],y0+60],[xs[i+1],y0+84],[xs[i],y0+84]],np.float32)*S
        cv2.fillPoly(im,[pts.astype(np.int32)],cc[::-1])
    cv2.rectangle(im,(int(x0*S),int((y0+60)*S)),(int(x1*S),int((y0+84)*S)),OUT,3*S,cv2.LINE_AA)
# üst kat dükkanları
for i,(c,t) in enumerate([((90,160,200),(226,100,90)),((240,190,80),(70,150,120)),((200,110,150),(90,140,210)),((110,180,130),(240,170,60))]):
    dukkan(20+i*265,430,255+i*265,840,c,t)
# üst kat zemini ve cam korkuluk (galeri)
R(0,840,1080,910,(214,200,184))
R(0,775,1080,840,(200,230,240),True,3)
for x in range(0,1081,90): cv2.line(im,(x*S,775*S),(x*S,840*S),OUT,2*S)
cv2.line(im,(0,772*S),(1080*S,772*S),(60,60,70),9*S,cv2.LINE_AA)
# alt kat dükkanları
for i,(c,t) in enumerate([((240,150,90),(60,120,190)),((120,170,220),(230,90,90)),((150,200,120),(250,200,70)),((230,130,170),(100,170,150))]):
    dukkan(20+i*265,960,255+i*265,1312,c,t)
# saksı bitki
def bitki(x,y):
    for a in (-40,-15,10,35):
        cv2.ellipse(im,(int((x+a)*S),int((y-70)*S)),(16*S,55*S),a,0,360,(70,150,90)[::-1],-1,cv2.LINE_AA)
        cv2.ellipse(im,(int((x+a)*S),int((y-70)*S)),(16*S,55*S),a,0,360,OUT,2*S,cv2.LINE_AA)
    R(x-35,y-30,x+35,y+30,(200,120,80))
# zemin (alt kat)
R(0,1312,1080,1920,(226,214,196),False)
cv2.line(im,(0,1312*S),(1080*S,1312*S),OUT,4*S)
for y in range(1312,1920,90): cv2.line(im,(0,y*S),(1080*S,y*S),(200,186,166),2*S)
for x in range(0,1081,120): cv2.line(im,(x*S,1312*S),(x*S,1920*S),(200,186,166),2*S)
bitki(1020,1290)
# kağıt dokusu
rng=np.random.default_rng(1); im=np.clip(im.astype(np.int16)+rng.normal(0,2.5,im.shape[:2])[...,None].astype(np.int16),0,255).astype(np.uint8)
cv2.imwrite('/home/user/demekoyuzden-social/arkaplan/avm-yuruyen.png',im)
cv2.imwrite('/tmp/claude-0/avm.jpg',cv2.resize(im,(540,960)))
