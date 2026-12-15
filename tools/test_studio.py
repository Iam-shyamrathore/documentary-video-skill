"""End-to-end offline studio test covering topic -> package -> voice -> preview/review -> deliver."""
import json
import math
import struct
import wave

import numpy as np
import pytest

import gate
import studio
from deliver import deliver
from voice import narrate


def tone(freq_hz: float, sec: float = 1.0) -> bytes:
    n = round(48000 * sec)
    samples = b''.join(struct.pack('<h', int(4000 * math.sin(2 * math.pi * i * freq_hz / 48000))) for i in range(n))
    import io
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        w.setparams((1, 2, 48000, 0, 'NONE', ''))
        w.writeframes(samples)
    return buf.getvalue()


def test_full_offline_pipeline(tmp_path):
    ep = (tmp_path / 'ep').resolve()
    ep.mkdir()

    topic_doc = {
        'title': 'Why Two Towns Built One Bridge',
        'question': 'Who paid for the steel?',
        'premise': 'Track the tollbooth ledger from day one.',
        'sources': [
            {'id': 'A', 'kind': 'primary', 'url': 'https://archives.state.oh.us/bridge', 'claim': 'Original ledger'},
            {'id': 'B', 'kind': 'independent', 'url': 'https://news.localpaper.org/opening', 'claim': 'Opening crowd'},
        ],
    }
    (ep / 'topic.json').write_text(json.dumps(topic_doc), encoding='utf-8')
    (ep / 'brief.md').write_text('# Bridge\nNotes.\n', encoding='utf-8')
    gate.run(ep, 'topic')

    lines = [
        'One brass plate sat on the bridge.',
        'Nobody expected the toll to flip.',
        'Then the ledger revealed the buyer.',
    ]
    (ep / 'script.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    plan = {
        'script': 'script.txt',
        'movie': 'production/final/Episode.mp4',
        'takes': 3,
        'chapters': 1,
        'opening': 'One brass plate sat on the bridge.',
        'turn': 'Nobody expected the toll',
        'payoff': 'ledger revealed the buyer.',
        'beats': [
            {'sources': ['A'], 'visual': 'brass plate closeup', 'motion': 'glide left'},
            {'sources': ['B'], 'visual': 'toll coin bar', 'motion': 'counter ticks up'},
            {'sources': ['A', 'B'], 'visual': 'split ledger paper', 'motion': 'stamp settles'},
        ],
    }
    (ep / 'package.json').write_text(json.dumps(plan), encoding='utf-8')
    gate.run(ep, 'package')
    gate.prepare_lines(ep, jordan=True)

    jdir = ep / 'production/jordan'
    takes_pcm = []
    for idx in range(1, 4):
        out_wav = jdir / f'{idx:03d}.wav'
        narrate(ep / f'production/lines/{idx:03d}.txt', out_wav, generate=True, send=lambda *_, k=idx: tone(300 * k, 1.0))
        takes_pcm.append(gate.read_pcm(out_wav))
    gate.run(ep, 'production')

    final_dir = ep / 'production/final'
    final_dir.mkdir(parents=True)
    aligned, clock, srt_text, shots = studio.build_srt(lines, takes_pcm, lead_sec=0.4, gap_sec=0.2, tail_sec=0.4)
    solo_wav = final_dir / 'Jordan-aligned.wav'
    mix_wav = final_dir / 'Mix.wav'
    studio.save_wav(solo_wav, aligned)
    studio.save_wav(mix_wav, aligned)
    (final_dir / 'English.srt').write_text(srt_text, encoding='utf-8')
    (final_dir / 'shots.json').write_text(json.dumps(shots), encoding='utf-8')
    (final_dir / 'Credits.md').write_text('Sources: Ohio Archive & Local Paper.\n', encoding='utf-8')

    total_frames = sum(s[3] for s in shots)
    frames = []
    for f in range(total_frames):
        im = studio.canvas(f / 30.0)
        # Ensure strong continuous motion so no frozen hold is flagged
        arr = np.asarray(im, dtype=np.uint8).copy()
        bar_x = (f * 18) % 1080
        arr[260:460, bar_x : bar_x + 180] = [255, 200, 84]
        frames.append(arr)

    out_mp4 = ep / plan['movie']
    studio.encode_mp4(frames, mix_wav, solo_wav, final_dir / 'English.srt', out_mp4)
    report = gate.run(ep, 'review')
    assert report['holds'] == 0
    assert report['peak_dbfs'] <= -1.0

    deliver(ep)
    assert (ep / 'delivery/Video.mp4').exists()
    assert (ep / 'delivery/sha256.txt').exists()
