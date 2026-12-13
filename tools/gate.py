"""Fail closed on incomplete story packages or technical defects. Never publishes."""
import argparse
import datetime
import hashlib
import json
import math
import re
import subprocess
import wave
from fractions import Fraction
from pathlib import Path
from urllib.parse import urlsplit

from hold_audit import holds
from outliers import rank

ROOT = Path(__file__).resolve().parents[1]
STAGES = ('topic', 'package', 'production', 'review', 'release', 'results')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def clean(value):
    require(isinstance(value, str) and value.strip(), 'Missing text')
    require(not re.search(r'\b(todo|tbd|placeholder|fixme)\b', value, re.I), 'Unresolved template field')
    return ' '.join(value.casefold().split())


def local(folder, relative):
    path = (folder / relative).resolve()
    require(not Path(relative).is_absolute() and path.is_relative_to(folder)
            and path.is_file() and path.stat().st_size, f'Missing or external evidence: {relative}')
    return path


def load(folder, name):
    return json.loads(local(folder, name).read_text(encoding='utf-8'))


def digest(value):
    data = json.dumps(value, sort_keys=True, allow_nan=False).encode()
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def number(value, positive=False):
    require(type(value) in (float, int) and math.isfinite(value) and value >= 0
            and (not positive or value > 0), 'Missing or invalid financial/analytics figure')
    return value


def idea(card):
    require(card['lane'] in ('products', 'retail', 'services'), 'Outside everyday business lanes')
    clean(card['title'])
    clean(card['object'])
    clean(card.get('question') or card.get('viewer_stake'))
    require(not re.search(r'\b(sports?|athletes?|nba|nfl|nhl|mlb|fifa|soccer|basketball|football|tennis|baseball)\b',
                          card['title']+' '+card['object'], re.I), 'Sports are outside the channel brief')


def topic(card):
    idea(card)
    for field in ('payment', 'viewer_stake', 'demonstration', 'countercase', 'advertiser_fit', 'limitations'):
        clean(card[field])
    sources = card['sources']
    require(len({clean(s['id']) for s in sources}) == len(sources), 'Duplicate evidence IDs')
    for source in sources:
        clean(source['claim'])
        clean(source['locator'])
        require(source['url'].startswith('https://') and urlsplit(source['url']).hostname, 'Source URL')
    require({'primary', 'independent'} <= {s['kind'] for s in sources}
            and len({urlsplit(s['url']).hostname for s in sources}) >= 2, 'Primary and independent evidence needed')
    folder = (ROOT / card['snapshot']).resolve()
    require(folder.is_relative_to(ROOT/'research') and not Path(card['snapshot']).is_absolute(), 'Use a local research snapshot')
    # Recalculate from observations; never trust a multiple supplied by the writer.
    selected = set(card['comparisons'])
    rows = [r for p in sorted(folder.glob('*.psv')) for r in rank(p)[1]
            if r['url'].split('=')[-1] in selected]
    require(len(selected) >= 3 and {r['url'].split('=')[-1] for r in rows} == selected
            and len({r['channel'] for r in rows}) >= 2, 'Need three ranked videos across two channels')
    require(sum(r['multiple'] > 1 for r in rows) >= 2 and any(r['multiple'] < 1 for r in rows),
            'Include two above-baseline examples and a weak comparison')
    cost = card['cost']
    total = number(cost['cash_usd']) + number(cost['hours'], True)*number(cost['hourly_usd'], True)
    views = number(cost['test_views'], True)
    scenarios = sorted({number(x) for x in cost['rpm_scenarios']})
    require(len(scenarios) >= 3 and scenarios[0] == 0, 'Model zero income and two monetized cases')
    print(f'Illustrative cost ${total:.2f}, break-even RPM ${1000*total/views:.2f} at {views:,} views')
    for rpm in scenarios:
        print(f'  ${rpm:g} RPM: ${rpm*1000:,.0f}/million, ${views*rpm/1000-total:,.2f} after costs at test views')
    return digest([card, rows])


