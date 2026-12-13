"""Build outlined, font-independent channel art. Run from the studio root."""
import subprocess
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageOps

root=Path(__file__).resolve().parent
navy='#061c43'
blue='#073978'
gold='#ffce24'
white='#f8fbff'
bold=TTFont(root/'ArchivoBlack.ttf')
regular=TTFont(root.parent/'fonts/Montserrat.ttf')

def outline(font,copy,cx,y,width,color,tracking=-.045):
    glyphs=font.getGlyphSet()
    advance=0
    paths=[]
    for char in copy:
        glyph=glyphs[font.getBestCmap()[ord(char)]]
        pen=SVGPathPen(glyphs)
        glyph.draw(pen)
        paths.append(f'<path transform="translate({advance:g})" d="{pen.getCommands()}"/>')
        advance+=glyph.width+tracking*font['head'].unitsPerEm
    k=width/(advance-tracking*font['head'].unitsPerEm)
    return f'<g transform="translate({cx-width/2} {y}) scale({k:.6f} {-k:.6f})" fill="{color}">'+''.join(paths)+'</g>'

def export(name,w,h,art):
    file=root/(name+'.svg')
    file.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{art}</svg>')
    subprocess.run(['rsvg-convert',file,'-o',file.with_suffix('.png')],check=True)

# A ticket-shaped tag, with a punched hole at the nose and an eye in its face.
mark=f'''<g transform="rotate(-27 500 500)">
<path d="M168 285 Q168 240 213 240 H624 Q648 240 668 260 L864 456 Q908 500 864 544 L668 740 Q648 760 624 760 H213 Q168 760 168 715 Z" fill="{gold}"/>
<circle cx="757" cy="500" r="46" fill="{navy}"/>
<path d="M218 500 Q435 182 652 500 Q435 818 218 500" fill="{navy}"/>
<circle cx="435" cy="500" r="108" fill="{white}"/>
<circle cx="450" cy="497" r="68" fill="{navy}"/>
<circle cx="489" cy="472" r="21" fill="{white}"/></g>'''
export('Mark',1000,1000,mark)
export('Avatar',1000,1000,f'<rect width="1000" height="1000" fill="{navy}"/>'+mark)
name=outline(bold,'The Other',397,156,725,white)+outline(bold,'Price Tag',1125,156,685,gold)
export('Wordmark',1500,218,name)

def place(x,y,scale,angle,art):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">{art}</g>'

