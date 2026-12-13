"""Create one local episode handoff, not a release or upload."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from gate import file_hash, local, run


def streams(path):
    return subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', path, '-map', '0:v:0', '-map', '0:a:0',
        '-c', 'copy', '-f', 'streamhash', '-hash', 'sha256', '-'])


def deliver(episode):
    episode = episode.resolve()
    root = Path(__file__).resolve().parents[1] / 'delivery'
    root.mkdir(exist_ok=True)
    info = json.loads(local(episode, 'upload.json').read_text())
    plan = json.loads(local(episode, 'package.json').read_text())
    sources = json.loads(local(episode, 'topic.json').read_text())['sources']
    if not all(info.values()) or Path(info['folder']).name != info['folder']:
        raise ValueError('Complete upload.json with a number and short folder name')
    if info['title'] not in [v['title'] for v in plan['variants']]:
        raise ValueError('Choose a packaged title')
    directory = root / f"Episode {info['number']:03} - {info['folder']}"
    if directory.exists():
        raise FileExistsError(directory)
    run(episode, 'review')
    movie = local(episode, plan['movie'])
    natural = movie.parent
    report = json.loads((natural/'gate-report.json').read_text())
    if report['sha256'] != file_hash(movie):
        raise ValueError('Movie changed since review')
    chapters = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-of', 'json', '-show_chapters', movie]))['chapters']
    # Fold short end credits into the last chapter rather than listing a six-second chapter.
    timestamps = []
    for ch in chapters:
        start = int(float(ch['start_time']))
        if float(ch['end_time']) - float(ch['start_time']) >= 10:
            timestamps.append(f"{start//60:02}:{start%60:02} {ch['tags']['title']}")
    refs = '\n'.join(f"{label}\n{src['url']}" for label, src in
                     zip(info['source_labels'], sources, strict=True))
    description = [info['description']]
    if len(timestamps) >= 3 and timestamps[0].startswith('00:00'):
        description.append('Chapters\n' + '\n'.join(timestamps))
    description.extend(['Sources\n' + refs, ' '.join(info['hashtags'])])
    text = '\n\n'.join(description)
    if len(text) > 5000 or len(', '.join(info['tags'])) > 500:
        raise ValueError('Shorten description or tags')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        folder = Path(tmp)/directory.name
        folder.mkdir()
        video = folder/'Video.mp4'
        subprocess.run(['ffmpeg','-n','-v','error','-i',movie,'-map','0:v:0','-map','0:a:0',
                        '-map_metadata','-1','-map_chapters','-1','-metadata','title='+info['title'],
                        '-c','copy','-movflags','+faststart',video],check=True)
        if streams(video) != streams(movie):
            raise ValueError('Export changed picture or mix')
        for source, name in [('thumbnails/Selected.jpg','Thumbnail.jpg'),
                             ('production/natural/English.srt','English.srt'),
                             ('script.txt','Script.txt'),('draft/Facts.md','Sources.md'),
                             ('production/natural/Credits.md','Credits.md')]:
            shutil.copyfile(local(episode,source),folder/name)
        (folder/'YouTube.txt').write_text(
            f"TITLE\n{info['title']}\n\nDESCRIPTION\n{text}\n\n"
            f"PINNED COMMENT\n{info['pinned_comment']}\n\nTAGS\n{', '.join(info['tags'])}\n\n"
            f"CATEGORY\n{info['category']}\n\nLANGUAGE\nEnglish\n")
        folder.rename(directory)
    print(f'Private episode handoff: {directory}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('episode', type=Path)
    deliver(parser.parse_args().episode)