def editorial(episode, stage):
    card = load(episode, 'topic.json')
    if stage == 'topic':
        idea(card)
        print('Ready to investigate. No source confirmation required at this stage.')
        return
    topic_id = topic(card)
    print('Topic evidence present, not a revenue prediction:', topic_id)
    plan = load(episode, 'package.json')
    plan.setdefault('sources', card['sources'])
    script = local(episode, plan['script']).read_text()
    package(plan, script)
    require(card['title'] == plan['variants'][0]['title'], 'Primary title differs from pitch')
    require(plan['sources'] == card['sources'], 'Use the verified topic source list')
    source_ids = {s['id'] for s in card['sources']}
    lines = [s.strip() for s in script.splitlines() if s.strip()]
    require(type(plan['takes']) is int and type(plan['chapters']) is int
            and len(lines) == plan['takes'] == len(plan['beats']) and plan['chapters'] > 0,
            'Every spoken line needs a beat and a take')
    require(all(len(text) <= 1800 for text in lines), 'Split long takes before approval')
    used = set()
    for beat in plan['beats']:
        ids = set(beat['sources'])
        require(ids and ids <= source_ids, 'Missing or unrecognized beat evidence')
        used.update(ids)
        for key in ('visual', 'change', 'consequence'):
            clean(beat[key])
    require({'primary','independent'} <= {s['kind'] for s in card['sources'] if s['id'] in used},
            'Script must use both evidence types')
    require(len({clean(b['change']) for b in plan['beats']}) == len(lines), 'Repeated shot instructions')
    clean(plan['original_work'])
    clean(plan['sponsor_conflict'])
    fingerprint = digest([topic_id, plan, script])
    print(f'{len(lines)} takes, {sum(map(len, lines))} characters, {len(script.split())} words')
    print('Package ready for editorial decision:', fingerprint)
    if stage == 'package':
        return
    signoff = load(episode, 'commission.json')
    require(signoff['package_sha256'] == fingerprint and signoff['decision'] == 'approved',
            'Stale or missing production authorization')
    clean(signoff['reviewer'])
    local(episode, signoff['evidence'])
    require(signoff['model'] == 'flux-jordan-en' and type(signoff['max_characters']) is int
            and sum(map(len, lines)) <= signoff['max_characters'], 'Narration exceeds authorized scope')
    for i, text in enumerate(lines, 1):
        require(len(text) <= 1800 and local(episode, f'production/lines/{i:03}.txt').read_text().strip() == text,
                f'Voice line {i} differs from script or is too long')
    print('Production scope checked; no requests submitted.')
    return plan, fingerprint


def check_take(script, output, model):
    episode = script.resolve().parents[2]
    plan, _ = editorial(episode, 'production')
    names = {f'{i:03}.txt' for i in range(1, plan['takes']+1)}
    require(model == 'flux-jordan-en' and script.name in names
            and script.resolve() == episode/'production/lines'/script.name
            and output.resolve() == episode/'production/jordan'/script.with_suffix('.wav').name,
            'Only authorized line and corresponding output allowed')


def prepare_lines(episode):
    editorial(episode, 'package')
    plan = load(episode, 'package.json')
    lines = [line.strip() for line in local(episode, plan['script']).read_text().splitlines() if line.strip()]
    folder = episode/'production/lines'
    require(folder.resolve().is_relative_to(episode), 'Line directory must be inside episode')
    folder.mkdir(parents=True, exist_ok=True)
    for index, line in enumerate(lines, 1):
        path = folder/f'{index:03}.txt'
        if path.exists():
            require(path.read_text().strip() == line, f'Existing line differs; inspect {path}')
        else:
            with path.open('x',encoding='utf-8') as file:
                file.write(line+'\n')
    print('Local text only. No recording requested.')


def take_fingerprint(script, audio, model):
    return digest([model, script.read_text().strip(), file_hash(audio)])


def assets(episode, plan, clear):
    ledger = load(episode, 'assets.json')
    shots = load(episode, 'production/natural/shots.json')
    require(len(ledger) == len(shots) > 0, 'Each shot needs a ledger entry')
    require({s[0] for s in shots if 1 <= s[0] <= plan['takes']} == set(range(1,plan['takes']+1)),
            'Missing narrative beat in picture')
    evidence = []
    for row, shot in zip(ledger, shots):
        require(row['shot'] == shot, 'Stale shot ledger')
        require(row['assets'], 'Missing shot assets')
        for item in row['assets']:
            clean(item['origin'])
            require(file_hash(local(episode, item['file'])) == item['sha256'], 'Asset changed')
            require(item['kind'] in ('original','illustration','archive'), 'Unknown asset kind')
            if item['kind'] == 'illustration':
                clean(item['disclosure'])
            require(item['rights'] in ('pending','cleared'), 'Unknown rights status')
            if item['rights'] == 'cleared':
                evidence.append(file_hash(local(episode, item['proof'])))
            elif clear:
                raise ValueError('Uncleared asset')
    return digest([ledger, evidence, file_hash(local(episode,'production/natural/Credits.md'))])


