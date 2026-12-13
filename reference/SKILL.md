---
name: photo-documentary-maker
description: Make a cinematic photo documentary video end to end (Beginning To Now style): pick a niche, get 10 ideas, fact-checked script, voiceover, free archive photos, colorize, maps, edit and render the MP4.
---

# Photo Documentary Maker

Turns a topic into a finished, upload-ready documentary video in the "Beginning To Now" style: real archive photos that fade from black-and-white into color, slow push-ins, satellite maps with glowing pins, serif date cards on black, white subtitles in a cinematic letterbox bar, and a quiet orchestral score under one calm narrator.

The person using this skill is usually NOT technical. Do every step for them. Ask only the questions listed below, keep messages in simple English, and show progress with the task list.

## The flow (follow in order)

1. **Niche** – ask which kind of documentary (list below).
2. **Length** – ask: 1 minute (Short / teaching demo), 8–12 minutes, or 20+ minutes. Default 1 minute.
3. **10 ideas** – give 10 numbered ideas for that niche. They pick one (or type their own).
4. **Script** – research, fact-check, write. Show it to them. If they already pasted a script, skip steps 1–4 and go straight to step 5 (still fact-check it and tell them about any wrong facts before using it).
5. **Voiceover** – ElevenLabs MCP or Higgsfield MCP, whichever is connected. Confirm the voice with a short sample first.
6. **Timing** – cut the voiceover into sentences with timestamps.
7. **Visuals** – search the web/archives for free-to-use photos for every sentence, log the licences.
8. **Colorize** (optional, AI) – keep originals for the black-and-white → color fade.
9. **Music & sound effects** – licensed only.
10. **Edit & render** – build `timeline.json`, render with the bundled renderer, mix audio.
11. **Check & deliver** – look at frames, check sync and facts, send the MP4 + a credits file for the description.

Set up a task list with these steps at the start. Tell the user in one line what you are doing at each big step; do not narrate every tool call.

### Step 1 – niche menu

Ask with a numbered list (AskUserQuestion only allows 4 options, so write the list in a message and let them reply with a number or their own idea):

