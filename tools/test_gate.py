import json
from pathlib import Path

import pytest

from gate import check_captions, package, release, scan_shots, verify_takes
from outliers import rank


def test_voice_accepts_only_silence_between_originals():
    originals = [('first',b'\x01\x02'),('second',b'\x03\x04')]
    verify_takes(b'\x01\x02\0\0\x03\x04', originals)
    for bad in (b'\x02\x02\x03\x04', b'\x01\x02\x01\0\x03\x04', b'\x03\x04\x01\x02'):
        with pytest.raises(ValueError):
            verify_takes(bad, originals)


def test_promise_must_be_in_first_line():
    folder = Path(__file__).resolve().parents[1]/'reference/remote-edit'
    plan = json.loads((folder/'package.json').read_text())
    plan['sources'] = json.loads((folder/'topic.json').read_text())['sources']
    text = (folder/plan['script']).read_text()
    package(plan, text)
    with pytest.raises(ValueError,match='Open on'):
        package(plan, 'Welcome to the history of basketball.\n'+text)
    plan['sources'] = plan['sources'][:1]*2
    with pytest.raises(ValueError,match='independent'):
        package(plan, text)


def test_overlap_and_third_caption_line():
    with pytest.raises(ValueError):
        scan_shots([[1,'one',0,80],[2,'two',79,21]],100)
    cue = '1\n00:00:00,100 --> 00:00:01,500\nhello\nworld'
    assert check_captions(cue,2)==1
    for text in (cue+'\nthird', cue+'\n\n'+cue):
        with pytest.raises(ValueError):
            check_captions(text,2)


def test_review_cannot_carry_over_or_omit_rights(tmp_path):
    report = dict(sha256='new',package_sha256='a',intervals=[[4,6]])
    with pytest.raises(ValueError,match='Stale'):
        release(dict(sha256='old'),report,tmp_path)
    with pytest.raises(ValueError,match='rights'):
        release(dict(**report,rights={'decision':'pending'}),report,tmp_path)


def test_outliers_exclude_self_later_hits_shorts_and_duplicates(tmp_path):
    file=tmp_path/'fixture.psv'
    rows=['later|600|1000000|NA|Hit','subject|600|300|NA|Case | part 1',
          'short|60|9999|NA|Short','long|3600|3000|NA|Long',
          'subject|600|300|NA|Duplicate']
    rows += [f'p{i}|600|100|NA|Peer' for i in range(8)]
    file.write_text('\n'.join(rows))
    _, ranked=rank(file)
    result=next(v for v in ranked if v['title'].startswith('Case'))
    assert result['multiple']==3 and len(result['peers'].split())==8
