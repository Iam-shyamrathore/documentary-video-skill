"""Find leads, not forecasts. Preserve the provider's newest-first upload order."""
import argparse
import csv
import datetime
import statistics
import subprocess
from pathlib import Path


def collect(folder, handles):
    folder.mkdir(exist_ok=True, parents=True)
    for handle in handles:
        path = folder / (handle + '.psv')
        if not handle.replace('-', '').replace('_', '').isalnum() or path.exists():
            raise ValueError(f'Use a simple handle and a fresh snapshot directory: {handle}')
        data = subprocess.check_output([
            'uvx', 'yt-dlp', '--flat-playlist', '--playlist-end', '48', '--retries', '0',
            '--extractor-retries', '0', '--extractor-args', 'youtubetab:approximate_date',
            '--print', '%(id)s|%(duration)s|%(view_count)s|%(upload_date)s|%(title)s',
            f'https://www.youtube.com/@{handle}/videos'])
        if not data.strip():
            raise ValueError(f'No uploads for {handle}')
        path.write_bytes(data)


def rank(path):
    seen = set()
    videos = []
    for line in path.read_text().splitlines():
        vid, seconds, views, approximate, title = line.split('|', 4)
        if vid in seen or not seconds.isdigit() or not views.isdigit():
            continue
        seen.add(vid)
        if int(seconds) >= 300 and int(views) > 0:
            videos.append((vid, int(seconds), int(views), approximate, title))
    results = []
    for j, (vid, seconds, views, date, title) in enumerate(videos):
        # Never compare to later releases or allow the hit into its own baseline.
        peers = [r for r in videos[j+1:] if seconds/2 <= r[1] <= seconds*2][:12]
        if len(peers) < 8:
            continue
        median = statistics.median(r[2] for r in peers)
        results.append(dict(channel=path.stem, title=title, views=views, seconds=seconds,
                            approx_date=date, baseline=median, multiple=round(views/median, 3),
                            url='https://www.youtube.com/watch?v='+vid,
                            peers=' '.join(r[0] for r in peers)))
    return videos, sorted(results, key=lambda r: -r['multiple'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path, help='Dated snapshot directory')
    parser.add_argument('--collect', nargs='+', metavar='HANDLE')
    args = parser.parse_args()
    if args.collect:
        collect(args.folder, args.collect)
        (args.folder/'captured.txt').write_text(datetime.datetime.now(datetime.UTC).isoformat())
    all_rows = []
    for path in sorted(args.folder.glob('*.psv')):
        videos, rows = rank(path)
        if not rows:
            print(path.stem, 'insufficient observations')
            continue
        all_rows.extend(rows)
        print(path.stem, len(videos), len(rows), sum(r['multiple']>=2 for r in rows),
              'median', statistics.median(v[2] for v in videos))
        for r in rows[:3]:
            print(f"  {r['multiple']:.2f}x  {r['views']:,}  {r['title']}")
    if not all_rows:
        parser.error('No eligible comparisons')
    with (args.folder/'ranked.csv').open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)


if __name__ == '__main__':
    main()
