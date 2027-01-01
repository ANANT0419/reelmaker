"""Colour and words for a painted cover (paint.py): poster_words.py <design> <picture.png> <out.jpg>
A design: words as (text, centre y, width, colour), `down` slides the picture down, `lift` < 1 brightens the shadows,
`face` (x, y, radius) puts a soft light on the face, `sky` rows are cleaned of grain. Words stay between y 265 and 620."""
import os,sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H=1080,1920;ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..');FONT=os.path.join(ROOT,'assets/fonts/Anton-Regular.ttf')
WHT,YEL='#FFFFFF','#FFD91A'
DESIGNS={
 'cloud':dict(down=55,lift=.80,sat=1.38,con=1.12,sky=430,face=(560,750,100),words=[('WALK ON',345,560,WHT),('A CLOUD?',518,720,YEL)]),
 'scream':dict(lift=.88,sat=1.12,con=1.05,words=[('3,000 SCREAMS',340,820,WHT),('1 ICE CREAM',505,820,YEL)]),
 'ring':dict(lift=.82,sat=1.2,con=1.08,words=[('STAND STILL',340,640,WHT),('GO 1,670 KM/H',496,860,YEL)]),
 'fault':dict(lift=.78,sat=1.25,con=1.12,sky=560,words=[('OFF BY',345,430,WHT),('4 METRES',525,760,YEL)]),
 'umbrella':dict(lift=.75,sat=1.25,con=1.08,words=[('WHY THE HOLE?',345,860,YEL)]),
 'pavement':dict(lift=.95,sat=1.15,con=1.06,words=[('60 KM/H',360,640,YEL),('PAVEMENT',545,640,WHT)]),
 'cable':dict(lift=.62,sat=1.2,con=1.08,words=[('PRESS IT',350,560,WHT),('HE FALLS',530,640,YEL)]),
 'straw':dict(lift=.85,sat=1.12,con=1.05,words=[('300-FOOT',322,560,WHT),('STRAW?',488,560,YEL)]),
 'moon':dict(lift=.86,sat=1.2,con=1.06,words=[('THE MOON',672,470,WHT),('IS THE RING',810,570,YEL)]),
 'robot':dict(lift=.75,sat=1.2,con=1.08,words=[('STUCK ON',345,560,WHT),('AN ASTEROID',515,820,YEL)]),
 'door':dict(lift=.75,sat=1.15,con=1.08,words=[("DON'T OPEN",340,640,WHT),('THIS DOOR',515,700,YEL)]),
 'bolt':dict(down=260,lift=.82,sat=1.25,con=1.08,words=[('0.2 SECONDS',350,760,YEL),('TO LET GO',520,560,WHT)]),
 'newyears':dict(lift=.85,sat=1.12,con=1.06,words=[('20+',378,340,YEL),('NEW YEARS',575,640,WHT)]),
 'tendays':dict(lift=.62,sat=1.15,con=1.05,words=[('10 DAYS',345,520,YEL),('VANISHED',525,640,WHT)]),
 'mountain':dict(down=230,lift=.62,sat=1.15,con=1.05,words=[('HIDDEN',325,340,WHT),('3 KM MOUNTAIN',455,800,YEL)]),
 'string':dict(lift=.85,sat=1.25,con=1.08,words=[('DELHI TO MUMBAI',335,820,WHT),('ON 1 STRING?',485,720,YEL)]),
 'march':dict(lift=.9,sat=1.12,con=1.06,words=[('NEW YEAR',340,540,WHT),('IN MARCH?',500,600,YEL)]),
 'king':dict(down=230,lift=.68,sat=1.15,con=1.06,words=[('NEW YEAR?',330,560,WHT),('SLAP THE KING',485,840,YEL)]),
 'air':dict(lift=.75,sat=1.15,con=1.06,words=[('ON FIRE?',340,520,WHT),('LET THE AIR OUT',500,880,YEL)]),
 'ship':dict(lift=.88,sat=1.25,con=1.08,words=[('400 BOXES',335,560,YEL),('OVERBOARD',500,640,WHT)]),
 'tow':dict(lift=.85,sat=1.2,con=1.08,words=[('CAN A JET',340,540,WHT),('TOW A JET?',510,720,YEL)]),
 'runner':dict(lift=.85,sat=1.15,con=1.06,words=[('HE WAS',335,560,WHT),('NEVER RUNNING',500,880,YEL)]),
 'sneeze':dict(lift=.85,sat=1.15,con=1.06,words=[('I SNEEZED',335,560,WHT),('MUM IS KEVIN',490,800,YEL)]),
 'dream':dict(down=70,lift=.85,sat=1.15,con=1.06,words=[('MY DOG IS A',335,620,WHT),('FIREWORK',505,760,YEL)]),
 'piano':dict(lift=.85,sat=1.12,con=1.05,words=[('I PLAYED',335,560,WHT),('THUNDER',510,700,YEL)]),
 'slide':dict(lift=.88,sat=1.15,con=1.08,words=[('100',382,350,YEL),('FLOORS DOWN',580,780,WHT)]),
}
def make(name,src):
    d=DESIGNS[name];a=cv2.imread(src)
    if d.get('sky'):a[:d['sky']]=cv2.fastNlMeansDenoisingColored(a,None,3,3,5,15)[:d['sky']]
    im=Image.fromarray(a[:,:,::-1]).resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2));n=d.get('down',0)
    if n:
        o=Image.new('RGB',(W,H));o.paste(im.crop((0,0,W,200)).resize((W,200+n),Image.BICUBIC),(0,0));o.paste(im.crop((0,200,W,H-n)),(0,200+n));im=o
    im=im.point([int(255*(v/255)**d['lift']) for v in range(256)]*3)
    if d.get('face'):
        x,y,r=(v//4 for v in d['face']);m=Image.new('L',(W//4,H//4),0);ImageDraw.Draw(m).ellipse((x-r,y-r,x+r,y+r),fill=80)
        im=Image.composite(ImageEnhance.Brightness(im).enhance(1.35),im,m.filter(ImageFilter.GaussianBlur(12)).resize((W,H)))
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(d['sat'])).enhance(d['con'])
    for txt,cy,w,fill in d['words']:
        f=ImageFont.truetype(FONT,100);l,t,r,b=f.getbbox(txt);f=ImageFont.truetype(FONT,int(100*w/(r-l)));l,t,r,b=f.getbbox(txt);at=(W/2-(l+r)/2,cy-(t+b)/2)
        sh=Image.new('L',(W,H),0);ImageDraw.Draw(sh).text((at[0],at[1]+10),txt,font=f,fill=255,stroke_width=10,stroke_fill=255)
        for rad,k in((40,.55),(8,.75)):im.paste((6,20,44),(0,0,W,H),sh.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(rad/4)).resize((W,H)).point(lambda v:int(v*k)))
        ImageDraw.Draw(im).text(at,txt,font=f,fill=fill);print(name,txt,round(at[1]+t),round(at[1]+b))
    return im
if __name__=='__main__':make(sys.argv[1],sys.argv[2]).save(sys.argv[3],quality=94)