def rect(x,y,w,h,r,c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'

def disc(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'

def remote():
    out=rect(-103,-284,206,585,45,'#020e26')+rect(-100,-290,200,576,44,'#518acf')+rect(-94,-285,192,570,40,'url(#body)')
    out+=disc(-49,-235,19,gold)+rect(28,-247,43,22,10,'#5287c0')
    for r,c in [(80,navy),(73,'#6cb7ff'),(66,'#246cc2'),(42,navy),(34,'#488edf')]:
        out+=disc(0,-104,r,c)
    out+=outline(regular,'OK',0,-97,39,white)
    for i in range(6):
        x=-79+i%3*55
        y=2+i//3*48
        out+=rect(x,y,48,34,13,navy)+rect(x+2,y-2,44,31,10,'#3567a1')+rect(x+15,y+11,18,4,1,white)
    out+=rect(-79,103,158,48,15,gold)+outline(bold,'PLAY',0,138,87,navy)
    for i in range(4):
        out+=rect(-79+i%2*82,161+i//2*44,75,36,12,'#75bafb')
    return out

def ticket():
    out=rect(-244,-121,492,254,21,navy)+rect(-242,-126,484,249,18,'#d3ebff')
    out+=rect(-242,-126,484,51,15,'#449aff')+rect(-242,-94,484,20,0,'#449aff')
    out+=outline(bold,'BOARDING PASS',-98,-91,231,navy)
    out+=outline(bold,'LAX',-156,0,126,navy)+outline(bold,'JFK',49,0,119,navy)
    out+=place(-55,-20,.24,90,plane)
    out+=outline(regular,'GATE',-182,46,67,blue)+outline(regular,'SEAT',-55,46,62,blue)
    out+=outline(bold,'06',-183,91,54,blue)+outline(bold,'18A',-48,91,74,blue)
    out+=f'<path d="M136 -126 V124" stroke="{navy}" stroke-width="3" stroke-dasharray="8 7"/>'
    for i in range(30):
        out+=rect(161,-53+i*5,56,1+(i*17%3),0,navy)
    return out

plane=f'<path fill="{navy}" d="M0 -118 Q16 -115 16 -76 L16 -34 L115 32 V52 L15 22 L10 81 L45 106 V119 L0 108 L-45 119 V106 L-10 81 L-15 22 L-115 52 V32 L-16 -34 L-16 -76 Q-16 -115 0 -118"/>'
background='''<defs>
<radialGradient id="glow" cx=".49" cy=".5" r=".65"><stop stop-color="#105bb2"/><stop offset=".58" stop-color="#073a82"/><stop offset="1" stop-color="#041d43"/></radialGradient>
<linearGradient id="body"><stop stop-color="#2a5798"/><stop offset="1" stop-color="#041738"/></linearGradient>
<pattern id="dots" width="15" height="15" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.55" fill="#88baff" opacity=".19"/></pattern>
</defs><rect width="2560" height="1440" fill="url(#glow)"/><rect width="2560" height="1440" fill="url(#dots)"/>'''
trail='''<g fill="none" stroke="#60b4ff" stroke-width="5" stroke-linecap="round" stroke-dasharray="11 17">
<path d="M-20 416 C733 402 195 1206 1130 1120 S1750 965 2187 715 S2350 280 2680 294"/>
<path d="M68 1280 C-175 733 685 615 693 337 S248 214 528 285 S1614 53 2008 333 Q2420 533 2634 1030"/>
</g>'''
def carton():
    return '''<path d="M-148 -84 L0 -153 148 -84 V89 L0 161 -148 89Z" fill="#377cc4"/>
    <path d="M0 -12L148 -84V89L0 161Z" fill="#163c79"/>
    <path d="M-148 -84L0 -153L148 -84L0 -12Z" fill="#96d6ff"/>
    <path d="M-98 -107L-54 -128L94 -58V6L51 26V-37Z" fill="#ffce24"/>
    <path d="M-121 -25L-39 15V87L-121 47Z" fill="#c6e8ff"/>'''

art=background+trail
art+=place(278,686,1.08,23,remote())+place(2321,745,.99,-19,ticket())
art+=place(1805,224,1.16,54,plane.replace(navy,'#68adfa'))
art+=place(756,1168,1.13,-12,carton())
art+=place(2090,1160,1.3,13,carton())
art+=place(922,65,.35,11,mark)
for x,y,r in [(99,815,34),(452,571,25),(1968,799,27),(2118,548,40),(1155,1230,35),(2398,436,28)]:
    art+=place(x,y,r/40,8,f'<path fill="{gold}" d="M0 -44 Q4 -4 42 0 Q4 4 0 44 Q-4 4 -42 0 Q-4 -4 0 -44"/>')
art+=place(524,548,.333,0,mark)
art+=place(798,579,.81,0,name)
art+=outline(regular,'The hidden business of everyday things.',1403,799,1056,white,.003)
export('Banner',2560,1440,art)

def scaled(im,w):
    return im.resize((w,round(w*im.height/im.width)),Image.Resampling.LANCZOS)

banner=Image.open(root/'Banner.png').convert('RGB')
avatar=Image.open(root/'Avatar.png').convert('RGB')
phone=banner.crop((509,509,2051,931))
desktop=banner.crop((0,509,2560,931))
assert (root/'Banner.png').stat().st_size<6000000
preview=Image.new('RGB',(1440,1200),'#0f1116')
draw=ImageDraw.Draw(preview)
def label(x,y,string,size=22,fill=white):
    draw.text((x,y),string,font=ImageFont.truetype(root.parent/'fonts/Montserrat.ttf',size),fill=fill)
def circle(x,y,w):
    mask=Image.new('L',avatar.size)
    ImageDraw.Draw(mask).ellipse((0,0,999,999),255)
    preview.paste(scaled(avatar,w),(x,y),scaled(mask,w))
label(48,27,'DESKTOP',18,gold)
preview.paste(scaled(desktop,1344),(48,68))
circle(55,321,113)
label(194,329,'The Other Price Tag',37)
label(195,385,'@TheOtherPriceTag',22,'#a7b6cd')
label(48,480,'MOBILE',18,gold)
preview.paste(scaled(phone,501),(48,525))
circle(48,687,66)
label(132,690,'The Other Price Tag',26)
label(132,728,'@TheOtherPriceTag',17,'#a7b6cd')
cover=Image.open(root.parent/'episodes/remote-branded/thumbnails/Selected.jpg')
preview.paste(scaled(cover,501),(48,789))
circle(48,1096,38)
label(101,1096,'Who Bought the Buttons on Your TV Remote?',18)
label(101,1126,'The Other Price Tag',17,'#a7b6cd')
label(595,480,'TV',18,gold)
preview.paste(scaled(banner,797),(595,525))
label(595,1012,'AVATAR  /  98, 48, 32 PX',17,gold)
for x,size in [(595,98),(730,48),(818,32)]:
    circle(x,1110-size//2,size)
preview.save(root/'Preview.jpg',quality=96)