1. War & battles (WW1, WW2, Rome vs Carthage, Napoleon, Cold War)
2. Empires & ancient civilizations (Rome, Egypt, Mongols, Ottomans, Aztecs)
3. Ancient humans & prehistory (Neanderthals, first cities, Ice Age)
4. Money, economics & business history (Great Depression, oil, dollar, famous companies)
5. Famous people / biographies (leaders, inventors, explorers)
6. Inventions, science & technology (flight, electricity, the space race)
7. Disasters (Titanic, Chernobyl, Pompeii, the 1918 flu)
8. Countries & cities – "the entire history of …" (Japan, New York, Africa)
9. Exploration & discovery (polar expeditions, Columbus, the Moon)
10. Wildlife & nature history (extinct animals, how a species spread)
11. Space & Earth (Earth's history, planets — NASA images are public domain)
12. Mysteries & historical crime (lost civilizations, famous heists)
13. Religion & mythology (handle respectfully, no claims about which belief is true)

### Step 3 – 10 ideas rules

- Format each idea as a title the channel would use: "The ENTIRE History of …", "How … Became …", "Why … Collapsed", "… Explained in 10 Minutes". Short (under 60 characters), curiosity-driven, no clickbait lies.
- Mix famous topics with less-covered ones. If the user says a competitor already did a topic, avoid it.
- Prefer topics that have lots of public-domain photos (roughly 1850–1960, US government, NASA, Library of Congress, pre-1929 works) — the style depends on real images. For ancient topics, plan on maps, museum photos of artifacts (often CC BY-SA), paintings and engravings.
- One line under each idea saying why it works.

### Step 4 – script rules

- **Fact-check every claim** with web searches before writing it (dates, numbers, names, quotes). Use ranges and "an estimated …" for disputed numbers. Never invent quotes.
- Simple English, short sentences, present or past tense, calm narrator voice. One idea per sentence — every sentence becomes one picture.
- Write numbers the way the narrator says them: "nineteen fourteen", "six million", "eleven a.m.". (Subtitles later use digits.)
- Open cold: place + time in the first line ("Summer, nineteen fourteen."). No "like and subscribe" line, no intro chatter.
- Length guide: about 140–150 spoken words per minute. 1 minute ≈ 125–140 words.
- End with a quiet, factual closing line (cost, legacy) — not a moral lecture.
- Under the script, list picture notes: what image or map each sentence needs.
- Show the script to the user and wait for an OK if they are present (or proceed and say so if they asked you to just do it).

### Step 5 – voiceover

Use whichever is connected (check with ToolSearch for `ElevenLabs` / `Higgsfield`):

- **ElevenLabs**: `creative_list_voices` → pick a deep, calm, older documentary voice (or the one the user names) → `creative_generate_speech`. Never repeat a call to "retry" (it charges again).
- **Higgsfield**: `list_voices` → `generate_audio` with `model: "seed_audio"`, `voice_type: "preset"`, `voice_id`. Calm male narrator presets that work well: "Harrison", "Alistair", "Arthur". Then `jobs_wait`, then download the result URL with curl.
- First generate ONE short sample line and let the user hear/approve the voice (unless they already chose). For long scripts, generate in batches of ~1 minute with the exact same voice and settings.
- If the 1-minute version comes out a bit long, speed it up slightly: `ffmpeg -i vo.wav -af atempo=1.08 vo_fast.wav` (keep between 1.0 and 1.1).

### Step 6 – timing

```
ffmpeg -i audio/vo.wav -af silencedetect=noise=-35dB:d=0.12 -f null - 2>&1 | grep -o 'silence_\(start\|end\): [0-9.]*' | paste - - 
```
Map the pauses to the script sentences (longer pauses = sentence ends, short ones = commas). Write the table: sentence → start → end. Add a 2-second intro (black + wind) before the voice: every voice time + 2.0 = video time. Total video = intro + voice + ~4–6 s music tail.

### Step 7 – finding visuals (licences matter)

Project layout (create it): `PROJECT/{img,color,maps,fonts,audio,work,out}`.

Fonts (free, Google Fonts on GitHub — works from the sandbox):
```
cd PROJECT/fonts
curl -sSLo Cinzel.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/cinzel/Cinzel%5Bwght%5D.ttf"
curl -sSLo Montserrat.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf"
curl -sSLo CormorantGaramond.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf"
```
(If the download is blocked, ask the user to attach the three .ttf files from fonts.google.com, or copy any installed serif/sans .ttf to those three file names.)

Map base (NASA, public domain) — equirectangular world map, 3840px thumbnail (sharp enough for maps):
```
python3 -c "import commons_tool as c; print(c.url_for('File:Whole world - land and oceans.jpg', 3840))" > /tmp/u.txt
curl -sS -A 'DocumentarySkill/1.0 (educational documentary research)' -o PROJECT/maps/world.jpg "$(cat /tmp/u.txt)"
```

Where to search (in this order):
1. **Wikimedia Commons** with `commons_tool.py search` (one query at a time). Write queries like the archive would caption them: "Somme 1916 trench", "Bundesarchiv Bild 183 …", "Armistice Day 1918 crowd", "NARA 111-SC …". Use the web search tool too, to find exact Commons file titles.
2. Library of Congress, NASA, US National Archives (public domain) — find titles via web search, then download through Commons if mirrored there.
3. Storyblocks images/video (if the Storyblocks MCP is connected and the user has a plan) for generic shots (fields, ruins, skies).

Licence rules — log every image in `PROJECT/out/CREDITS_and_LICENSES.txt` as you go:
- **Public domain** (pre-1929 publications in the US, US government/NASA/NARA/LoC works, items tagged PD on Commons): free to use.
- **CC BY / CC BY-SA** (e.g. Bundesarchiv photos "CC BY-SA 3.0 de"): allowed for monetized YouTube, but the credit line MUST go in the description. CC BY-SA also means the edited/colorized version is shared under the same licence.
- **Avoid**: Imperial War Museum's own downloads (non-commercial licence — Commons copies that are tagged public domain are fine), getty/alamy/news-agency photos, anything "all rights reserved", famous photos still under copyright (e.g. Khaldei's Reichstag flag), images from other YouTubers' videos.
- Check what a photo really shows. Many famous photos are misidentified (e.g. the "Princip arrest" photo shows a different man). If unsure, use a safer photo.
- Prefer images at least 1280px wide. Portraits can be smaller (they are shown framed).

Download with the helper (`name|File:Title.jpg` per line):
```
python3 commons_tool.py get PROJECT list.txt
```
Then make a contact sheet with PIL and LOOK at it (Read the image) before using anything: check content, watermarks (crop them out with `crop`), scan cards (crop to the photo), text that must not show.

Coverage target: one image per sentence, 0.8–4 s per shot; fast sequences (1 s each) for lists like "Tanks. Aircraft. Poison gas."

### Step 8 – colorizing (optional but part of the look)

