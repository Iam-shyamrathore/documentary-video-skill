"""Audit every presentation frame. Output sheets are for private analysis only."""
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np


def audit(source, folder):
    folder.mkdir(exist_ok=True, parents=True)
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames",
        "-show_entries", "frame=pts_time:stream=duration,width,height", "-of", "json", source])
    info = json.loads(probe)
    times = np.array([float(f["pts_time"]) for f in info["frames"]])
    if not len(times) or np.any(np.diff(times) <= 0):
        raise ValueError("Invalid presentation order")
    stream = info["streams"][0]
    w, h = stream["width"], stream["height"]
    cv.setNumThreads(1)
    command = ["ffmpeg", "-v", "error", "-xerror", "-i", source, "-map", "0:v:0",
               "-fps_mode", "passthrough", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"]
    rows = []
    page = np.zeros((35*22, 32*40, 3), np.uint8)
    prev = None
    with subprocess.Popen(command, stdout=subprocess.PIPE) as proc:
        for i, time in enumerate(times):
            raw = proc.stdout.read(w*h*3)
            if len(raw) != w*h*3:
                raise ValueError(f"Missing frame {i}")
            im = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
            small = cv.resize(im, (320,180), interpolation=cv.INTER_AREA)
            mono = cv.cvtColor(small, cv.COLOR_BGR2GRAY)
            hue, sat, val = cv.split(cv.cvtColor(small, cv.COLOR_BGR2HSV))
            yellow = (hue >= 19) & (hue <= 37) & (sat > 122) & (val > 132)
            dx = dy = scale = match = 0.
            diff = cv.absdiff(mono, prev) if i else np.zeros_like(mono)
            if i:
                points = cv.goodFeaturesToTrack(prev, 90, .015, 9)
                if points is not None and len(points) >= 8:
                    new, ok, err = cv.calcOpticalFlowPyrLK(prev, mono, points, None, maxLevel=2)
                    keep = ((ok==1) & (err<18)).ravel()
                    if keep.sum() >= 7:
                        mat, mask = cv.estimateAffinePartial2D(points[keep], new[keep],
                                                             ransacReprojThreshold=1.6)
                        if mat is not None:
                            match = mask.sum()/len(points)
                            dx, dy = mat @ [160,90,1] - [160,90]
                            scale = np.hypot(*mat[:,0])-1
            rows.append([i,time,round(float(diff.mean()),3),round(float((diff>20).mean()),5),
                         round(float(yellow.mean()),6),round(float(sat.mean()),2),
                         *[round(float(a),6) for a in [match,dx,dy,scale]],
                         hashlib.blake2s(raw,digest_size=10).hexdigest()])
            prev = mono
            y,x = divmod(i%1120,32)
            page[y*22:y*22+22,x*40:x*40+40] = cv.resize(small,(40,22),interpolation=cv.INTER_AREA)
            if i%1120==1119 or i+1==len(times):
                cv.imwrite(str(folder/f"all-{i//1120:02}.jpg"),page,[cv.IMWRITE_JPEG_QUALITY,94])
                page.fill(0)
            if i==0 or int(time)!=int(times[i-1]):
                cv.imwrite(str(folder/f"sec-{int(time):03}.jpg"),small)
        if proc.stdout.read(1):
            raise ValueError("Extra frames from ffmpeg")
    if proc.returncode:
        raise RuntimeError("Decoder failure")
    with (folder/"frames.csv").open("w",newline="") as out:
        writer=csv.writer(out)
        writer.writerow("frame,seconds,delta,changed20,yellow,saturation,consensus,dx320,dy180,scale_delta,hash".split(","))
        writer.writerows(rows)
    # Candidate boundaries, not a count of editorial cuts. Exclude adjacent flash frames.
    d=np.array([r[2] for r in rows])
    picks=[i for i in range(1,len(d)) if d[i]>20 and d[i]==max(d[max(0,i-4):i+5])
           and d[i]>2.4*np.median(d[max(0,i-6):i+7]) and rows[i][6]<.35]
    (folder/"candidates.csv").write_text("frame,seconds,delta\n"+"".join(
        f"{i},{times[i]:.4f},{d[i]}\n" for i in picks))
    print(len(rows), "frames;", len(picks), "candidate boundaries;", stream)


if __name__=="__main__":
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