def results(data, key):
    require(key == data['sha256'], 'Metrics belong to another cut')
    require(re.fullmatch(r'[\w-]{11}',data['video_id'],re.ASCII), 'Invalid video ID')
    published = datetime.date.fromisoformat(data['published'])
    previous = 0
    for day in (7, 28):
        row = data[str(day)]
        require(published+datetime.timedelta(days=day) <= datetime.date.today(), 'Window not complete')
        views = number(row['views'])
        require(type(views) is int and views >= previous, 'Invalid cumulative views')
        previous = views
        for field in ('ctr_pct','retention_30s_pct'):
            require(number(row[field]) <= 100, 'Percentage outside 0-100')
        number(row['watch_hours'])
        clean(row['top_geography'])
        revenue = number(row['youtube_usd'])
        require(type(row['monetized']) is bool and (row['monetized'] or revenue == 0), 'Check monetization status')
        rpm = 1000*revenue/views if views and row['monetized'] else None
        net = revenue + number(row['sponsorship_usd']) - number(data['actual_cost_usd'])
        print(f'Day {day}: RPM {rpm if rpm is not None else "not measured"}; contribution ${net:.2f}')
    require(data['decision'] in ('repeat','rework','retire'), 'Record commissioning decision')
    clean(data['lesson'])


def package(plan, script):
    lines = [clean(line) for line in script.splitlines() if line.strip()]
    variants = plan['variants']
    for key in ('angle', 'title', 'thumbnail'):
        require(len({clean(v[key]) for v in variants}) == len(variants) == 3, f'Need three distinct {key} choices')
    for v in variants:
        require(len(v['title']) <= 100, 'Title is too long for YouTube')
    for field in ['question', 'alternative_explanation', 'return_image', 'audience_risk']:
        clean(plan[field])
    require(len({urlsplit(s['url']).hostname for s in plan['sources']}) >= 2, 'Need independent sourcing')
    for s in plan['sources']:
        require(s['url'].startswith('https://') and urlsplit(s['url']).hostname, 'Invalid source')
        clean(s['locator'])
    last = -1
    for key in ('opening', 'turn', 'payoff'):
        anchor = clean(plan[key])
        require(len(anchor.split()) >= 4, 'Use a recognizable script passage')
        index = next((i for i, line in enumerate(lines) if anchor in line and i > last), None)
        require(index is not None, f'Missing or out-of-order {key} in script')
        if key == 'opening':
            require(index == 0, 'Open on the promise')
        if key == 'payoff':
            require(index >= len(lines)*.65, 'Missing late return to the promise')
        last = index


def scan_shots(shots, frames):
    cursor = 0
    for _, name, start, length in shots:
        require(start == cursor and type(length) is int and length > 0, f'Gap or overlap at {name}')
        cursor += length
    require(cursor == frames, 'Shot list does not cover delivered frames')


def check_captions(text, duration):
    end = 0
    blocks = text.strip().split('\n\n')
    for block in blocks:
        cue = block.splitlines()
        require(3 <= len(cue) <= 4 and '-->' in cue[1], f'Malformed or over two lines: {block}')
        times = re.findall(r'(\d+):(\d+):(\d+),(\d+)', cue[1])
        start, stop = [int(h)*3600 + int(m)*60 + int(s) + int(ms)/1000 for h,m,s,ms in times]
        require(end <= start < stop <= duration+.002, f'Invalid cue timing: {cue[0]}')
        end = stop
    return len(blocks)


def read_pcm(path):
    with wave.open(str(path), 'rb') as src:
        require(src.getparams()[:3] == (1, 2, 48000), 'Expected mono 48 kHz original WAVs')
        return src.readframes(src.getnframes())


def verify_takes(audio, originals):
    cursor = 0
    require(originals, 'Missing original voice files')
    for name, take in originals:
        start = audio.find(take, cursor)
        require(take and start >= 0 and start % 2 == 0, f'Changed or missing voice: {name}')
        require(not any(audio[cursor:start]), f'Unexpected audio before {name}')
        cursor = start + len(take)
    require(not any(audio[cursor:]), 'Unexpected voice material after last take')


def release(review, report, episode):
    for field in ('sha256','package_sha256'):
        require(review[field] == report[field], 'Stale review: '+field)
    for field in ('rights','facts','phone','headphones','story','approval'):
        entry = review[field]
        require(entry['decision'] == 'approved', f'Not approved: {field}')
        clean(entry['reviewer'])
        evidence = (episode/entry['evidence']).resolve()
        require(evidence.is_relative_to(episode) and evidence.is_file() and evidence.stat().st_size,
                f'Missing review evidence: {field}')
    for a,b in report['intervals']:
        clean(review['holds'][str(a)])


