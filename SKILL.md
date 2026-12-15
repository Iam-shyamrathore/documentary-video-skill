---
name: documentary-video-skill
description: Create polished, documentary-style videos end-to-end with Claude Code, Codex, or any AI agent. Covers investigative research, narrative scripting, offline voice timing, animated 2D motion & data storytelling, Terrarium terrain relief maps, headless 3D Blender sequences, Flow/Veo MCP visuals, Wikimedia Commons archival sourcing, synced subtitles, audio mixing, and fail-closed FFmpeg verification.
---

# Documentary Video Skill

Produce complete, publication-ready 16:9 documentary-style videos from a topic or prompt without static slide slop or wasted API credits.

## When to Use
- User asks to create a documentary, mini-doc, video essay, historical/business deep-dive, or narrated explainer video end-to-end.
- Project requires narration timing, synced subtitles (`mov_text` + `.srt`), animated 2D visual storytelling, elevation maps & distance arcs, 3D Blender shots, AI/Flow reconstructions, or archival footage & stills verified to broadcast-safe loudness (`<= -1.0 dBFS`).

## End-to-End Documentary Workflow

1. **Initialize Episode Workspace**
   ```sh
   cp -r template episodes/<slug>
   ```
   Fill `topic.json` with `title`, `question`, `premise`, and at least **2 independent source URLs**. Verify:
   ```sh
   uv run python tools/gate.py episodes/<slug> topic
   ```

2. **Write & Anchor the Documentary Script**
   - Keep `script.txt` plain, conversational, one spoken beat per line (zero unexplained jargon; open with a human hook).
   - Fill `package.json` with `opening`, `turn`, `payoff` phrases plus `visual` and `motion` descriptions per beat.
   ```sh
   uv run python tools/gate.py episodes/<slug> package --prepare-lines
   ```

3. **Build Free Offline Timed Preview First (`$0` API Spend)**
   - Generate scratch timing tracks with `tools/studio.py` (`say_scratch` -> `build_srt`) so every cut syncs to real spoken pauses (`clock.json`).
   - Animate every beat continuously at **30 fps** (never hold frozen stills or tiny subpixel zooms):
     - **2D elements & charts:** `tools/studio.py` (`canvas`, `ease`, `overshoot`, `Barlow` / `Montserrat` / `Cinzel` / `CormorantGaramond` in `fonts/`).
     - **Maps & terrain relief flyovers:** `tools/maps.py` (`merc`, `terrarium_elevation`, `hillshade`, `route_arc`, `draw_pin`).
     - **3D animated scenes:** `tools/blender_stage.py` (`setup_render` with EEVEE raytracing / Cycles Metal GPU + `AgX`, `ensure_nla_sequence`, `render_sequence`).
     - **AI stills/clips (optional):** `tools/flow.py` (`build_shot_spec` with explicit `max_credits`, `register_flow_asset`).
     - **Archival footage & photo docs:** `tools/commons_tool.py` and `tools/b2n_render.py`.
   - Export preview via `studio.encode_mp4(...)` and inspect with FFmpeg & frame contact sheets:
   ```sh
   uv run python tools/gate.py episodes/<slug> preview --movie out/preview/Preview-Cut.mp4
   ```

4. **Commission Final Voice & Ship Master**
   - Only after the preview cut looks and sounds right:
   ```sh
   uv run python tools/gate.py episodes/<slug> package --prepare-jordan
   uv run python tools/voice.py episodes/<slug>/production/lines/001.txt episodes/<slug>/production/jordan/001.wav --generate
   ```
   - Never auto-retry a failed `.request` file without reconciling provider billing first.
   - Re-render the final master synced to real WAV takes, then verify and bundle:
   ```sh
   uv run python tools/gate.py episodes/<slug> production
   uv run python tools/gate.py episodes/<slug> review
   uv run python tools/deliver.py episodes/<slug>
   ```
