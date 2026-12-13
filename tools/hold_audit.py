"""Measure picture holds on a decoded edit. A low hold count is not a quality score."""
import argparse
import json
import re
import subprocess
from pathlib import Path


def holds(movie):
    probe=subprocess.check_output(['ffprobe','-v','error','-of','json','-show_format',movie])
    duration=float(json.loads(probe)['format']['duration'])
    result=subprocess.run(['ffmpeg','-nostats','-hide_banner','-xerror','-i',movie,'-an','-vf',
        'scale=320:180,freezedetect=n=-48dB:d=1.5','-f','null','-'],check=True,capture_output=True,text=True)
    spans=[]
    for event,t in re.findall(r'freeze_(start|end): ([\d.]+)',result.stderr):
        if event=='start':spans.append([float(t),duration])
        else:spans[-1][1]=float(t)
    lengths=[b-a for a,b in spans]
    return {'file':movie.name,'seconds':duration,'count':len(spans),'hold_seconds':round(sum(lengths),2),
            'longest':round(max(lengths,default=0),2),'intervals':spans}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('movies',nargs='+',type=Path)
    args=parser.parse_args()
    print(json.dumps([holds(m) for m in args.movies],indent=2))
