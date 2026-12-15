"""Unit tests for maps, blender_stage, and flow helper modules."""
import json
import numpy as np
from PIL import Image

import blender_stage
import flow
import maps


def test_maps_merc_hillshade_and_route_arc():
    a = maps.merc(41.0814, -81.519)
    b = maps.merc(41.0998, -80.6495)
    assert a[0] < b[0]

    rgb = np.full((32, 32, 3), 128, dtype=np.uint8)
    dem = maps.terrarium_elevation(rgb)
    assert abs(float(dem[0, 0]) - (128 * 256 + 128 + 128 / 256 - 32768)) < 1e-3

    dem[10:20, 10:20] += 500.0
    sh = maps.hillshade(dem)
    assert sh.shape == (32, 32)
    assert 0.31 <= float(sh.min()) <= float(sh.max()) <= 1.65

    im = Image.new('RGB', (320, 180), '#0A1921')
    maps.route_arc(im, (40, 100), (260, 80), progress=0.8)
    maps.draw_pin(im, 40, 100, pulse=0.4, label='Akron')
    assert im.getpixel((40, 100)) != (10, 25, 33)


def test_blender_stage_offline_helpers():
    assert blender_stage.ease_in_out(0.0) == 0.0
    assert blender_stage.ease_in_out(0.5) == 0.5
    assert blender_stage.ease_in_out(1.0) == 1.0


def test_flow_spec_and_asset_registration(tmp_path):
    spec = flow.build_shot_spec(1, 'A solitary brass key', 'resting on oak desk', 'dim study', max_credits=0)
    assert spec['max_credits'] == 0
    assert 'center-75%' in spec['prompt']

    clip = tmp_path / 'media/shot1.png'
    clip.parent.mkdir()
    clip.write_bytes(b'fake-png')
    assets_file = tmp_path / 'assets.json'
    flow.register_flow_asset(assets_file, 1, clip, spec, job_id='job-123')
    saved = json.loads(assets_file.read_text())
    assert len(saved['assets']) == 1
    assert saved['assets'][0]['file'] == 'media/shot1.png'
    assert saved['assets'][0]['job_id'] == 'job-123'
