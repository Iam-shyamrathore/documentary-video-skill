"""Simple, fail-closed studio validator for History Studio. Never publishes."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path
from urllib.parse import urlparse

from hold_audit import holds

ROOT = Path(__file__).resolve().parents[1]


def require(cond, message):
    if not cond:
        raise ValueError(message)


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def file_hash(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=True).encode()).hexdigest()


def load(episode, name):
    p = (episode / name).resolve()
    require(p.is_relative_to(episode.resolve()), f'Path escapes episode: {name}')
    require(p.exists(), f'Missing file: {name}')
    return json.loads(p.read_text(encoding='utf-8'))


def read_pcm(path):
    with wave.open(str(path), 'rb') as w:
        require(w.getparams()[:3] == (1, 2, 48000), f'Audio must be 48kHz mono 16-bit PCM: {path.name}')
        return w.readframes(w.getnframes())


def domain(url):
    p = urlparse(url)
    require(p.scheme in ('http', 'https') and p.netloc, f'Bad source URL: {url}')
    parts = p.netloc.lower().split(':')[0].split('.')
    return '.'.join(parts[-2:]) if len(parts) >= 2 else parts[0]


# ---------------------------------------------------------------------------
# Stage 1: topic
# ---------------------------------------------------------------------------
def topic(data):
    for key in ('title', 'question', 'premise'):
        require(str(data.get(key, '')).strip(), f'Missing {key} in topic.json')
    sources = data.get('sources') or []
    valid = [s for s in sources if isinstance(s, dict) and str(s.get('url', '')).strip()]
    if valid:
        require(len({domain(s['url']) for s in valid}) >= 2, 'Supply sources from at least two independent domains')
    return data


# ---------------------------------------------------------------------------
# Stage 2: package
# ---------------------------------------------------------------------------
def package(plan, script_text, topic_sources=None):
    lines = [ln.strip() for ln in script_text.strip().splitlines() if ln.strip()]
    require(len(lines) >= 2, 'script.txt must have at least 2 spoken beats')
    require(plan.get('takes') == len(lines), f'package.json takes ({plan.get("takes")}) != script.txt lines ({len(lines)})')
    require(int(plan.get('chapters', 0)) >= 1, 'Set chapters >= 1 in package.json')

    low = [ln.lower() for ln in lines]
    pos = {}
    for key in ('opening', 'turn', 'payoff'):
        phrase = str(plan.get(key, '')).strip().lower()
        require(phrase, f'Missing {key} anchor in package.json')
        matches = [i for i, ln in enumerate(low) if phrase in ln]
        require(matches, f'Anchor "{key}" not found verbatim in script.txt')
        pos[key] = matches[-1] if key == 'payoff' else matches[0]
    require(pos['opening'] == 0, 'opening anchor must appear in line 1 of script.txt')
    require(pos['opening'] < pos['turn'] <= pos['payoff'], 'Anchors must appear in order: opening -> turn -> payoff')
    require(pos['payoff'] >= max(1, round(len(lines) * 0.65) - 1), 'payoff must land in the final third of the script')

    beats = plan.get('beats') or []
    require(len(beats) == len(lines), f'package.json beats ({len(beats)}) != script.txt lines ({len(lines)})')
    known_ids = {s['id'] for s in (topic_sources or []) if isinstance(s, dict) and s.get('id')}
    for idx, b in enumerate(beats, 1):
        require(str(b.get('visual', '')).strip() and str(b.get('motion', '')).strip(),
                f'Beat {idx} requires non-empty visual and motion descriptions')
        if known_ids:
            refs = b.get('sources') or []
            require(refs and all(r in known_ids for r in refs), f'Beat {idx} must cite known source IDs from topic.json')

    max_sec = int(plan.get('max_seconds', 900))
    est_words = len(words(script_text))
    require(est_words / 2.4 <= max_sec, f'Estimated narration (~{est_words/2.4:.0f}s) exceeds {max_sec}s limit')
    return lines


def prepare_lines(episode, jordan=False):
    top = topic(load(episode, 'topic.json'))
    valid_sources = [s for s in top.get('sources', []) if str(s.get('url', '')).strip()]
    require(len(valid_sources) >= 2 and len({domain(s['url']) for s in valid_sources}) >= 2,
            'Add at least 2 independent verified source URLs in topic.json before packaging')
    plan = load(episode, 'package.json')
    script_rel = plan.get('script', 'script.txt')
    script_text = (episode / script_rel).read_text(encoding='utf-8')
    lines = package(plan, script_text, valid_sources)

    lines_dir = episode / 'production/lines'
    lines_dir.mkdir(parents=True, exist_ok=True)
    for idx, line in enumerate(lines, 1):
        (lines_dir / f'{idx:03d}.txt').write_text(line + '\n', encoding='utf-8')

    if jordan:
        fp = digest([top, plan, script_text])
        comm_path = episode / 'commission.json'
        comm = json.loads(comm_path.read_text(encoding='utf-8')) if comm_path.exists() else {}
        if comm.get('package_sha256') and comm['package_sha256'] != fp:
            # Fail only if paid takes already exist; otherwise allow explicit rebind
            existing = list((episode / 'production/jordan').glob('*.wav'))
            require(not existing, 'Stale commission.json: paid takes exist for a previous script version')
        comm_path.write_text(json.dumps({
            'package_sha256': fp,
            'model': comm.get('model', 'flux-jordan-en'),
            'max_characters': sum(len(x) for x in lines),
        }, indent=2) + '\n', encoding='utf-8')
        print(f'Bound commission.json ({len(lines)} lines, {sum(len(x) for x in lines)} chars)')
    else:
        print(f'Prepared {len(lines)} local line files in production/lines/')
    return lines


# ---------------------------------------------------------------------------
# Stage 3: voice receipts & production
# ---------------------------------------------------------------------------
def take_fingerprint(script_path, audio_path, model):
    ep = script_path.resolve().parents[2]
    top = load(ep, 'topic.json')
    plan = load(ep, 'package.json')
    script_text = (ep / plan.get('script', 'script.txt')).read_text(encoding='utf-8')
    return digest([digest([top, plan, script_text]), model, script_path.read_text(encoding='utf-8').strip(), file_hash(audio_path)])


def check_take(script_path, audio_path, model):
    ep = script_path.resolve().parents[2]
    comm = load(ep, 'commission.json')
    top = load(ep, 'topic.json')
    plan = load(ep, 'package.json')
    script_text = (ep / plan.get('script', 'script.txt')).read_text(encoding='utf-8')
    fp = digest([top, plan, script_text])
    require(comm.get('package_sha256') == fp, 'Run `gate.py <episode> package --prepare-jordan` to bind current script in commission.json')
    require(comm.get('model') == model, f'Voice model mismatch: {model} != {comm.get("model")}')
    require(not audio_path.with_suffix('.request').exists(), f'Pending .request receipt exists for {audio_path.name}; reconcile before retrying')


def verify_takes(aligned_pcm, originals):
    cursor = 0
    for name, raw in originals:
        idx = aligned_pcm.find(raw, cursor)
        require(idx != -1, f'Voice take modified or missing from aligned master: {name}')
        gap = aligned_pcm[cursor:idx]
        require(all(b == 0 for b in gap), f'Non-silent audio inserted before {name}')
        cursor = idx + len(raw)
    require(all(b == 0 for b in aligned_pcm[cursor:]), 'Non-silent trailing audio after final take')


# ---------------------------------------------------------------------------
# Stage 4: caption, timeline, and media inspect
# ---------------------------------------------------------------------------
def scan_shots(shots, total_frames, takes=None):
    cursor = 0
    seen = set()
    for row in shots:
        require(isinstance(row, list) and len(row) == 4, f'Invalid shot row: {row}')
        beat, _, start_f, len_f = row
        require(start_f == cursor, f'Shot continuity gap/overlap at frame {start_f} (expected {cursor})')
        require(len_f > 0, f'Zero-length shot at beat {beat}')
        seen.add(beat)
        cursor += len_f
    require(cursor == total_frames, f'shots.json frames ({cursor}) != video frames ({total_frames})')
    if takes is not None:
        missing = [i for i in range(1, takes + 1) if i not in seen]
        require(not missing, f'Missing beats in shots.json: {missing}')


def _parse_ts(ts):
    hh, mm, rest = ts.split(':')
    ss, ms = rest.split(',')
    return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000.0


def check_captions(srt_text, duration):
    blocks = [b.strip().splitlines() for b in re.split(r'\r?\n\s*\r?\n', srt_text.strip()) if b.strip()]
    prev_end = 0.0
    for b in blocks:
        require(len(b) in (3, 4), f'Captions must be 1-2 text lines per cue: {b[0]}')
        a, z = [_parse_ts(x.strip()) for x in b[1].split('-->')]
        require(prev_end - 0.002 <= a < z <= duration + 0.05, f'Invalid caption timing at cue {b[0]}')
        prev_end = z
    return len(blocks)


def inspect(movie_path, script_text, srt_text, shots=None, takes=None, max_seconds=900):
    require(movie_path.exists(), f'Missing video: {movie_path}')
    probe = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-of', 'json', '-show_format', '-show_streams', str(movie_path),
    ]))
    dur = float(probe['format']['duration'])
    require(0 < dur <= max_seconds, f'Duration {dur:.2f}s exceeds {max_seconds}s')
    v_streams = [s for s in probe['streams'] if s['codec_type'] == 'video']
    a_streams = [s for s in probe['streams'] if s['codec_type'] == 'audio']
    s_streams = [s for s in probe['streams'] if s['codec_type'] == 'subtitle']
    require(v_streams and v_streams[0]['codec_name'] == 'h264', 'Video must be H.264')
    require((v_streams[0]['width'], v_streams[0]['height']) in ((1280, 720), (1920, 1080)), 'Video must be 1280x720 or 1920x1080')
    require(a_streams and a_streams[0]['codec_name'] == 'aac', 'Primary audio stream must be AAC')
    require(s_streams and s_streams[0]['codec_name'] == 'mov_text', 'Subtitle stream must be mov_text')

    cue_count = check_captions(srt_text, dur)
    cue_lines = [ln for b in re.split(r'\r?\n\s*\r?\n', srt_text.strip()) if b.strip() for ln in b.splitlines()[2:]]
    require(words(' '.join(cue_lines)) == words(script_text), 'English.srt words do not match script.txt')

    if shots is not None:
        num, den = [int(x) for x in v_streams[0]['r_frame_rate'].split('/')]
        total_f = round(dur * (num / den))
        scan_shots(shots, total_f, takes)

    audit = subprocess.run([
        'ffmpeg', '-v', 'info', '-i', str(movie_path),
        '-vf', 'blackdetect=d=0.25:pix_th=0.08', '-af', 'ebur128=peak=true', '-f', 'null', '-',
    ], capture_output=True, text=True, check=True)
    require('black_start:' not in audit.stderr, 'Detected black frame interval >= 0.25s')
    peaks = re.findall(r'Peak:\s*([-\d.]+)\s*dBFS', audit.stderr)
    require(peaks and float(peaks[-1]) <= -1.0, f'Audio true peak exceeds -1.0 dBFS: {peaks}')

    hold_report = holds(movie_path)
    require(not any(a < 1.0 for a, _ in hold_report['intervals']), 'Opening second of video is static/frozen')
    return {
        'duration': round(dur, 2),
        'captions': cue_count,
        'peak_dbfs': float(peaks[-1]),
        'holds': hold_report['count'],
        'longest_hold': hold_report['longest'],
        'sha256': file_hash(movie_path),
    }


def run(episode, stage, movie_override=None):
    episode = episode.resolve()
    if stage == 'topic':
        data = topic(load(episode, 'topic.json'))
        print(f'Topic OK: {data["title"]}')
        return data

    top = topic(load(episode, 'topic.json'))
    valid_sources = [s for s in top.get('sources', []) if str(s.get('url', '')).strip()]
    plan = load(episode, 'package.json')
    script_text = (episode / plan.get('script', 'script.txt')).read_text(encoding='utf-8')
    package(plan, script_text, valid_sources)
    if stage == 'package':
        print(f'Package OK: {plan["takes"]} beats, {len(words(script_text))} words')
        return plan

    if stage == 'production':
        comm = load(episode, 'commission.json')
        fp = digest([top, plan, script_text])
        require(comm.get('package_sha256') == fp, 'Run `gate.py <episode> package --prepare-jordan` first')
        jdir = episode / 'production/jordan'
        for idx in range(1, plan['takes'] + 1):
            wav = jdir / f'{idx:03d}.wav'
            ver = wav.with_suffix('.verified')
            txt = episode / f'production/lines/{idx:03d}.txt'
            require(wav.exists() and ver.exists(), f'Missing verified voice take {idx:03d}')
            require(ver.read_text().strip() == take_fingerprint(txt, wav, comm['model']), f'Receipt mismatch on take {idx:03d}')
        print(f'Production OK: {plan["takes"]} verified voice takes')
        return comm

    if stage in ('preview', 'review'):
        movie = (episode / movie_override) if movie_override else (episode / plan['movie'])
        base = movie.parent
        srt = (base / 'English.srt').read_text(encoding='utf-8')
        shots_path = base / 'shots.json'
        shots = json.loads(shots_path.read_text(encoding='utf-8')) if shots_path.exists() else None
        if stage == 'review':
            # Full release-candidate check verifies Credits + verbatim PCM alignment if production/jordan exists
            jdir = episode / 'production/jordan'
            if jdir.exists() and any(jdir.glob('*.wav')):
                takes = [(p.name, read_pcm(p)) for p in sorted(jdir.glob('*.wav'))]
                aligned = base / 'Jordan-aligned.wav'
                require(aligned.exists(), 'Missing Jordan-aligned.wav')
                verify_takes(read_pcm(aligned), takes)
            if (episode / 'assets.json').exists():
                for item in load(episode, 'assets.json').get('assets', []):
                    if item.get('file') and item.get('sha256'):
                        p = (episode / item['file']).resolve()
                        require(p.is_relative_to(episode) and file_hash(p) == item['sha256'], f'Asset hash mismatch: {item["file"]}')
        report = inspect(movie, script_text, srt, shots=shots, takes=plan['takes'], max_seconds=int(plan.get('max_seconds', 900)))
        (base / 'gate-report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        print(f'{stage.title()} OK: {report["duration"]}s, peak={report["peak_dbfs"]} dBFS, holds={report["holds"]}')
        return report

    raise ValueError(f'Unknown stage: {stage}')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('episode', type=Path)
    p.add_argument('stage', choices=['topic', 'package', 'production', 'preview', 'review'])
    p.add_argument('--prepare-lines', action='store_true')
    p.add_argument('--prepare-jordan', action='store_true')
    p.add_argument('--movie', type=str, default=None, help='Relative path to MP4 for preview/review check')
    args = p.parse_args()
    if args.stage == 'package' and (args.prepare_lines or args.prepare_jordan):
        prepare_lines(args.episode.resolve(), jordan=args.prepare_jordan)
    else:
        run(args.episode, args.stage, movie_override=args.movie)


if __name__ == '__main__':
    main()
