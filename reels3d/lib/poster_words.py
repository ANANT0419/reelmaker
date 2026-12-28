"""Colour, face light and words for a painted cover (paint.py). poster_words.py picture.png  ->  final.jpg and a check sheet s.jpg.
The cloud cover's words, places and crop are written in; change them for another reel."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import os,sys,cv2,numpy as np
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')
W,H=1080,1920;FONT=os.path.join(ROOT,'assets/fonts/Anton-Regular.ttf')
a=cv2.imread(sys.argv[1]);g=cv2.fastNlMeansDenoisingColored(a,None,3,3,5,15);k=np.zeros(a.shape[:2],'uint8');k[:430]=255;a[k>0]=g[k>0]
im=Image.fromarray(a[:,:,::-1]).resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
dn=55;o=Image.new('RGB',(W,H));o.paste(im.crop((0,0,W,200)).resize((W,200+dn),Image.BICUBIC),(0,0));o.paste(im.crop((0,200,W,H-dn)),(0,200+dn))
im=o.point([int(255*(v/255)**.80) for v in range(256)]*3)
face=Image.new('L',(W//4,H//4),0);ImageDraw.Draw(face).ellipse((115,160,165,215),fill=80);im=Image.composite(ImageEnhance.Brightness(im).enhance(1.35),im,face.filter(ImageFilter.GaussianBlur(12)).resize((W,H)))
im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.38)).enhance(1.12)
def line(txt,cy,w,fill):
    f=ImageFont.truetype(FONT,100);l,t,r,b=f.getbbox(txt);s=int(100*w/(r-l));f=ImageFont.truetype(FONT,s);l,t,r,b=f.getbbox(txt);at=(W/2-(l+r)/2,cy-(t+b)/2)
    sh=Image.new('L',(W,H),0);ImageDraw.Draw(sh).text((at[0],at[1]+10),txt,font=f,fill=255,stroke_width=10,stroke_fill=255)
    for rad,k in((40,.55),(8,.75)):
        q=sh.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(rad/4)).resize((W,H)).point(lambda v:int(v*k));im.paste((6,20,44),(0,0,W,H),q)
    ImageDraw.Draw(im).text(at,txt,font=f,fill=fill);print(txt,at[1]+t,at[1]+b)
line('WALK ON',345,560,'#FFFFFF');line('A CLOUD?',518,720,'#FFD91A')
im.save('final.jpg',quality=94)
S=Image.new('RGB',(1500,1000),'#0f0f0f');S.paste(im.resize((562,1000),Image.LANCZOS),(0,0));S.paste(im.resize((180,320),Image.LANCZOS),(620,40));S.paste(Image.open(os.path.join(ROOT,'status/covers/0106.jpg')).convert('RGB').resize((180,320)),(820,40));S.paste(im.crop((0,240,W,1680)).resize((180,240)),(620,400));S.paste(im.crop((300,560,880,1010)),(900,500));S.save('s.jpg')