- Higgsfield: upload with `media_upload` (curl PUT), `media_confirm`, then `generate_image_batch` with `model: "flux_3_image"`, `resolution: "1.5k"`, `aspect_ratio: "auto"`, the photo as `image_references`, and a prompt like: "Colorize this black and white historical photograph only. Keep every person, face, pose, composition and grain exactly identical. Realistic muted period colors: … Subtle believable documentary colorization, no added objects." Name the real colors (uniform colors, buildings, sky).
- Submit at most 4 at a time (more gets rate-limited), poll with `jobs_wait`, download PNGs into `PROJECT/color/<same name>.png`.
- Some war photos (Nazi-era, weapons, crowds) get blocked as "nsfw" by the model. Do NOT try to get around it — just keep that photo black-and-white (set `bw2c: null`). Mixing B/W and color is normal in this style.
- Keep spend low: 1.5k resolution, one generation per photo, never more than 90 credits for a single generation.
- ElevenLabs alternative: `creative_edit_image` with the uploaded photo as reference.
- Colorizing real photos does NOT need YouTube's "altered or synthetic content" label. Fully AI-generated realistic scenes of real events DO — avoid them in this style.

### Step 9 – music & sound effects

- Storyblocks MCP (if connected): `search_audio` (music: required_keywords "cinematic" or "orchestral", moods sad/serious/dark, no vocals, ≥ video length) and SFX (wind, deep hit, clock ticking, distant explosions, crowd cheering). Download with `get_download_url` only for the items you will use (each call is a licensed download). Save IDs to the credits file.
- No Storyblocks: Higgsfield `generate_audio` with a music model (e.g. `suno_music`, instrumental, "slow somber orchestral documentary score") and `mirelo_text_to_audio` for SFX; or ask the user to attach a licensed track. Never use copyrighted film scores.
- Check where the music track is loud (it may start very quiet): use ffmpeg to measure, and trim the start so the build lands where you want.

### Step 10 – edit & render

Write `PROJECT/timeline.json` (times in seconds of the final video), then:
```
python3 b2n_render.py PROJECT preview 3 9.5 20 41      # stills in PROJECT/work/prev — LOOK at them
python3 b2n_render.py PROJECT                          # full render → PROJECT/out/video_noaudio.mp4 (≈5–8 min per minute of video on 2 CPUs; run in background and poll)
```

timeline.json format:
```json
{
  "duration": 60, "width": 1920, "height": 1080, "fps": 30, "letterbox": true, "subtitles": true,
  "subs": [[2.00, 3.44, "Vienna, 1908."], [3.79, 7.66, "A young man from Austria ..."]],
  "shots": [
    {"t0": 0, "t1": 7.9, "type": "map", "cam0": [14, 50, 60], "cam1": [16.4, 48.2, 18], "fade_in": 1.0,
     "titles": [{"text": "AUSTRIA-HUNGARY  ·  1908", "y": 0.05, "at": 0.8}],
     "pins":  [{"name": "VIENNA", "lon": 16.37, "lat": 48.21, "at": 1.5, "sub": "ACADEMY OF FINE ARTS", "sub_at": 2.5}],
     "glows": [{"lon": 10.5, "lat": 51, "r_deg": 5, "color": [0.85, 0.18, 0.12], "label": "GERMANY", "at": 0.1}],
     "lines": [{"from": [13.4, 52.5], "to": [21.0, 52.2], "at": 0.8, "dur": 0.8, "color": [1, 0.55, 0.45]}]},
    {"t0": 7.9, "t1": 10.2, "type": "photo", "img": "portrait", "fit": true, "crop": [0.06, 0, 0.94, 0.4],
     "z": [1.0, 1.05], "c": [[0.5, 0.5], [0.5, 0.48]], "bw2c": 0.2, "rib": ["NAME", "BORN 1889, AUSTRIA"], "rib_at": 0.9},
    {"t0": 10.2, "t1": 14, "type": "photo", "img": "trench", "z": [1.0, 1.09], "bw2c": 0.3, "parallax": true},
    {"t0": 22, "t1": 24.6, "type": "card", "big": "1 JULY 1916", "cap": "The Battle of the Somme"},
    {"t0": 53, "t1": 60, "type": "card", "big": "70-85 MILLION", "cap": "estimated deaths", "hold": true, "fade_out": [57.8, 59.4]}
  ]
}
```
Field guide:
- `map`: camera `[lon, lat, width_in_degrees]` moves from cam0 to cam1 (zoom in = smaller width). Pins = glowing labelled dots; glows = soft colored regions for countries/alliances (approximate, not exact borders); lines draw on over `dur`. Colors are 0–1 RGB. Use red for one side, blue for the other.
- `photo`: `img` = file name without extension (uses `color/<img>.png` if present, else `img/<img>.jpg`). `crop` = [x0, y0, x1, y1] fractions. `fit: true` for portraits/tall images (framed print on blurred background). `z` = push-in from/to (1.0–1.12). `c` = center from/to (fractions). `bw2c` = second when the B/W→color fade starts (null = stay as-is). `parallax: true` fakes 2.5D depth on landscapes. `rib` = red name ribbon [title, subtitle].
- `card`: black date/era card. Use before a new era or a key date (dip to black + clock tick).
- `subs`: one sentence per card, digits allowed, times from the voice timing (+ intro offset).
- Cut on sentence changes. Every shot touches the next (no gaps).

