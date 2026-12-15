"""Batteries-included documentary animation, audio timing, mix, and MP4 encode helpers."""
import json
import math
import re
import subprocess
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / 'fonts'

# Cohesive unslop editorial color tokens
INK = '#0A1921'
CREAM = '#FFF3DF'
MUTED = '#88ABA7'
HAIR = '#254554'
GOLD = '#FFC854'
TEAL = '#2E9E8F'
RUST = '#D9533D'
PAPER = '#F6EFE0'
PAPER_INK = '#0D222D'
PAPER_RULE = '#DFD5BF'


# ---------------------------------------------------------------------------
# Motion & easing
# ---------------------------------------------------------------------------
def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def lerp(a: float, b: float, k: float) -> float:
    return a + (b - a) * k


def ease(t: float, a: float, b: float) -> float:
    if b <= a:
        return 1.0 if t >= b else 0.0
    q = clamp((t - a) / (b - a))
    return q * q * (3.0 - 2.0 * q)


def ease_out(t: float, a: float, b: float) -> float:
    q = clamp((t - a) / max(1e-6, b - a))
    return 1.0 - (1.0 - q) ** 3


def overshoot(t: float, a: float, b: float) -> float:
    q = clamp((t - a) / max(1e-6, b - a))
    if q <= 0.0 or q >= 1.0:
        return q
    c1 = 1.70158
    return 1.0 + (c1 + 1.0) * (q - 1.0) ** 3 + c1 * (q - 1.0) ** 2


# ---------------------------------------------------------------------------
# Typography & canvases
# ---------------------------------------------------------------------------
@lru_cache(None)
def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    """Load Montserrat, Barlow, Cinzel, or CormorantGaramond from fonts/."""
    path = FONTS / f'{name}.ttf'
    return ImageFont.truetype(str(path), size)


@lru_cache(4)
def _backdrop(w: int, h: int, warm_paper: bool) -> Image.Image:
    pad_w, pad_h = w + 80, h + 40
    y, x = np.mgrid[:pad_h, :pad_w]
    rng = np.random.default_rng(77 if warm_paper else 42)
    noise = rng.normal(0, 2.0, (pad_h, pad_w))
    vig = np.clip(1.04 - 0.20 * ((x - pad_w / 2) / (pad_w / 2)) ** 2 - 0.18 * ((y - pad_h / 2) / (pad_h / 2)) ** 2, 0.56, 1.0)
    if warm_paper:
        base = np.array([246.0, 239.0, 224.0])[None, None, :] * vig[:, :, None]
    else:
        glow = 1.0 + 0.34 * np.exp(-((x - pad_w * 0.42) / (w * 0.45)) ** 2 - ((y - pad_h * 0.44) / (h * 0.55)) ** 2)
        base = np.array([10.0, 25.0, 33.0])[None, None, :] * glow[:, :, None] * vig[:, :, None]
    return Image.fromarray(np.clip(base + noise[:, :, None], 0, 255).astype('uint8'))


def canvas(t: float, w: int = 1280, h: int = 720, warm_paper: bool = False) -> Image.Image:
    """Living subtle-drift textured documentary backdrop."""
    src = _backdrop(w, h, warm_paper)
    dx = round(34 * math.sin(t * 0.25))
    dy = round(14 * math.cos(t * 0.19))
    return src.crop((40 + dx, 20 + dy, 40 + dx + w, 20 + dy + h)).copy()


def shadow_text(draw: ImageDraw.ImageDraw, xy, text: str, fnt: ImageFont.FreeTypeFont,
                fill=CREAM, anchor='la', shadow='#071319'):
    x, y = xy
    draw.text((x + 2, y + 2), text, font=fnt, fill=shadow, anchor=anchor)
    draw.text((x, y), text, font=fnt, fill=fill, anchor=anchor)


# ---------------------------------------------------------------------------
# Audio timing, offline scratch synthesis, SRT & MP4 encode
# ---------------------------------------------------------------------------
def say_scratch(text: str, wav_path: Path, rate: int = 48000, voice: str = 'Daniel', wpm: int = 165) -> bytes:
    """Generate free offline preview WAV using macOS `say` (never hits Deepgram)."""
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    if not wav_path.exists():
        aiff = wav_path.with_suffix('.aiff')
        subprocess.run(['say', '-v', voice, '-r', str(wpm), '-o', str(aiff), text], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(aiff), '-ac', '1', '-ar', str(rate), '-sample_fmt', 's16', str(wav_path)], check=True)
    with wave.open(str(wav_path), 'rb') as w:
        return w.readframes(w.getnframes())


def save_wav(path: Path, pcm_bytes: bytes, rate: int = 48000):
    with wave.open(str(path), 'wb') as w:
        w.setparams((1, 2, rate, 0, 'NONE', ''))
        w.writeframes(pcm_bytes)


