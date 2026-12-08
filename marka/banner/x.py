import random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R='/home/claude/caltun90/demekoyuzden-social/'; F='/home/claude/fonts/'
W,H=1500,500
SX0,SY0,SX1,SY1=330,40,1180,460   # mobil guvenli alan
KAH=(59,36,24); KREM=(255,244,220); SARI=(242,182,50); TEAL=(15,92,102)
random.seed(7)
# zemin: teal, ortasi biraz acik
bg=Image.new('RGB',(W,H),TEAL)
glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).ellipse((250,-100,1350,600),fill=255)
glow=glow.filter(ImageFilter.GaussianBlur(180))
bg=Image.composite(Image.new('RGB',(W,H),(28,118,128)),bg,glow)
# doodle: soru isaretleri, ampuller, yildizlar (acik teal)
d=Image.new('RGBA',(W,H)); dd=ImageDraw.Draw(d)
col=(120,190,190,60)
fq=ImageFont.truetype(F+'Poppins-800.ttf',70)
for i in range(40):
    x,y=random.randint(0,W),random.randint(0,H)
    if 380<x<1180 and 40<y<400: continue
    k=random.choice('q*o')
    if k=='q':
        t=Image.new('RGBA',(110,120)); ImageDraw.Draw(t).text((20,0),'?',font=fq,fill=col)
        t=t.rotate(random.randint(-30,30),expand=1); d.alpha_composite(t,(min(x,W-t.width),min(y,H-t.height)))
    elif k=='*':
        r=random.randint(10,22); pts=[(x+r*math.cos(a*math.pi/5-math.pi/2)*(1 if a%2==0 else .45),y+r*math.sin(a*math.pi/5-math.pi/2)*(1 if a%2==0 else .45)) for a in range(10)]
        dd.polygon(pts,fill=col)
    else:
        r=random.randint(5,10); dd.ellipse((x-r,y-r,x+r,y+r),fill=col)
bg=bg.convert('RGBA'); bg.alpha_composite(d)
# kagit dokusu
import numpy as np
n=(np.random.default_rng(1).normal(0,7,(H,W,1))).repeat(3,2)
a=np.asarray(bg.convert('RGB')).astype(float)+n
bg=Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA')

def kisi(p,boy,cx,ayak,flip=False):
    im=Image.open(R+p).convert('RGBA'); bb=im.getbbox(); im=im.crop(bb)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    s=boy/im.height; im=im.resize((int(im.width*s),boy),Image.LANCZOS)
    # golge
    sh=Image.new('RGBA',(W,H)); ImageDraw.Draw(sh).ellipse((cx-im.width*.42,ayak-22,cx+im.width*.42,ayak+18),fill=(0,30,35,110))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    bg.alpha_composite(im,(int(cx-im.width/2),ayak-boy))
kisi('karakter/teyze/dur.png',520,1425,560,flip=True)
kisi('karakter/emre/saskin.png',560,1255,590)

dr=ImageDraw.Draw(bg)
def yazi(xy,t,f,fill,stroke,sw,golge=0,anchor='mm'):
    if golge: dr.text((xy[0]+golge,xy[1]+golge),t,font=f,fill=KAH,stroke_width=sw,stroke_fill=KAH,anchor=anchor)
    dr.text(xy,t,font=f,fill=fill,stroke_width=sw,stroke_fill=stroke,anchor=anchor)
TX=690
f1=ImageFont.truetype(F+'Poppins-800.ttf',92)
# sari vurgu seridi
dr.rounded_rectangle((TX-350,182,TX+350,206),radius=12,fill=SARI,outline=KAH,width=6)
yazi((TX,140),'Demek O Yüzden',f1,KREM,KAH,8,golge=7)
f2=ImageFont.truetype(F+'Poppins-700.ttf',30)
yazi((TX,258),'Psikoloji ve günlük bilimin "demek o yüzden!" anları',f2,KREM,KAH,4)
# rozetler
f3=ImageFont.truetype(F+'Poppins-700.ttf',29)
def rozet(cx,t,fill,ikon):
    w=dr.textlength(t,font=f3)+80; x0=cx-w/2
    dr.rounded_rectangle((x0+6,300+4,x0+w+4,350+4),radius=25,fill=KAH)
    dr.rounded_rectangle((x0,300,x0+w,350),radius=25,fill=fill,outline=KAH,width=4)
    ix,iy=x0+33,325
    if ikon=='play': dr.polygon([(ix-9,iy-12),(ix-9,iy+12),(ix+12,iy)],fill=KAH)
    else: dr.rounded_rectangle((ix-14,iy-10,ix+14,iy+10),radius=4,outline=KAH,width=4); dr.polygon([(ix-4,iy-5),(ix-4,iy+5),(ix+6,iy)],fill=KAH)
    dr.text((x0+55,325),t,font=f3,fill=KAH,anchor='lm')
rozet(TX-205,'Her gün Shorts',SARI,'play')
rozet(TX+195,'Haftada 3 uzun video',KREM,'tv')
#print(,dr.textbbox((TX,622),'Demek O Yüzden',font=f1,anchor='mm',stroke_width=8),'sub',dr.textbbox((TX,258),'Psikoloji ve günlük bilimin "demek o yüzden!" anları',font=f2,anchor='mm',stroke_width=5))
bg.convert('RGB').save('/mnt/project-files/kanal-banner/x-kapak-1500x500.png',optimize=True)
