"""Exercise all stages offline, including real container/stream validation."""
import io
import json
import math
import struct
import subprocess
import wave

import pytest

import gate
from voice import narrate


def pilot():
    return gate.load(gate.ROOT/'reference/remote-edit', 'topic.json')


def put(path, value):
    path.write_text(json.dumps(value))


def test_unsourced_question_can_start_but_is_not_proof(tmp_path):
    put(tmp_path/'topic.json', dict(lane='products', title='What is a button worth?',
                                    object='A TV remote', question='Who, if anyone, pays for placement?'))
    gate.run(tmp_path, 'topic')
    with pytest.raises((KeyError, ValueError)):
        gate.run(tmp_path, 'package')


def test_comparisons_and_costs_are_not_optional():
    card = pilot()
    card['comparisons'][-1] = 'I1rlK3BKmyA'
    with pytest.raises(ValueError, match='weak comparison'):
        gate.topic(card)
    card = pilot()
    card['cost']['hours'] = float('nan')
    with pytest.raises(ValueError):
        gate.topic(card)
    card = pilot()
    card['title'] = 'NBA documentary'
    with pytest.raises(ValueError, match='Sports'):
        gate.topic(card)


def tone(freq):
    out = io.BytesIO()
    with wave.open(out, 'wb') as stream:
        stream.setparams((1, 2, 48000, 0, 'NONE', ''))
        stream.writeframes(b''.join(struct.pack('<h', int(4000*math.sin(i*freq/48000))) for i in range(48000)))
    return out.getvalue()


def test_from_topic_to_results(tmp_path, capsys):
    episode = tmp_path.resolve()
    card = pilot()
    put(episode/'topic.json',card)
    gate.run(episode,'topic')
    lines = ['Look at these four buttons.', 'Who paid for that shortcut?', 'Now count the steps.', 'One press bypasses the menu.']
    plan = dict(script='script.txt',movie='review.mp4',takes=4,chapters=1,
                variants=[dict(title=t,angle='angle '+str(i),thumbnail='thumbnail '+str(i))
                          for i,t in enumerate([card['title'],'What does a shortcut skip?','Why Roku sells buttons'])],
                sources=card['sources'],question='Who decides?',alternative_explanation='Convenience',
                return_image='A key',audience_risk='Confusion over gross profit',
                opening=lines[0],turn=lines[1],payoff=lines[3],original_work='Count actions',sponsor_conflict='None',
                beats=[dict(sources=['roku','vizio'],visual='remote',change=line,consequence='menu skipped') for line in lines])
    put(episode/'package.json',plan)
    (episode/'script.txt').write_text('\n'.join(lines))
    gate.run(episode,'package')
    proof=episode/'fixture.txt'
    proof.write_text('Test data only')
    takes=episode/'production/jordan'
    natural=episode/'production/natural'
    natural.mkdir(parents=True)
    scripts=episode/'production/lines'
    gate.prepare_lines(episode)
    with pytest.raises(ValueError, match='commission.json'):
        narrate(scripts/'001.txt',takes/'001.wav',generate=True,send=lambda *_:pytest.fail('paid call'))
    fingerprint=gate.digest([gate.topic(card),plan,(episode/'script.txt').read_text()])
    put(episode/'commission.json',dict(package_sha256=fingerprint,model='flux-jordan-en',max_characters=200,
                                       decision='approved',reviewer='unit test',evidence=proof.name))
    gate.run(episode,'production')
    for i in range(1,5):
        narrate(scripts/f'{i:03}.txt',takes/f'{i:03}.wav',generate=True,send=lambda *_:tone(600*i))
    master=natural/'Jordan-aligned.wav'
    with wave.open(str(master),'wb') as stream:
        stream.setparams((1,2,48000,0,'NONE',''))
        stream.writeframes(b''.join(gate.read_pcm(p) for p in sorted(takes.glob('*.wav'))))
    captions=natural/'English.srt'
    captions.write_text('\n\n'.join(f'{i+1}\n00:00:0{i},000 --> 00:00:0{i+1},000\n{text}' for i,text in enumerate(lines)))
    (natural/'Credits.md').write_text('Local test pattern')
    chapters=episode/'chapters.txt'
    chapters.write_text(';FFMETADATA1\n[CHAPTER]\nTIMEBASE=1/1000\nSTART=0\nEND=4000\ntitle=Test\n')
    subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=320x180:rate=30:duration=4',
                    '-i',master,'-i',captions,'-i',chapters,'-map','0:v','-map','1:a','-map','1:a',
                    '-map','2:s','-map_chapters','3','-c:v','libx264','-c:a:0','aac','-c:a:1','alac',
                    '-c:s','mov_text',episode/'review.mp4'],check=True)
    shots=[[i+1,'test',30*i,30] for i in range(4)]
    put(natural/'shots.json',shots)
    asset=dict(file=proof.name,sha256=gate.file_hash(proof),origin='test',kind='original',rights='pending')
    ledger=[dict(shot=s,assets=[asset]) for s in shots]
    put(episode/'assets.json',ledger)
    gate.run(episode,'review')
    with pytest.raises(ValueError, match='Uncleared'):
        gate.run(episode,'release')
    asset.update(rights='cleared',proof=proof.name)
    put(episode/'assets.json',ledger)
    gate.run(episode,'review')
    report=gate.load(episode,'gate-report.json')
    review={name:dict(decision='approved',reviewer='fixture',evidence=proof.name)
            for name in ('rights','facts','phone','headphones','story','approval')}
    review.update(holds={},sha256=report['sha256'],package_sha256=report['package_sha256'])
    put(episode/'producer-review.json',review)
    row=dict(views=1000,ctr_pct=5,retention_30s_pct=60,watch_hours=1,top_geography='test',
             youtube_usd=6,monetized=True,sponsorship_usd=0,evidence=proof.name)
    data=dict(video_id='fixture1234',published='2024-01-01',sha256=report['sha256'],
              actual_cost_usd=4,decision='rework',lesson='Improve first beat')
    data['7']=dict(row,monetized=False,youtube_usd=0)
    data['28']=row
    put(episode/'results.json',data)
    gate.run(episode,'results')
    assert 'contribution $2.00' in capsys.readouterr().out
    data['7']['youtube_usd']=2
    with pytest.raises(ValueError, match='monetization'):
        gate.results(data,report['sha256'])
    plan['beats'][0]['change']='New first shot'
    put(episode/'package.json',plan)
    with pytest.raises(ValueError, match='Stale'):
        gate.run(episode,'release')
