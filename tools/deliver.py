"""Export a clean local delivery package inside delivery/<slug>/ after verification."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

from gate import file_hash, run


def streams(path):
    return subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', str(path), '-map', '0:v:0', '-map', '0:a:0',
        '-c', 'copy', '-f', 'streamhash', '-hash', 'sha256', '-',
    ])


def deliver(episode: Path):
    episode = episode.resolve()
    plan = json.loads((episode / 'package.json').read_text(encoding='utf-8'))
    report = run(episode, 'review')
    movie = episode / plan['movie']
    folder = episode / 'delivery'
    if folder.exists():
        raise FileExistsError(f'Delivery folder already exists: {folder}')
    folder.mkdir()

    video = folder / 'Video.mp4'
    title = plan.get('opening', episode.name)
    if (episode / 'upload.json').exists():
        up = json.loads((episode / 'upload.json').read_text(encoding='utf-8'))
        title = up.get('title') or title

    subprocess.run([
        'ffmpeg', '-n', '-v', 'error', '-i', str(movie),
        '-map', '0:v:0', '-map', '0:a:0', '-map_metadata', '-1', '-map_chapters', '-1',
        '-metadata', f'title={title}', '-c', 'copy', '-movflags', '+faststart', str(video),
    ], check=True)
    if streams(video) != streams(movie):
        raise ValueError('Stream copy check failed')

    for src, dst in [
        (movie.parent / 'English.srt', folder / 'English.srt'),
        (episode / plan.get('script', 'script.txt'), folder / 'Script.txt'),
        (movie.parent / 'Credits.md', folder / 'Credits.md'),
        (episode / 'brief.md', folder / 'Notes.md'),
    ]:
        if src.exists():
            shutil.copyfile(src, dst)
    (folder / 'sha256.txt').write_text(f'{file_hash(video)}  Video.mp4\n', encoding='utf-8')
    print(f'Delivered clean bundle: {folder}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('episode', type=Path)
    deliver(parser.parse_args().episode)
