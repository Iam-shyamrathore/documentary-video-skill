"""Bind shot ranges and asset hashes to the Jordan-only private review."""
import json
import shutil
from hashlib import sha256
from pathlib import Path

root=Path('..')
out=Path('natural')
edits=json.loads((out/'edits.json').read_text())
frames=round(json.loads((out/'clock.json').read_text())[-1]['end']*30)
shots=[]
ledger=[]

def source(path,origin,kind='original'):
    return dict(file=path,sha256=sha256((root/path).read_bytes()).hexdigest(),
                origin=origin,kind=kind,rights='pending',
                disclosure='Illustrated device and screens using real service names. Not actual device footage or proof of any particular deal.')

base=[source('draft/film.js','Original blue documentary graphics','illustration'),
      source('draft/remote.js','Illustrative keys with editorial service names based on producer thumbnail','illustration'),
      source('thumbnails/Selected.jpg','Producer-supplied artwork: thumbnail and design reference only','archive'),
      source('production/natural/Score.wav','Original synthesized score and effects'),
      source('production/conform.py','Jordan edit and score source'),
      source('production/natural/English.srt','English captions from commissioned script')]
for i in (1,2,3):
    base.append(source(f'draft/art/{i}.ttf','Google Fonts, Barlow Condensed and DM Sans','archive'))
for edit,nxt in zip(edits,edits[1:]+[dict(frame=frames)]):
    beat=edit['beat']
    shot=[beat,edit['name'],edit['frame'],nxt['frame']-edit['frame']]
    shots.append(shot)
    assets=base.copy()
    if beat<=16:
        assets.append(source(f'production/jordan/{beat:03}.wav','Deepgram Jordan commissioned narration'))
    ledger.append(dict(shot=shot,assets=assets))
(out/'shots.json').write_text(json.dumps(shots,indent=2))
(root/'assets.json').write_text(json.dumps(ledger,indent=2))
shutil.copyfile(out/'English.srt',out/'review.srt')
shutil.copyfile(root/'thumbnails/Selected.jpg',out/'poster.jpg')
