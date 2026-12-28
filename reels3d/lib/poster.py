"""A thumbnail from a posed picture (poster.cjs): one big subject, 2-4 huge words, white and yellow.
The subject can stand in front of the words (mask), the rest of the picture is a touch softer and darker."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance,ImageChops
import math,os,sys
W,H=1080,1920
YEL,WHT,RED,INK='#FFD400','#FFFFFF','#F0281E','#0B0F16'
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/fonts/Anton-Regular.ttf')
SRC='.'  # folder with the pictures from poster.cjs
def words(im,txt,cy,width=960,fill=WHT,x=540,rot=0,maxh=460,ol=.055):
    s=100;f=ImageFont.truetype(FONT,s);l,t,r,b=f.getbbox(txt);s=int(min(100*width/(r-l),100*maxh/(b-t)));f=ImageFont.truetype(FONT,s);l,t,r,b=f.getbbox(txt)
    o=int(s*ol)+6;p=o+70;w,h=r-l+2*p,b-t+2*p;L=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(L);at=(p-l,p-t)
    sh=Image.new('L',(w,h),0);ImageDraw.Draw(sh).text((at[0],at[1]+o),txt,font=f,fill=235,stroke_width=o,stroke_fill=235);sh=sh.resize((w//4,h//4)).filter(ImageFilter.GaussianBlur(7)).resize((w,h))
    L.paste(Image.new('RGBA',(w,h),(0,0,0,255)),(0,0),sh);d.text((at[0],at[1]+o*.55),txt,font=f,fill=INK,stroke_width=o,stroke_fill=INK);d.text(at,txt,font=f,fill=fill,stroke_width=o,stroke_fill=INK);d.text(at,txt,font=f,fill=fill)
    if rot:L=L.rotate(rot,expand=True,resample=Image.BICUBIC)
    im.paste(L,(int(x-L.width/2),int(cy-L.height/2)),L)
def arrow(im,a,b,w=46,h=120,fill=RED,two=False):
    S=3;L=Image.new('RGBA',(W*S,H*S),(0,0,0,0));d=ImageDraw.Draw(L);n=math.hypot(b[0]-a[0],b[1]-a[1]);u=((b[0]-a[0])/n,(b[1]-a[1])/n);v=(-u[1],u[0])
    P=[(h*.8,-w/2),(h*.8,-h/2),(0,0),(h*.8,h/2),(h*.8,w/2)] if two else [(0,w/2),(0,-w/2)][::-1]
    P+= [(n-h*.8,w/2),(n-h*.8,h/2),(n,0),(n-h*.8,-h/2),(n-h*.8,-w/2)]
    Q=[((a[0]+x*u[0]+y*v[0])*S,(a[1]+x*u[1]+y*v[1])*S) for x,y in P]
    d.line(Q+Q[:2],fill=INK,width=34*S//2*2,joint='curve');d.polygon(Q,fill=INK);d.line(Q+Q[:2],fill=WHT,width=16*S,joint='curve');d.polygon(Q,fill=fill)
    L=L.resize((W,H),Image.LANCZOS);im.paste(L,(0,0),L)
def picture(name,sat=1.25,con=1.12,soft=1.6,dark=.88,top=.0,glow=22,exp=1.0):
    im=Image.open(f'{SRC}/{name}.png').convert('RGB').resize((W,H),Image.LANCZOS);m=Image.open(f'{SRC}/{name}-mask.png').convert('L').resize((W,H),Image.LANCZOS)
    im=ImageEnhance.Brightness(im).enhance(exp);im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(con)
    bg=ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(soft))).enhance(dark)
    if top:
        g=Image.linear_gradient('L').resize((W,H)).point(lambda v:int(255*top*max(0,1-v/110)));bg=Image.composite(Image.new('RGB',(W,H),'#06101f'),bg,g)
    if glow: # light behind the subject lifts it off the picture
        q=m.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(glow/2)).resize((W,H)).point(lambda v:int(255*.6*(v/255)**1.7));bg=Image.composite(Image.new('RGB',(W,H),'#fff6dc'),bg,q)
    fr=im.copy();return bg,fr,m
def front(bg,fr,m):bg.paste(fr,(0,0),m);return bg

# ---- the designs. Words stay between y 265 and 830 (Instagram's grid cuts above 240), the subject below them. ----
def cloud():
    b,f,m=picture('cloud-b',exp=1.03,dark=.97,top=.3)
    words(b,'WALK ON',385,800)
    front(b,f,m)
    words(b,'A CLOUD?',640,960,YEL)
    return b
def fault():
    b,f,m=picture('fault-b',exp=.93,top=.35,dark=.95)
    words(b,'OFF BY',385,560)
    words(b,'4 METRES',635,980,YEL)
    front(b,f,m)
    arrow(b,(330,1585),(900,1525),two=True)
    return b
def slide():
    b,f,m=picture('slide-c',top=.7)
    words(b,'100',455,760,YEL,maxh=320)
    words(b,'FLOORS DOWN',735,980)
    front(b,f,m)
    return b
DESIGNS={'cloud':cloud,'fault':fault,'slide':slide}
if __name__=='__main__': # python3 reels3d/lib/poster.py <pictures folder> <out folder> [names]
    SRC=sys.argv[1]
    for n in sys.argv[3:] or DESIGNS:DESIGNS[n]().save(f'{sys.argv[2]}/{n}.jpg',quality=93)
