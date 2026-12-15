"""Headless Blender 4.x/5.x animation stage helpers (EEVEE Next, Cycles Metal GPU, NLA)."""
from pathlib import Path

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None
    Vector = None


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def setup_render(scene, engine: str = 'BLENDER_EEVEE', width: int = 1280, height: int = 720, samples: int = 12):
    """Configure EEVEE raytracing or Cycles Metal GPU + AgX documentary color management."""
    if bpy is None:
        raise RuntimeError('setup_render must run inside Blender')
    scene.render.engine = engine
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    if engine == 'BLENDER_EEVEE':
        scene.eevee.taa_render_samples = samples
        scene.eevee.use_raytracing = True
        scene.eevee.use_shadows = True
    elif engine == 'CYCLES':
        prefs = bpy.context.preferences.addons['cycles'].preferences
        try:
            prefs.compute_device_type = 'METAL'
            prefs.get_devices()
            scene.cycles.device = 'GPU'
        except Exception:
            pass
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True


def aim_camera(cam, target_xyz):
    if Vector is None:
        raise RuntimeError('aim_camera must run inside Blender')
    direction = Vector(target_xyz) - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


def ensure_nla_sequence(armature, clips):
    """Chain (action_name, start_f, end_f, scale, blend_frames) across alternating NLA tracks."""
    if bpy is None:
        raise RuntimeError('ensure_nla_sequence must run inside Blender')
    ad = armature.animation_data_create()
    ad.action = None
    while ad.nla_tracks:
        ad.nla_tracks.remove(ad.nla_tracks[0])
    tracks = [ad.nla_tracks.new(), ad.nla_tracks.new()]
    tracks[0].name = 'SeqA'
    tracks[1].name = 'SeqB'
    prev_end = None
    for idx, (act_name, sf, ef, scale, blend) in enumerate(clips):
        act = bpy.data.actions[act_name]
        f0, f1 = act.frame_range
        strip_start = sf if prev_end is None else max(1, prev_end - blend)
        strip = tracks[idx % 2].strips.new(f'{idx}_{act_name}', int(strip_start), act)
        if hasattr(act, 'slots') and len(act.slots) > 0:
            strip.action_slot = act.slots[0]
        strip.action_frame_start = f0
        strip.action_frame_end = f1
        strip.scale = scale
        desired_len = max(12, ef - sf + blend)
        raw_span = max(1.0, (f1 - f0) * scale)
        strip.repeat = max(1.0, desired_len / raw_span)
        strip.frame_end = int(strip_start + raw_span * strip.repeat)
        if blend > 0 and idx > 0:
            strip.blend_in = blend
            strip.use_auto_blend = False
        strip.extrapolation = 'HOLD_FORWARD' if idx == 0 else ('HOLD' if idx == len(clips) - 1 else 'NOTHING')
        prev_end = int(strip.frame_end)


def set_emission_strength(mat_name: str, strength: float):
    if bpy is None:
        raise RuntimeError('set_emission_strength must run inside Blender')
    mat = bpy.data.materials.get(mat_name)
    if not mat or not mat.node_tree:
        return
    for n in mat.node_tree.nodes:
        if n.type == 'EMISSION':
            n.inputs['Strength'].default_value = strength
            return
        if n.type == 'BSDF_PRINCIPLED' and 'Emission Strength' in n.inputs:
            n.inputs['Emission Strength'].default_value = strength
            return


def render_sequence(scene, out_dir: Path, total_frames: int, update_fn=None, resume: bool = True):
    """Render 1..total_frames continuously with resume-safe skipping."""
    if bpy is None:
        raise RuntimeError('render_sequence must run inside Blender')
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in range(1, total_frames + 1):
        out_path = out_dir / f'frame_{f:04d}.png'
        if resume and out_path.exists():
            continue
        scene.frame_set(f)
        if update_fn is not None:
            update_fn(f, total_frames)
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
