"""Local-only conform. Sentence boundaries measured on the approved 48 kHz takes."""
import json
import math
import re
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path('../../../tools').resolve()))
from gate import read_pcm, verify_takes, require

rate=48000
out=Path('natural')
out.mkdir(exist_ok=True)
marks=[
    [0,2.10,2.94,5.14],[0,1.43,7.20],[.40,3.02,4.20],[.36,1.90,4.16],
    [.10,1.43,4.20,6.55],[0,1.33],[0,2.80,9.78],[.34,2.18,5.93],
    [0,1.74,3.97],[.34,3.64,6.55],[.11,1.77,7.13],[.34,2.54,3.82,11.54],
    [.31,5.29],[.1,2.22,3.45,8.27,9.95],[.36,1.26,5.51],[0,1.43,2.52]
]
inserts={2:dict(double=2.76),7:dict(dollar=6.34),8:dict(multiply=3.84),
         11:dict(split=4.48,living=9.55),12:dict(hardware=7.04),14:dict(value=5.91),
         15:dict(store=3.48,promoted=8.40,boat=10.44),16:dict(out=5.02)}
# Word-level inserts within long caption sentences, relative to the source WAV.
splits={(2,1):[('from its',4.46)],(7,1):[('a dollar',6.55)],(8,1):[('a million',3.80)],
        (11,1):[('it can',4.40)],(11,2):[('and it',10.16)],(12,2):[('its devices',7.02)],
        (13,0):[('and more',3.29)],(14,2):[('about two',5.62)],
        (15,1):[('while you',3.70)],(15,2):[('and it',7.31),('when all',9.45)],
        (16,2):[('every other',4.94)]}
def stamp(seconds):
    ms=round(seconds*1000)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'

def save(name,data):
    with wave.open(str(out/name),'wb') as w:
        w.setparams((1,2,rate,0,'NONE',''))
        w.writeframes(data)

script=Path('../script.txt').read_text().strip().splitlines()
takes=[(p.name,read_pcm(p)) for p in sorted(Path('jordan').glob('*.wav'))]
require(len(takes)==len(script)==len(marks),'Take count')
pcm=bytearray()
clock=[]
cues=[]
transcript=[]
for i,((name,raw),line,starts) in enumerate(zip(takes,script,marks),1):
    start=len(pcm)/(2*rate)
    pcm.extend(raw)
    length=len(raw)/(2*rate)
    pcm.extend(bytes(2*round(rate*(.26 if i==16 else .05))))
    clock.append(dict(id=i,start=start,end=len(pcm)/(2*rate),marks=starts,inserts=inserts.get(i,{})))
    sentences=re.split(r'(?<=[.?!]) +',line)
    require(len(sentences)==len(starts),name)
    transcript.append(stamp(start)+'  '+line)
    for j,text in enumerate(sentences):
        times=[starts[j]]
        indices=[0]
        for phrase,at in splits.get((i,j),[]):
            times.append(at)
            indices.append(text.index(phrase))
        times.append(starts[j+1] if j+1<len(starts) else length)
        indices.append(len(text))
        for k,(a,b) in enumerate(zip(times,times[1:])):
            piece=text[indices[k]:indices[k+1]].strip()
            lines=[piece]
            if len(piece)>40:
                options=[(piece[:p],piece[p+1:]) for p,c in enumerate(piece) if c==' ']
                lines=min(options,key=lambda pair:abs(len(pair[0])-len(pair[1])))
            require(max(map(len,lines))<=41 and a<b,piece)
            cues.append(f'{len(cues)+1}\n{stamp(start+a)} --> {stamp(start+b)}\n'+'\n'.join(lines))
clock[0]['narrator']='Narration: Deepgram Jordan'
clock[4]['press']=marks[4][3]-marks[4][2]-.56
credits=len(pcm)/(2*rate)
frames=math.ceil((credits+6)*30)
require(frames<=9000,'Over five minutes')
pcm.extend(bytes(frames*3200-len(pcm)))
clock.append(dict(id=17,start=credits,end=frames/30,marks=[0]))
verify_takes(bytes(pcm),takes)
save('Jordan-aligned.wav',bytes(pcm))
(out/'clock.json').write_text(json.dumps(clock,indent=2))
(out/'English.srt').write_text('\n\n'.join(cues)+'\n')
(out/'Transcript.txt').write_text('\n\n'.join(transcript)+'\n')
chapters=[';FFMETADATA1']
for i,j,title in [(0,2,'Check your remote'),(2,6,'The screen you skipped'),(6,11,'A dollar per customer'),
                  (11,16,'Beyond the hardware'),(16,17,'Sources')]:
    chapters.extend(['[CHAPTER]','TIMEBASE=1/1000',f"START={round(clock[i]['start']*1000)}",
                     f"END={round(clock[j-1]['end']*1000)}",'title='+title])
(out/'chapters.txt').write_text('\n'.join(chapters)+'\n')
voice=np.frombuffer(pcm,dtype='<i2').astype(float)/32768
subs=cues
# Original electric-piano harmonics, soft mallets and button detents.
bed=np.zeros_like(voice)
rng=np.random.default_rng(194)
def note(t,hz,length,amp,mode='key'):
    p=round(t*rate)
    n=min(len(bed)-p,round(length*rate))
    if n<=0:return
    x=np.arange(n)/rate
    f=math.tau*hz*x
    if mode=='click':
        wavelet=(rng.normal(0,.28,n)+np.sin(f*(1-.3*x/length)))*np.exp(-x*120)
    else:
        wavelet=(np.sin(f)+.24*np.sin(2.001*f)+.12*np.sin(3.005*f))*np.exp(-4*x/length)*(1-np.exp(-x*180))
    bed[p:p+n]+=amp*wavelet*np.minimum(1,(n-np.arange(n))/120)

for i,t in enumerate(np.arange(.08,credits+4,.264)):
    beat=next(c['id'] for c in clock if c['end']>t)
    if beat in (6,13) or credits-3<t<credits:continue
    chord=[(50,57,64,65),(46,53,60,62),(41,48,55,57),(48,55,62,64)][i//16%4]
    hz=lambda v:440*2**((v-69)/12)
    if i%16==0:
        for k,v in enumerate(chord):note(t+.04*k,hz(v),4.3,.012)
    if i%8 in (0,5):note(t,hz(chord[0]-12),1.35,.022)
    if i%16 in (3,6,10,13) and beat not in (8,9,10,12):
        note(t,hz(chord[(i//3)%3+1]+12),.69,.009)
    if i%4==2:note(t,1020,.042,.009,'click')
for b,j in [(1,1),(1,2),(1,3),(2,1),(3,2),(4,1),(5,0),(5,3),(7,1),(8,2),(9,1),(10,1),(11,1),(12,2),(12,3),(14,1),(16,1)]:
    t=clock[b-1]['start']+clock[b-1]['marks'][j]
    if b==5 and j==3:t-=.34
    note(t,581,.04,.055,'click')
    note(t+.064,372,.05,.04,'click')
    note(t+.095,587,.32,.021)
for k,hz in enumerate([146.83,220,293.66,440,659.26]):note(credits+k*.155,hz,4,.029)
bed[-rate*2:]*=np.linspace(1,0,rate*2)
score=np.rint(bed*32768).astype(np.int32)
mix=np.frombuffer(pcm,dtype='<i2').astype(np.int32)+score
require(abs(mix).max()<32768,'Lower music, never adjust Jordan')
save('Score.wav',score.astype('<i2').tobytes())
save('Mix.wav',mix.astype('<i2').tobytes())
print(frames,frames/30,len(cues),abs(mix).max()/32768)
