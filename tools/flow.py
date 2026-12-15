"""Prompt builder and budget guard for Flow / Veo / Imagen MCP generation."""
import hashlib
import json
from pathlib import Path


def build_shot_spec(beat: int, subject: str, action: str, setting: str,
                    camera: str = '35mm slow dolly in', lighting: str = 'soft moody tungsten rim light',
                    kind: str = 'image', max_credits: int = 0) -> dict:
    """Create a structured, reproducible generation spec keeping important details inside center 75%."""
    if not subject.strip() or not action.strip():
        raise ValueError('Provide both subject and action for Flow generation')
    if kind not in ('image', 'video'):
        raise ValueError('kind must be "image" or "video"')
    prompt = (
        f'{subject.strip()}, {action.strip()}, set in {setting.strip()}. '
        f'Shot on {camera.strip()}, {lighting.strip()}, clean center-75% safe framing, '
        'no on-screen text, no watermarks, documentary realism.'
    )
    return {
        'beat': beat,
        'kind': kind,
        'aspect_ratio': '16:9',
        'prompt': prompt,
        'max_credits': max_credits,
        'variants': 1,
        'disclosure': 'AI reconstruction',
    }


def register_flow_asset(assets_path: Path, beat: int, media_file: Path, spec: dict, job_id: str = ''):
    """Append a verified generated still or clip entry into assets.json with SHA-256."""
    data = json.loads(assets_path.read_text(encoding='utf-8')) if assets_path.exists() else {'assets': []}
    h = hashlib.sha256(media_file.read_bytes()).hexdigest()
    ep_root = assets_path.resolve().parent
    rel = str(media_file.resolve().relative_to(ep_root))
    data['assets'].append({
        'shot': beat,
        'file': rel,
        'kind': 'illustration',
        'source': f'Flow MCP ({spec.get("kind", "image")})',
        'job_id': job_id,
        'prompt': spec.get('prompt', ''),
        'disclosure': spec.get('disclosure', 'AI reconstruction'),
        'sha256': h,
    })
    assets_path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