Audio mix (adjust delays to your timeline):
```
ffmpeg -y -i audio/vo.wav -i audio/music.wav -i audio/sfx_wind.wav -i audio/sfx_hit.wav -i audio/sfx_clock.wav -filter_complex "
[0:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay=2000|2000,apad=whole_dur=60[vo];[vo]asplit=2[v1][vsc];
[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:60,asetpts=PTS-STARTPTS,afade=t=in:d=2,afade=t=out:st=56:d=4,volume=0.6[m];
[m][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=80:release=600[md];
[2:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:9,afade=t=in:d=1,afade=t=out:st=5:d=4,volume=0.3[w];
[3:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay=8900|8900,volume=0.45[h];
[4:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:2.5,afade=t=out:st=2:d=0.5,adelay=22000|22000,volume=0.35[c];
[v1][md][w][h][c]amix=inputs=5:normalize=0:duration=first,atrim=0:60,loudnorm=I=-14:TP=-1.5:LRA=11[out]" -map "[out]" -ar 48000 audio/mix.wav
ffmpeg -y -i out/video_noaudio.mp4 -i audio/mix.wav -c:v libx264 -preset veryfast -crf 21 -c:a aac -b:a 256k -shortest -movflags +faststart out/FINAL.mp4
```
Sound design: wind under the opening, a deep hit on the title/name reveal and on the war-starts moment, clock tick on date cards, distant explosions under battle shots, crowd swell after victory/armistice lines, silence (music only) on tragedy shots. Music sits ~18–22 dB under the voice (the sidechain does it). Final loudness −14 LUFS.

### Step 11 – check & deliver

- Grab 9–12 frames from the final MP4 into a contact sheet and LOOK: wrong photo, cut-off faces, text over faces, watermarks, subtitles in sync, map labels readable.
- Re-read the subtitles against the facts one more time.
- Send the MP4 and `CREDITS_and_LICENSES.txt` with SendUserFile. Tell them: paste the credits into the description; which photos stayed B/W and why; anything approximate (e.g. map regions).
- If the file is large (>150 MB), send a CRF 21–23 version.

## YouTube safety rules (always)

- Educational, neutral, factual tone. Never praise or excuse dictators, extremist groups or atrocities; never use their slogans as titles.
- No graphic images: no corpses, executions, injuries, camp atrocity photos. Show places, documents, maps, memorials instead (e.g. a snowy railway at Auschwitz-Birkenau labelled "today a memorial").
- Hate symbols (swastikas etc.): only where they already appear in real historical photos; crop tight where possible; never zoom in on them, use them as design elements, or put them in thumbnails. Tell the user this may still limit ads on some videos.
- Suicide and death: state facts plainly ("took his own life"), no method details.
- No real-face AI fakes of real people; colorization only.
- If a policy concern means changing the user's content, tell them what you changed and why.

## Bundled scripts

Write these two files into the working directory before starting (copy exactly).

