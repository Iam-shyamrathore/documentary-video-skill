"""Original illustrative thumbnail studies. No retrieved thumbnails enter the art."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

here = Path(__file__).resolve().parent
display = here.parents[2]/'episodes/remote-branded/draft/art/1.ttf'
sans = here.parents[2]/'fonts/Montserrat.ttf'
gold = '#ffdc36'
ink = '#070d19'
rng = np.random.default_rng(23)

def text(im, rect, string, color, face=display, stroke=0):
    x,y,w,h = rect
    font = ImageFont.truetype(face,240)
    a,b,c,d = font.getbbox(string)
    layer = Image.new('RGBA',(c-a+stroke*2,d-b+stroke*2))
    ImageDraw.Draw(layer).text((stroke-a,stroke-b),string,font=font,fill=color,
                              stroke_width=stroke,stroke_fill=ink)
    im.alpha_composite(layer.resize((w,h),Image.Resampling.LANCZOS),(x,y))

def field(size, colors):
    rgb=np.array([list(bytes.fromhex(c)) for c in colors],dtype=np.uint8)
    return Image.fromarray(rgb[:,None,:]).resize(size).convert('RGBA')

def panel(im,rect,r,colors):
    x,y,w,h=rect
    mask=Image.new('L',(w,h))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    im.paste(field((w,h),colors),(x,y),mask)

def background():
    y,x=np.mgrid[0:1080,0:1920]
    light=np.exp(-((x-1260)**2+(y-500)**2)/490000)
    return Image.fromarray((np.array([3,15,44])+light[:,:,None]*[21,105,207]).astype('uint8')).convert('RGBA')

def place(im,layer,x,y,angle):
    layer=layer.rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
    pos=(x-layer.width//2,y-layer.height//2)
    shadow=Image.new('RGBA',im.size)
    shadow.paste((0,0,12,190),(pos[0]+24,pos[1]+40,pos[0]+24+layer.width,pos[1]+40+layer.height),layer.getchannel('A'))
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(28)))
    im.alpha_composite(layer,pos)

def remote():
    im=Image.new('RGBA',(1120,2130))
    panel(im,(6,0,1100,2120),192,['344861','101623','090d15'])
    panel(im,(9,0,1080,2060),180,['516376','090d13','272d36','090c10'])
    panel(im,(19,0,1060,2043),170,['2a3540','171d27','131823'])
    d=ImageDraw.Draw(im)
    for r,col in [(393,'#060810'),(380,'#576272'),(374,'#191d25'),(221,'#00040d'),(203,'#485264'),(199,'#202533')]:
        d.ellipse((550-r,397-r,550+r,397+r),fill=col)
    text(im,(474,341,151,99),'OK','white',sans)
    d.polygon([(495,658),(605,658),(550,713)],fill='#eef3ff')
    for i in range(3):
        x=83+322*i
        panel(im,(x,837,289,208),95,['01040a','606775'])
        panel(im,(x+6,845,277,188),90,['596370','232730','282d34','0b0c0e'])
        if i==1:
            d.polygon([(x+85,890),(x+85,976),(x+151,933)],fill='white')
            for j in [162,195]: d.rectangle((x+j,894,x+j+16,970),fill='white')
        else:
            for j in [83,148]:
                a=x+j+(62 if i==0 else 0)
                d.polygon([(a,892),(a,973),(a+(62 if i else -62),933)],fill='white')
    for i in range(4):
        x=72+489*(i%2); y=1132+315*(i//2)
        panel(im,(x,y,472,276),85,['020407','04050b','535e6c'])
        panel(im,(x+10,y+10,452,249),74,['a4aeba','536072','2a3445'])
        panel(im,(x+10,y+5,452,227),72,['ffffff','ebeff1','c2cbd4'])
        if i==0:
            text(im,(x+46,y+57,376,121),'NETFLIX','#d90a1b')
        if i==1:
            text(im,(x+47,y+68,374,80),'prime video','#11547e',sans)
            d.arc((x+156,y+113,x+328,y+187),15,155,fill='#008ebd',width=11)
            d.polygon([(x+303,y+151),(x+335,y+150),(x+327,y+178)],fill='#008ebd')
        if i==2:
            d.rounded_rectangle((x+31,y+77,x+150,y+158),20,fill='#e51522')
            d.polygon([(x+77,y+96),(x+77,y+138),(x+115,y+117)],fill='white')
            text(im,(x+159,y+69,257,96),'YouTube','#13161b')
        if i==3:
            text(im,(x+65,y+80,325,89),'Disney+','#102351',sans)
            d.arc((x+51,y+43,x+365,y+204),209,353,fill='#1c4775',width=9)
    pixels=np.array(im)
    grain=rng.normal(0,4,(2130,1120,1))
    pixels[:,:,:3]=np.clip(pixels[:,:,:3]+grain,0,255)
    return Image.fromarray(pixels)

def arrow(im,points):
    pts=np.array(points);t=np.linspace(0,1,100)[:,None]
    path=(1-t)**2*pts[0]+2*t*(1-t)*pts[1]+t**2*pts[2]
    unit=pts[2]-pts[1];unit=unit/np.linalg.norm(unit);normal=np.array([-unit[1],unit[0]])
    end=pts[2];d=ImageDraw.Draw(im)
    for width,color in [(58,'#14080a'),(39,'#ff3229')]:
        for x,y in path[:-10]:
            d.ellipse((x-width/2,y-width/2,x+width/2,y+width/2),fill=color)
        base=end-unit*(width+97)
        d.polygon([tuple(end+unit*(width-39)),tuple(base+normal*(width+42)),tuple(base-normal*(width+42))],fill=color)

def save(im,name):
    im.convert('RGB').save(here/(name+'.jpg'),quality=94,subsampling=0)

body=remote()
im=background()
place(im,body,1468,244,-16)
text(im,(56,182,745,232),'THIS IS','white',stroke=8)
text(im,(50,430,757,294),'AN AD',gold,stroke=8)
arrow(im,[(427,834),(897,975),(969,431)])
save(im,'A-Ad')

im=background()
place(im,body.resize((852,1620)),1437,151,-13)
tag=Image.new('RGBA',(806,496))
draw=ImageDraw.Draw(tag)
draw.polygon([(0,249),(176,0),(805,0),(805,495),(176,495)],fill=gold)
draw.ellipse((83,211,157,285),fill=ink)
tag=tag.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
text(tag,(61,64,549,292),'SOLD',ink)
draw=ImageDraw.Draw(tag)
for i in range(76):draw.rectangle((65+i*7,400,66+i*7+i%4,447),fill=ink)
place(im,tag,463,493,9)
d=ImageDraw.Draw(im)
d.line([(742,451),(926,493),(1106,260)],fill='white',width=13)
d.ellipse((1089,243,1123,277),fill=ink)
d.ellipse((1098,252,1114,268),fill='white')
save(im,'B-Tag')

im=background()
place(im,body.resize((860,1635)),959,133,0)
text(im,(53,140,454,133),'YOUR','white',stroke=6)
text(im,(31,294,495,140),'REMOTE','white',stroke=6)
text(im,(1421,553,452,135),'THEIR',gold,stroke=6)
text(im,(1399,703,499,139),'BUTTON',gold,stroke=6)
arrow(im,[(1605,475),(1510,262),(1288,313)])
save(im,'C-Contrast')

sheet=Image.new('RGB',(1030,1050),'#101318')
for i,name in enumerate(['A-Ad','B-Tag','C-Contrast']):
    im=Image.open(here/(name+'.jpg'))
    for x,w in [(12,592),(628,320),(628,160)]:
        sheet.paste(im.resize((w,w*9//16),Image.Resampling.LANCZOS),(x,350*i+(211 if w==160 else 8)))
sheet.save(here/'Feed.jpg',quality=95)