def find_sentence_starts(raw_pcm: bytes, sentences, rate: int = 48000):
    if len(sentences) <= 1:
        return [0.0]
    samples = np.frombuffer(raw_pcm, dtype='<i2').astype(np.float32)
    dur = len(samples) / rate
    win, step = int(rate * 0.02), int(rate * 0.01)
    env = np.array([np.sqrt(np.mean(samples[k : k + win] ** 2)) for k in range(0, max(1, len(samples) - win), step)])
    weights = [max(1, len(s)) for s in sentences]
    total_w = sum(weights)
    starts, cum = [0.0], 0
    for w in weights[:-1]:
        cum += w
        target = dur * (cum / total_w)
        lo = max(int((starts[-1] + 0.32) / 0.01), int((target - 1.2) / 0.01))
        hi = min(len(env) - 10, int((target + 1.2) / 0.01))
        if hi > lo:
            starts.append(round((lo + int(np.argmin(env[lo:hi]))) * 0.01, 3))
        else:
            starts.append(round(max(starts[-1] + 0.25, target), 3))
    return starts


def _srt_ts(sec: float) -> str:
    ms = round(sec * 1000)
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


def _wrap_two(text: str, max_len: int = 42):
    if len(text) <= max_len:
        return [text]
    spaces = [i for i, ch in enumerate(text) if ch == ' ']
    if not spaces:
        return [text]
    mid = min(spaces, key=lambda i: abs(i - len(text) / 2))
    return [text[:mid].strip(), text[mid + 1 :].strip()]


def build_srt(lines, takes_pcm, lead_sec: float = 0.6, gap_sec: float = 0.3, tail_sec: float = 4.0, rate: int = 48000, fps: int = 30):
    """Align PCM takes sequentially, returning (aligned_pcm, clock, srt_text, shots)."""
    pcm = bytearray(bytes(2 * round(rate * lead_sec)))
    clock, cues = [], []
    for idx, (raw, text) in enumerate(zip(takes_pcm, lines), 1):
        t0 = len(pcm) / (2 * rate)
        pcm.extend(raw)
        length = len(raw) / (2 * rate)
        pcm.extend(bytes(2 * round(rate * gap_sec)))
        t1 = len(pcm) / (2 * rate)
        sents = re.split(r'(?<=[.?!]) +', text.strip())
        starts = find_sentence_starts(raw, sents, rate=rate)
        clock.append({'id': idx, 'start': round(t0, 4), 'speech_end': round(t0 + length, 4), 'end': round(t1, 4), 'marks': starts})
        for j, sent in enumerate(sents):
            s0 = t0 + starts[j]
            s1 = t0 + (starts[j + 1] if j + 1 < len(starts) else length)
            for wrapped_line in [_wrap_two(sent)] if len(sent) <= 70 else _split_long(sent):
                if isinstance(wrapped_line, tuple):
                    cues.append(f'{len(cues) + 1}\n{_srt_ts(s0 + (s1 - s0) * wrapped_line[0])} --> {_srt_ts(s0 + (s1 - s0) * wrapped_line[1])}\n' + '\n'.join(_wrap_two(wrapped_line[2])))
                else:
                    cues.append(f'{len(cues) + 1}\n{_srt_ts(s0)} --> {_srt_ts(s1)}\n' + '\n'.join(wrapped_line))
                    break
    total_f = math.ceil((len(pcm) / (2 * rate) + tail_sec) * fps)
    total_samples = round(total_f * rate / fps)
    pcm.extend(bytes(max(0, 2 * total_samples - len(pcm))))
    shots, cur_f = [], 0
    for idx, item in enumerate(clock):
        end_f = total_f if idx == len(clock) - 1 else round(item['end'] * fps)
        len_f = max(1, end_f - cur_f)
        shots.append([item['id'], f'Beat {item["id"]}', cur_f, len_f])
        cur_f += len_f
    return bytes(pcm), clock, '\n\n'.join(cues) + '\n', shots


def _split_long(text: str):
    words = text.split()
    chunks, cur = [], []
    for w in words:
        if cur and len(' '.join(cur + [w])) > 66:
            chunks.append(' '.join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        chunks.append(' '.join(cur))
    tot = max(1, sum(len(c) for c in chunks))
    out, acc = [], 0
    for ch in chunks:
        out.append((acc / tot, (acc + len(ch)) / tot, ch))
        acc += len(ch)
    return out


def encode_mp4(frames, mix_wav: Path, solo_wav: Path, srt_path: Path, out_mp4: Path,
               chapters_path: Path = None, w: int = 1280, h: int = 720, fps: int = 30):
    """Pipe raw RGB24 PIL/NumPy frames into H.264 MP4 with AAC + ALAC + mov_text subtitles."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        'ffmpeg', '-v', 'error', '-y',
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-',
        '-i', str(mix_wav), '-i', str(solo_wav), '-i', str(srt_path),
    ]
    if chapters_path and chapters_path.exists():
        cmd.extend(['-i', str(chapters_path), '-map_chapters', '4'])
    cmd.extend([
        '-map', '0:v:0', '-map', '1:a:0', '-map', '2:a:0', '-map', '3:s:0',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'veryfast',
        '-c:a:0', 'aac', '-b:a:0', '192k', '-disposition:a:0', 'default',
        '-c:a:1', 'alac', '-disposition:a:1', '0',
        '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', 'default',
        '-movflags', '+faststart', str(out_mp4),
    ])
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for img in frames:
            arr = img if isinstance(img, bytes) else (img.tobytes() if hasattr(img, 'tobytes') else bytes(img))
            proc.stdin.write(arr)
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f'ffmpeg encode failed for {out_mp4}')
