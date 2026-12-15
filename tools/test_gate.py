import pytest

from gate import check_captions, package, scan_shots, topic, verify_takes


def test_topic_requires_independent_domains_when_sourced():
    valid = {
        'title': 'Why Flight B Costs Less',
        'question': 'How do hub airlines price layovers?',
        'premise': 'Show two routes sharing the first flight.',
        'sources': [
            {'id': 'A', 'url': 'https://data.transportation.gov/route'},
            {'id': 'B', 'url': 'https://www.wsj.com/airlines'},
        ],
    }
    assert topic(valid)['title'] == valid['title']
    same_domain = dict(valid, sources=[valid['sources'][0], {'id': 'B', 'url': 'https://data.transportation.gov/other'}])
    with pytest.raises(ValueError, match='independent domains'):
        topic(same_domain)


def test_voice_accepts_only_silence_between_originals():
    originals = [('first', b'\x01\x02'), ('second', b'\x03\x04')]
    verify_takes(b'\x01\x02\0\0\x03\x04', originals)
    for bad in (b'\x02\x02\x03\x04', b'\x01\x02\x01\0\x03\x04', b'\x03\x04\x01\x02'):
        with pytest.raises(ValueError):
            verify_takes(bad, originals)


def test_package_anchors_order_and_source_mapping():
    lines = ['Look at the ticket.', 'Something changed at the gate.', 'Follow the fee.', 'The fee vanished.']
    plan = {
        'script': 'script.txt',
        'movie': 'production/final/Episode.mp4',
        'takes': 4,
        'chapters': 1,
        'opening': 'Look at the ticket.',
        'turn': 'Something changed',
        'payoff': 'vanished.',
        'beats': [{'sources': ['A'], 'visual': 'ticket closeup', 'motion': 'camera push'} for _ in lines],
    }
    package(plan, '\n'.join(lines), [{'id': 'A'}])

    with pytest.raises(ValueError, match='line 1'):
        shifted = ['Welcome everyone.', lines[0], lines[1], lines[3]]
        package(plan, '\n'.join(shifted), [{'id': 'A'}])

    bad_sources = dict(plan, beats=[{'sources': ['Z'], 'visual': 'ticket', 'motion': 'push'} for _ in lines])
    with pytest.raises(ValueError, match='known source IDs'):
        package(bad_sources, '\n'.join(lines), [{'id': 'A'}])


def test_overlap_and_third_caption_line():
    with pytest.raises(ValueError):
        scan_shots([[1, 'one', 0, 80], [2, 'two', 79, 21]], 100)
    cue = '1\n00:00:00,100 --> 00:00:01,500\nhello\nworld'
    assert check_captions(cue, 2.0) == 1
    for text in (cue + '\nthird', cue + '\n\n' + cue):
        with pytest.raises(ValueError):
            check_captions(text, 2.0)
