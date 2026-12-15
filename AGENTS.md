# Documentary Video Skill (`documentary-video-skill`) — Agent Operating Guide

Read `SKILL.md` for the full step-by-step documentary filmmaking workflow and `QUALITY.md` for release checks.

## Pipeline Commands

```sh
cp -r template episodes/<slug>
uv run python tools/gate.py episodes/<slug> topic
uv run python tools/gate.py episodes/<slug> package --prepare-lines
# Build free offline scratch timing + preview render first (tools/studio.py)
uv run python tools/gate.py episodes/<slug> preview --movie out/preview/Preview-Cut.mp4
# Only after story, motion, and visuals pass inspection:
uv run python tools/gate.py episodes/<slug> package --prepare-jordan
uv run python tools/voice.py episodes/<slug>/production/lines/001.txt episodes/<slug>/production/jordan/001.wav --generate
uv run python tools/gate.py episodes/<slug> production
uv run python tools/gate.py episodes/<slug> review
uv run python tools/deliver.py episodes/<slug>
```

## Non-Negotiable Rules
1. **Never hold static stills:** Animate elements continuously at 30 fps (`hold_audit.py` flags frozen spans >1.5s; beat 1 may never freeze). If using Blender 3D, render continuous animated frame sequences—never freeze on single PNG renders.
2. **Speech sets the timing clock:** Measure spoken sentence pauses first (`say_scratch` offline before paid Deepgram takes) so visuals land cleanly on the spoken words.
3. **Verify billing & MCP spend:** Keep `.env` local (never commit secrets). Never auto-retry `.request` receipts without checking provider logs, and quote Flow / image-gen credits before paid runs.
4. **Fail-closed checks:** Run `uv run pytest -q tools` and `tools/gate.py` before pushing or delivering.
