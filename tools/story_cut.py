"""Offline review cut from a source-indexed storyboard. Never calls a paid provider."""
import argparse
import hashlib
import html
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

RATE = 24000


def load(path):
    return json.loads(path.read_text())


def prepare(config):
    spec = load(config)
    board = config.parent / spec["board"]
    rows, sources = load(board/"timeline.json"), load(board/"sources.json")
    facts = (config.parent/spec["facts"]).read_text()
    codes = set(re.findall(r"^(?:\| |- )([A-Z])(?: \||:)", facts, re.M))
    if not rows or not spec["hook"] or not spec["payoff"]:
        raise ValueError("Missing story, question or payoff")
    ids = {str(i) for i in range(1,len(rows)+1)}
    for key in ("changes","pause_after"):
        if set(spec[key])-ids:
            raise ValueError(f"Unknown beat in {key}")
    seen = set()
    for i,row in enumerate(rows,1):
        if row["id"] != i or row["start"] != (rows[i-2]["end"] if i>1 else 0) or row["end"]<=row["start"]:
            raise ValueError(f"Broken board timing at {i}")
        if not row["source"] or set(row["source"].split())-codes:
            raise ValueError(f"Unmapped reporting at {i}: {row['source']}")
        if not row["frames"] or any(not sources.get(f) for f in row["frames"]):
            raise ValueError(f"Missing picture record at {i}")
        line = spec["changes"].get(str(i),row["voice"]).strip()
        if not line or len(line)>1800 or line in seen:
            raise ValueError(f"Empty, duplicate or oversized line at {i}")
        seen.add(line)
        row["voice"]=line
    return spec,rows,board


def read_take(path):
    with wave.open(str(path)) as f:
        if (f.getframerate(),f.getsampwidth(),f.getnchannels())!=(RATE,2,1):
            raise ValueError(f"Unexpected audio format: {path}")
        x=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
    active=np.flatnonzero(abs(x)>180)
    if len(active)<RATE*.03:
        raise ValueError(f"Silent take: {path}")
    return x[max(0,active[0]-1200):active[-1]+3600]


def stamp(t):
    m,s=divmod(int(t),60)
    return f"{m:02}:{s:02}"


def render(config,voice,rate):
    spec,rows,board=prepare(config)
    out=config.parent
    takes=out/"scratch"
    takes.mkdir(exist_ok=True)
    script=out/"lines"
    script.mkdir(exist_ok=True)
    audio=[]
    cursor=0
    transcript=[]
    for row in rows:
        i=row["id"]
        line=row["voice"]
        digest=hashlib.sha256(f"{voice}:{rate}:{line}".encode()).hexdigest()[:14]
        (script/f"{i:02}.txt").write_text(line)
        path=takes/f"{digest}.wav"
        if not path.exists():
            tmp=path.with_suffix(".part.wav")
            subprocess.run(["say","-v",voice,"-r",str(rate),"--file-format=WAVE",
                            "--data-format=LEI16@24000","-o",tmp,line],check=True)
            read_take(tmp)
            tmp.replace(path)
        x=read_take(path)
        pause=float(spec["pause_after"].get(str(i),.45))
        row["board_start"]=row["start"]
        row["start"]=cursor/RATE
        transcript.append(f"{stamp(row['start'])}   {i:02}   {row['source']}   {line}")
        audio.extend([x,np.zeros(round(pause*RATE))])
        cursor+=len(x)
        row["speech_end"]=cursor/RATE
        cursor+=len(audio[-1])
        row["end"]=cursor/RATE
        row["take"]=path.name
    data=np.concatenate(audio)
    data*=27000/np.max(abs(data))
    with wave.open(str(out/"radio.wav"),'wb') as f:
        f.setparams((1,2,RATE,0,'NONE',''))
        f.writeframes(data.astype('<i2').tobytes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",out/"radio.wav","-af",
                    "loudnorm=I=-18:TP=-2:LRA=9","-ar","48000","-c:a","aac","-b:a","128k",out/"Listen.m4a"],check=True)
    (out/"Transcript.txt").write_text("\n\n".join(transcript))
    (out/"measured.json").write_text(json.dumps(rows,indent=2))
    print(len(rows),"beats,",sum(len(r["voice"]) for r in rows),"characters,",stamp(cursor/RATE))
    pages=out/"pages"
    pages.mkdir(exist_ok=True)
    subprocess.run(["pdftoppm","-scale-to","1500","-jpeg",board/spec["pdf"],pages/"page"],check=True)
    links=[]
    for j,r in enumerate(rows[::3],1):
        if not (pages/f"page-{j:02}.jpg").exists():
            raise ValueError(f"Missing storyboard page {j}")
        links.append(f'<button onclick="selectPage({j},{r["start"]})">{stamp(r["start"])} · {html.escape(r["chapter"])}</button>')
    # Pages advance by reader choice only. The audio is a separate editorial review.
    (out/"Review.html").write_text(f"""<!doctype html><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Story review</title>
<style>body{{margin:2vw;background:#102630;color:#fff5df;font:18px Georgia}}
main{{display:grid;grid-template-columns:minmax(225px,23vw) 1fr;gap:2vw}}button{{display:block;
background:none;border:0;border-bottom:1px solid #446066;color:inherit;padding:9px;text-align:left;cursor:pointer;width:100%}}
button:hover,button:focus{{color:#ffc470}}audio,img{{width:100%}}a{{color:#ffc470}}
@media(max-width:800px){{main{{display:flex;flex-direction:column-reverse}}}}</style>
<p>PRIVATE STORY REVIEW &nbsp; / &nbsp; {html.escape(voice)} scratch &nbsp; / &nbsp; <a href="Transcript.txt">Measured transcript</a></p>
<main><nav>{''.join(links)}</nav><section><audio id="track" controls src="Listen.m4a"></audio>
<p>Select a chapter to cue the audio. Board text and times are earlier drafts; use the transcript for the current read.</p>
<img id="page" alt="Storyboard page" src="pages/page-01.jpg"></section></main>
<script>function selectPage(n,t){{document.querySelector('#page').src='pages/page-'+String(n).padStart(2,'0')+'.jpg';
const a=document.querySelector('#track');a.currentTime=t;a.play()}}</script>""")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("config",type=Path)
    parser.add_argument("--voice",default="Samantha")
    parser.add_argument("--rate",type=int,default=142)
    args=parser.parse_args()
    render(args.config.resolve(),args.voice,args.rate)