def inspect(movie, natural, plan):
    def decode(*args):
        return subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',movie,*args,'-'])
    meta = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',movie]))
    video, mix, solo, sub = meta['streams'][:4]
    require([s['codec_name'] for s in (video,mix,solo,sub)] == ['h264','aac','alac','mov_text'], 'Wrong stream layout')
    require(mix['disposition']['default'] and not solo['disposition']['default'], 'Wrong default soundtrack')
    duration = float(video['duration'])
    if 'beats' in plan:
        require(duration <= 300, 'Over five minutes including credits; trim the script, not the voice')
    require(all(abs(float(s['duration'])-duration)<.002 for s in (mix,solo)), 'Soundtrack drift')
    require(len(meta['chapters']) == plan['chapters'] > 0, 'Chapter count changed')
    fps = Fraction(video['avg_frame_rate'])
    shots = json.loads((natural/'shots.json').read_text())
    scan_shots(shots, int(video['nb_frames']))
    pcm = decode('-map','0:a:1','-f','s16le')
    require(pcm == read_pcm(natural/'Jordan-aligned.wav'), 'Lossless voice differs from timing master')
    files = sorted((natural.parent/'jordan').glob('*.wav'))
    require(len(files) == plan['takes'] > 0, 'Missing or extra recordings')
    verify_takes(pcm, [(f.name,read_pcm(f)) for f in files])
    captions = decode('-map','0:s:0','-f','srt').decode().replace('\r','')
    count = check_captions(captions, duration)
    require(captions.strip() == (natural/'English.srt').read_text().strip(), 'Caption text or times changed')
    if 'beats' in plan:
        spoken = ' '.join(' '.join(b.splitlines()[2:]) for b in captions.strip().split('\n\n'))
        words = lambda s: re.findall(r'\w+', s.casefold())
        require(words(spoken) == words(local(natural.parents[1], plan['script']).read_text()),
                'Captions differ from commissioned speech')
    first = ' '.join(' '.join(block.splitlines()[2:]) for block in captions.strip().split('\n\n')
                     if block.splitlines()[1][:8] < '00:00:30')
    require(clean(plan['opening']) in clean(first),
            'Opening evidence missing in initial captions')
    log = subprocess.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',movie,
        '-vf','blackdetect=d=0.18:pix_th=0.06','-af','ebur128=peak=true:framelog=verbose',
        '-f','null','-'],capture_output=True,text=True,check=True).stderr
    require('black_start:' not in log, 'Black interval detected')
    peak = float(re.findall(r'Peak:\s+([-\d.]+) dBFS',log)[-1])
    require(peak <= -1, 'True peak exceeds -1 dBTP; adjust bed, not voice')
    report = holds(movie)
    require(not any(a < 1 for a,b in report['intervals']), 'Opening is static')
    with movie.open('rb') as file:
        report.update(takes=len(files), captions=count, shots=len(shots), fps=str(fps), peak=peak,
                      sha256=hashlib.file_digest(file,'sha256').hexdigest())
    return report


def run(episode, stage):
    require(stage in STAGES, 'Unknown stage')
    if episode == ROOT/'episodes/lebron-james':
        require(stage in ('package', 'review'), 'Archived pilot: private review only')
        plan = load(episode, 'package.json')
        script = local(episode, plan['script']).read_text()
        package(plan, script)
        if stage == 'package':
            return
        fingerprint = digest([plan, script])
    else:
        prepared = editorial(episode, stage)
        if stage in ('topic','package','production'):
            return
        plan, fingerprint = prepared
        fingerprint = digest([fingerprint, assets(episode, plan, stage != 'review')])
        for i in range(1, plan['takes']+1):
            line = local(episode, f'production/lines/{i:03}.txt')
            audio = local(episode, f'production/jordan/{i:03}.wav')
            receipt = local(episode, f'production/jordan/{i:03}.verified')
            require(receipt.read_text().strip() == take_fingerprint(line, audio, 'flux-jordan-en'),
                    f'Stale or unverified original recording: {i}')
    natural = episode/'production/natural'
    movie = local(episode, plan['movie'])
    report = inspect(movie, natural, plan)
    key = report['sha256']
    report['package_sha256'] = fingerprint
    (movie.parent/'gate-report.json').write_text(json.dumps(report,indent=2))
    print('Private review:', key, 'holds requiring review:', report['count'])
    if stage == 'review':
        return
    release(load(episode, 'producer-review.json'), report, episode)
    print('Review evidence present. Verify actual permission manually. No publishing action.')
    if stage == 'results':
        data = load(episode,'results.json')
        for day in ('7','28'):
            local(episode, data[day]['evidence'])
        results(data, key)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('episode', type=Path)
    parser.add_argument('stage', choices=STAGES)
    parser.add_argument('--prepare-lines',action='store_true',help='Package only: split approved text locally, never overwrite')
    args = parser.parse_args()
    if args.prepare_lines:
        if args.stage != 'package':
            parser.error('--prepare-lines is only available with package')
        return prepare_lines(args.episode.resolve())
    run(args.episode.resolve(), args.stage)


if __name__ == '__main__':
    try:
        main()
    except (KeyError, IndexError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f'STOP: {error}')