### commons_tool.py
```python
#!/usr/bin/env python3
"""Wikimedia Commons helper (search + safe download).
  python3 commons_tool.py search "query one" "query two"      -> prints title | size | licence
  python3 commons_tool.py get PROJECT_DIR list.txt              -> downloads 'name|File:Title.jpg' lines to PROJECT_DIR/img/name.jpg
Rules learned the hard way: Commons rate-limits hard (HTTP 429). Search ONE query at a time with pauses,
download through the standard thumbnail sizes (1920 / 1280) and only fall back to the original file.
"""
import sys, json, time, hashlib, os, urllib.parse, urllib.request
UA = {'User-Agent': 'DocumentarySkill/1.0 (educational documentary research)'}

def fetch(url, tries=5):
    for a in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e:
            if '404' in str(e): raise
            time.sleep(10 * (a + 1))
    raise RuntimeError('failed ' + url)

def search(q, n=8):
    p = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': q, 'gsrnamespace': 6, 'gsrlimit': n,
         'prop': 'imageinfo', 'iiprop': 'size|extmetadata'}
    r = json.loads(fetch('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p)))
    out = []
    for pg in sorted(r.get('query', {}).get('pages', {}).values(), key=lambda x: x.get('index', 0)):
        ii = pg['imageinfo'][0]; m = ii.get('extmetadata', {})
        out.append((pg['title'], ii['width'], ii['height'], m.get('LicenseShortName', {}).get('value', '?')))
    return out

def url_for(title, width=None):
    n = title.replace('File:', '').replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n)
    if width is None: return f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}'
    suf = q + ('.jpg' if n.lower().endswith(('.tif', '.tiff')) else '')
    return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{suf}'

if __name__ == '__main__':
    if sys.argv[1] == 'search':
        for q in sys.argv[2:]:
            print('##', q)
            try:
                for t in search(q): print('  ', t[0][:110], f'{t[1]}x{t[2]}', '|', t[3])
            except Exception as e: print('   search failed (rate limit?) - wait 60s and retry:', e)
            time.sleep(12)
    elif sys.argv[1] == 'get':
        proj, lst = sys.argv[2], sys.argv[3]; os.makedirs(f'{proj}/img', exist_ok=True)
        for line in open(lst).read().strip().splitlines():
            name, title = [x.strip() for x in line.split('|', 1)]
            fn = f'{proj}/img/{name}.jpg'
            if os.path.exists(fn) and os.path.getsize(fn) > 1000: print('have', name); continue
            for w in (1920, 1280, None):
                try:
                    data = fetch(url_for(title, w), tries=3); open(fn, 'wb').write(data); print('ok', name, w or 'original', len(data)); break
                except Exception as e: print('  ', name, w, e); time.sleep(8)
            time.sleep(6)
```

