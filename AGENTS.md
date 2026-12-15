# History Studio — End-to-End AI Video System

Build lively, source-backed documentary and explainer videos end-to-end with any AI agent.

## Capabilities Included in `tools/`
- **2D Motion & Audio Runtime ([tools/studio.py](file:///Users/shyam/Projects/history-studio/tools/studio.py)):** Living textured ink/paper canvases, fonts (`Barlow`, `Montserrat`, `Cinzel`, `CormorantGaramond`), easing curves, free offline scratch speech (`say_scratch`), sentence-pause alignment (`build_srt`), and FFmpeg H.264 + AAC + ALAC + `mov_text` export (`encode_mp4`).
- **Maps & Terrain Relief ([tools/maps.py](file:///Users/shyam/Projects/history-studio/tools/maps.py)):** Web Mercator projection (`merc`), Terrarium RGB elevation decoding (`terrarium_elevation`), directional hillshading (`hillshade`), parabolic distance routes (`route_arc`), pulsing pins (`draw_pin`), and cached slippy-tile fetching (`fetch_tile`).
- **3D Blender Animation ([tools/blender_stage.py](file:///Users/shyam/Projects/history-studio/tools/blender_stage.py)):** Headless Blender 4.x/5.x `EEVEE` / `CYCLES` Metal GPU + AgX setup (`setup_render`), camera aiming (`aim_camera`), alternating-track NLA action sequencing (`ensure_nla_sequence`), and resume-safe frame rendering (`render_sequence`).
- **Flow / MCP Image & Video Generation ([tools/flow.py](file:///Users/shyam/Projects/history-studio/tools/flow.py)):** Safe center-75% structured prompt builder (`build_shot_spec`, explicit credit cap) and SHA-256 asset logger (`register_flow_asset`). Compatible with Flow MCP, Veo, Imagen, or Nano Banana MCP servers.
- **Archival Stills & Photo Docs ([tools/commons_tool.py](file:///Users/shyam/Projects/history-studio/tools/commons_tool.py), [tools/b2n_render.py](file:///Users/shyam/Projects/history-studio/tools/b2n_render.py)):** Rate-limited Wikimedia Commons search/download and Ken Burns + B&W-to-color + letterbox renderer.
- **Voice, Hold Audit, Quality Gates & Export ([tools/voice.py](file:///Users/shyam/Projects/history-studio/tools/voice.py), [tools/hold_audit.py](file:///Users/shyam/Projects/history-studio/tools/hold_audit.py), [tools/gate.py](file:///Users/shyam/Projects/history-studio/tools/gate.py), [tools/deliver.py](file:///Users/shyam/Projects/history-studio/tools/deliver.py)):** Billing-safe Deepgram TTS, FFmpeg freeze detection, 4-stage pipeline validation, and final verified output bundle.

## End-to-End Sequence

```sh
cp -r template episodes/<slug>
uv run python tools/gate.py episodes/<slug> topic
uv run python tools/gate.py episodes/<slug> package --prepare-lines
# Render free offline scratch timed cut first (tools/studio.py)
uv run python tools/gate.py episodes/<slug> preview --movie out/preview/Preview-Cut.mp4
# After script & preview look right:
uv run python tools/gate.py episodes/<slug> package --prepare-jordan
uv run python tools/voice.py episodes/<slug>/production/lines/001.txt episodes/<slug>/production/jordan/001.wav --generate
uv run python tools/gate.py episodes/<slug> production
uv run python tools/gate.py episodes/<slug> review
uv run python tools/deliver.py episodes/<slug>
```

## Non-Negotiable Rules
1. **Never hold static stills:** Animate elements continuously at 30 fps (`hold_audit.py` flags frozen spans >1.5s; beat 1 may never freeze). If using Blender 3D, render continuous animated frame sequences—never freeze on single PNG renders.
2. **Speech sets the timing clock:** Measure spoken sentence pauses first (`say_scratch` offline before paid Deepgram takes) so visuals land cleanly on the spoken words.
3. **Verify billing & MCP spend:** Keep `.env` local (never commit secrets). Never auto-retry `.request` receipts without checking provider logs, and quote Flow MCP / image-gen credits before paid runs.
4. **Fail-closed checks:** Run `uv run pytest -q tools` and `tools/gate.py` before pushing or delivering.