### b2n_render.py
```python
#!/usr/bin/env python3
"""Beginning-To-Now style documentary renderer.
Usage:
  python3 b2n_render.py project_dir                 # full render -> project_dir/out/video_noaudio.mp4
  python3 b2n_render.py project_dir preview 3 9.5   # stills -> project_dir/work/prev/
Reads project_dir/timeline.json. Images: project_dir/color/<name>.png (preferred) or project_dir/img/<name>.jpg.
Map base: project_dir/maps/world.jpg (equirectangular, 2:1). Fonts: project_dir/fonts/{Cinzel,Montserrat,CormorantGaramond}.ttf
"""
import sys, os, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Image.MAX_IMAGE_PIXELS = None

ROOT = os.path.abspath(sys.argv[1])
TL = json.load(open(f'{ROOT}/timeline.json'))
W, H, FPS = TL.get('width', 1920), TL.get('height', 1080), TL.get('fps', 30)
LETTERBOX = TL.get('letterbox', True)
PH = int(round(W / 2.35)) // 2 * 2 if LETTERBOX else H
TOP = (H - PH) // 2
DUR = float(TL['duration'])
S = W / 1920.0  # scale for fonts/sizes

def font(name, size, var=None):
    f = ImageFont.truetype(f'{ROOT}/fonts/{name}.ttf', int(size * S))
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f
F_SUB = font('Montserrat', 34, 'SemiBold')
F_LABEL = font('Cinzel', 40, 'SemiBold')
F_LABEL_S = font('Cinzel', 28, 'SemiBold')
F_CARD = font('Cinzel', 120, 'Regular')
F_CAP = font('CormorantGaramond', 54, 'Italic')
F_RIB = font('Montserrat', 26, 'Bold')

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def grade(img):
    lum = (img @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    img = lum + (img - lum) * 0.88
    img = np.clip(img, 0, 1)
    img = img + 0.10 * (img - 0.5) * (1 - np.abs(2 * img - 1))
    sh = np.clip(1 - lum * 2.2, 0, 1); hi = np.clip((lum - 0.55) * 2.2, 0, 1)
    img = img + sh * np.array([-0.025, 0.010, 0.030], np.float32) + hi * np.array([0.035, 0.012, -0.030], np.float32)
    return np.clip(img * 1.02 - 0.015, 0, 1).astype(np.float32)

yy, xx = np.mgrid[0:PH, 0:W].astype(np.float32)
VIG = (1 - 0.42 * np.clip((((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - PH / 2) / (PH * 0.75)) ** 2) - 0.25, 0, 1.2)).astype(np.float32)[..., None]
rng = np.random.default_rng(7)
GRAIN = [cv2.resize(rng.standard_normal((PH // 2, W // 2)).astype(np.float32), (W, PH))[..., None] * 0.022 for _ in range(6)]

def load(name, crop=None):
    p = f'{ROOT}/color/{name}.png'
    if not os.path.exists(p): p = f'{ROOT}/img/{name}.jpg'
    im = Image.open(p).convert('RGB')
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    return np.asarray(im).astype(np.float32) / 255.0

def cover(a, zmax):
    h, w = a.shape[:2]; s = max(W / w, PH / h) * zmax
    return cv2.resize(a, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)

def kb(src, p, z0, z1, c0, c1):
    h, w = src.shape[:2]
    z = z0 + (z1 - z0) * p; cx = c0[0] + (c1[0] - c0[0]) * p; cy = c0[1] + (c1[1] - c0[1]) * p
    base = min(w / W, h / PH); rw, rh = min(W * base / z, w), min(PH * base / z, h)
    x0 = np.clip(cx * w - rw / 2, 0, w - rw); y0 = np.clip(cy * h - rh / 2, 0, h - rh)
    M = np.array([[W / rw, 0, -x0 * W / rw], [0, PH / rh, -y0 * PH / rh]], np.float32)
    return cv2.warpAffine(src, M, (W, PH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def text_layer(fn):
    im = Image.new('RGBA', (W, PH), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), im)
    return np.asarray(im).astype(np.float32) / 255.0

def comp(base, layer, alpha=1.0):
    if alpha <= 0: return base
    a = layer[..., 3:4] * alpha
    return base * (1 - a) + layer[..., :3] * a

def ribbon(name, sub=None):
    def fn(d, im):
        tw = d.textlength(name, font=F_RIB); bx = (W - tw) / 2; by = PH - 140 * S; pad = 22 * S
        d.rectangle((bx - pad, by - 10 * S, bx + tw + pad, by + 40 * S), fill=(150, 20, 22, 235))
        d.text((bx, by), name, font=F_RIB, fill=(255, 255, 255, 255))
        if sub:
            sw = d.textlength(sub, font=F_LABEL_S)
            d.rectangle((bx + tw / 2 - sw / 2 - 14 * S, by + 44 * S, bx + tw / 2 + sw / 2 + 14 * S, by + 86 * S), fill=(10, 10, 10, 190))
            d.text((bx + tw / 2 - sw / 2, by + 48 * S), sub, font=F_LABEL_S, fill=(240, 232, 215, 255))
    return text_layer(fn)

def label_layer(items):
    def fn(d, im):
        for text, x, y, f, al, fill in items:
            if al <= 0: continue
            tw = d.textlength(text, font=f)
            sh = Image.new('RGBA', (W, PH), (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((x - tw / 2 + 2, y + 3), text, font=f, fill=(0, 0, 0, int(200 * al)))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
            d.text((x - tw / 2, y), text, font=f, fill=tuple(fill[:3]) + (int(255 * al),))
    return text_layer(fn)

# ---------------- map (equirectangular world image, lon/lat in degrees)
WORLD = None
def world():
    global WORLD
    if WORLD is None:
        a = cv2.cvtColor(cv2.imread(f'{ROOT}/maps/world.jpg'), cv2.COLOR_BGR2RGB)
        WORLD = a
    return WORLD

def map_frame(sh, lt):
    src = world(); h, w = src.shape[:2]
    dur = sh['t1'] - sh['t0']; e = ease(lt / dur)
    c0, c1 = sh['cam0'], sh['cam1']          # [lon, lat, width_in_degrees]
    lon = c0[0] + (c1[0] - c0[0]) * e; lat = c0[1] + (c1[1] - c0[1]) * e
    wd = c0[2] * (c1[2] / c0[2]) ** e; hd = wd * PH / W
    ppd = w / 360.0
    x0 = (lon - wd / 2 + 180) * ppd; y0 = (90 - (lat + hd / 2)) * ppd
    sx = W / (wd * ppd)
    M = np.array([[sx, 0, -x0 * sx], [0, sx, -y0 * sx]], np.float32)
    img = cv2.warpAffine(src, M, (W, PH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255.0
    blur = cv2.GaussianBlur(img, (0, 0), 2.0); img = np.clip(img + (img - blur) * 0.5, 0, 1)
    lum = (img @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    img = grade((lum + (img - lum) * 0.75) * 0.80)
    img = img * ease(lt / sh.get('fade_in', 0.01))
    def P(lo, la): return ((lo - (lon - wd / 2)) / wd * W, ((lat + hd / 2) - la) / hd * PH)
    pxdeg = W / wd
    items = []
    for g in sh.get('glows', []):
        a = ease((lt - g.get('at', 0)) / 0.8)
        if a <= 0: continue
        x, y = P(g['lon'], g['lat']); r = g.get('r_deg', 3) * pxdeg * (0.6 + 0.4 * a)
        gg = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * (r * 0.55) ** 2)))[..., None]
        al = np.clip(gg * 1.4, 0, 0.62) * a * g.get('alpha', 0.95)
        img = img * (1 - al) + np.array(g.get('color', [0.85, 0.18, 0.12]), np.float32) * al
        if g.get('label'): items.append((g['label'], x, y - 18 * S, F_LABEL_S, a, (255, 250, 240)))
    for ln in sh.get('lines', []):
        pr = ease((lt - ln.get('at', 0)) / ln.get('dur', 0.6))
        if pr <= 0: continue
        xa, ya = P(*ln['from']); xb, yb = P(*ln['to'])
        cv2.line(img, (int(xa), int(ya)), (int(xa + (xb - xa) * pr), int(ya + (yb - ya) * pr)), tuple(ln.get('color', [1, .55, .45])), max(2, int(3 * S)), cv2.LINE_AA)
    dots = []
    for p in sh.get('pins', []):
        a = ease((lt - p.get('at', 0)) / 0.5)
        if a <= 0: continue
        x, y = P(p['lon'], p['lat'])
        if p.get('glow', True):
            r = 60 * S * (1 + 0.12 * math.sin(lt * 5)); gg = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * (r * 0.55) ** 2)))[..., None]
            al = np.clip(gg * 1.4, 0, 0.62) * a * 0.8
            img = img * (1 - al) + np.array(p.get('color', [1.0, 0.3, 0.15]), np.float32) * al
        items.append((p['name'], x, y - (80 if p.get('big', True) else 46) * S, F_LABEL if p.get('big', True) else F_LABEL_S, a, (255, 245, 230)))
        if p.get('sub'): items.append((p['sub'], x, y + 34 * S, F_LABEL_S, ease((lt - p.get('sub_at', p.get('at', 0) + 1)) / 0.6), (230, 205, 160)))
        dots.append((x, y, a))
    for t in sh.get('titles', []):
        items.append((t['text'], W * t.get('x', 0.5), PH * t.get('y', 0.05), F_CARD if t.get('size') == 'big' else F_LABEL_S, ease((lt - t.get('at', 0)) / 0.8), tuple(t.get('color', [235, 225, 205]))))
    img = comp(img, label_layer(items))
    for x, y, a in dots:
        cv2.circle(img, (int(x), int(y)), int(9 * S), (1.0, 0.95, 0.88), -1, cv2.LINE_AA)
        cv2.circle(img, (int(x), int(y)), int(9 * S), (0.5, 0.08, 0.06), max(2, int(3 * S)), cv2.LINE_AA)
    return img

# ---------------- shots
CACHE = {}
def prep(i, s):
    if i in CACHE: return CACHE[i]
    d = {}
    if s['type'] == 'photo':
        a = load(s['img'], s.get('crop'))
        z = s.get('z', [1.0, 1.06]); zmax = max(z) * 1.02
        if s.get('fit'):  # portrait: blurred background + framed print
            h0, w0 = a.shape[:2]
            bg = cover(a, 1.0); bh, bw = bg.shape[:2]
            bg = cv2.GaussianBlur(bg[(bh - PH) // 2:(bh - PH) // 2 + PH, (bw - W) // 2:(bw - W) // 2 + W], (0, 0), 30) * 0.45
            sc = PH * 0.96 / h0; fg = cv2.resize(a, (int(w0 * sc), int(h0 * sc)), interpolation=cv2.INTER_AREA)
            fh, fw = fg.shape[:2]; x0 = (W - fw) // 2; y0 = (PH - fh) // 2
            bg[y0:y0 + fh, x0:x0 + fw] = fg
            cv2.rectangle(bg, (x0 - 2, y0 - 2), (x0 + fw + 1, y0 + fh + 1), (0.85, 0.80, 0.70), 2)
            a = bg
        col = grade(cover(a, zmax))
        lum = col @ np.array([0.299, 0.587, 0.114], np.float32)
        d.update(col=col, bw=np.repeat(lum[..., None], 3, 2) * np.array([1.0, 0.985, 0.95], np.float32), z=z)
        if s.get('rib'): d['rib'] = ribbon(*s['rib'])
        if s.get('parallax'):
            m = np.zeros((PH, W), np.float32); m[int(PH * 0.62):] = 1
            d['fgmask'] = cv2.GaussianBlur(m, (0, 0), PH * 0.06)[..., None]
    elif s['type'] == 'card':
        def fn(dr, im):
            bw_ = dr.textlength(s['big'], font=F_CARD)
            dr.text(((W - bw_) / 2, PH / 2 - 150 * S), s['big'], font=F_CARD, fill=(242, 236, 222, 255))
            if s.get('cap'):
                cw = dr.textlength(s['cap'], font=F_CAP)
                dr.text(((W - cw) / 2, PH / 2 + 36 * S), s['cap'], font=F_CAP, fill=(200, 188, 160, 255))
            dr.rectangle((W / 2 - 160 * S, PH / 2 + 18 * S, W / 2 + 160 * S, PH / 2 + 20 * S), fill=(180, 150, 90, 255))
        d['layer'] = text_layer(fn)
    CACHE[i] = d
    return d

def render_photo(s, lt, d):
    p = lt / (s['t1'] - s['t0']); z0, z1 = d['z']; c = s.get('c', [[.5, .5], [.5, .5]])
    col = kb(d['col'], p, z0, z1, c[0], c[1])
    f = 1.0 if s.get('bw2c') is None else ease((lt - s['bw2c']) / 1.1)
    if f < 1: col = kb(d['bw'], p, z0, z1, c[0], c[1]) * (1 - f) + col * f
    if s.get('parallax'):
        c0 = (c[0][0] + .02, c[0][1]); c1 = (c[1][0] - .02, c[1][1])
        fg = kb(d['col'], p, z0, z1 + .06, c0, c1)
        if f < 1: fg = kb(d['bw'], p, z0, z1 + .06, c0, c1) * (1 - f) + fg * f
        col = col * (1 - d['fgmask']) + fg * d['fgmask']
    if 'rib' in d: col = comp(col, d['rib'], ease((lt - s.get('rib_at', 0.15)) / 0.35))
    return col

def render_card(s, lt, d):
    dur = s['t1'] - s['t0']
    a = ease((lt - 0.15) / 0.45) * (1 if s.get('hold') else 1 - ease((lt - (dur - 0.35)) / 0.3))
    return comp(np.zeros((PH, W, 3), np.float32), d['layer'], a)

SUBL = {}
def sub_layer(text):
    if text in SUBL: return SUBL[text]
    bh = max(H - TOP - PH, int(120 * S))
    im = Image.new('RGBA', (W, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lines, cur = [], ''
    for wd in text.split():
        tr = (cur + ' ' + wd).strip()
        if d.textlength(tr, font=F_SUB) > 1500 * S: lines.append(cur); cur = wd
        else: cur = tr
    lines.append(cur); lh = 42 * S; y = (bh - lh * len(lines)) / 2 - 2
    for ln in lines:
        if not LETTERBOX:  # no bar: add a soft shadow so text reads over the picture
            d.text(((W - d.textlength(ln, font=F_SUB)) / 2 + 2, y + 2), ln, font=F_SUB, fill=(0, 0, 0, 200))
        d.text(((W - d.textlength(ln, font=F_SUB)) / 2, y), ln, font=F_SUB, fill=(255, 255, 255, 255)); y += lh
    SUBL[text] = np.asarray(im).astype(np.float32) / 255.0
    return SUBL[text]

def frame(t):
    pic = np.zeros((PH, W, 3), np.float32)
    for i, s in enumerate(TL['shots']):
        if s['t0'] <= t < s['t1']:
            lt = t - s['t0']; d = prep(i, s)
            if s['type'] == 'photo': pic = render_photo(s, lt, d)
            elif s['type'] == 'card': pic = render_card(s, lt, d)
            elif s['type'] == 'map': pic = map_frame(s, lt)
            if s.get('fade_out'):
                a, b = s['fade_out']; pic = pic * (1 - ease((t - a) / (b - a)))
            break
    pic = pic * VIG + GRAIN[int(t * FPS) % len(GRAIN)] * (pic.mean() > 0.01)
    out = np.zeros((H, W, 3), np.float32); out[TOP:TOP + PH] = np.clip(pic, 0, 1)
    if TL.get('subtitles', True):
        for a, b, txt in TL.get('subs', []):
            if a <= t < b:
                L = sub_layer(txt); al = min(1.0, (t - a) / 0.12, (b - t) / 0.12)
                y0 = TOP + PH if LETTERBOX else H - L.shape[0] - int(30 * S)
                reg = out[y0:y0 + L.shape[0]]
                out[y0:y0 + L.shape[0]] = reg * (1 - L[..., 3:4] * al) + L[..., :3] * L[..., 3:4] * al
    return (out * 255 + 0.5).astype(np.uint8)

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'preview':
        os.makedirs(f'{ROOT}/work/prev', exist_ok=True)
        for t in [float(x) for x in sys.argv[3:]]:
            Image.fromarray(frame(t)).save(f'{ROOT}/work/prev/f_{t:06.2f}.jpg', quality=85)
        sys.exit()
    os.makedirs(f'{ROOT}/out', exist_ok=True)
    out = f'{ROOT}/out/video_noaudio.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0: print(f'{i}/{n}', flush=True)
    p.stdin.close(); p.wait(); print('done', out)
```

Requirements: `pip install --break-system-packages numpy opencv-python-headless pillow` if missing; ffmpeg must be installed (check with `which ffmpeg`).
