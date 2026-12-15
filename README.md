# History Studio

An open-source, end-to-end documentary and explainer video framework built for agentic AI workflows.

## What's Inside

- `AGENTS.md` & `QUALITY.md` — concise production standards and workflow instructions for any coding/creative AI agent.
- `template/` — minimal starter kit (`topic.json`, `package.json`, `script.txt`, `brief.md`, `assets.json`, `commission.json`, `upload.json`).
- `tools/` — modular Python toolkit covering every stage of filmmaking:
  - **2D Motion & Compositing (`studio.py`):** Textured canvases, easing curves, offline macOS scratch timing (`say_scratch`), sentence-aligned SRT generation (`build_srt`), and H.264 + AAC + ALAC + `mov_text` export (`encode_mp4`).
  - **Maps & Elevation Relief (`maps.py`):** Web Mercator projections, Terrarium RGB DEM hillshading, dark-teal relief grading, animated parabolic route curves, and pulsing locator pins.
  - **3D Blender Pipeline (`blender_stage.py`):** Headless Blender 4.x/5.x EEVEE Next raytracing & Cycles Metal GPU setup (`AgX`), camera targeting, alternating NLA action sequencing, and resume-safe frame rendering.
  - **Flow & MCP Visual Generation (`flow.py`):** Structured center-75% shot spec builder with credit caps and SHA-256 asset tracking for Flow / Veo / Imagen / image-gen MCP servers.
  - **Archival Sourcing & Photo Documentary (`commons_tool.py`, `b2n_render.py`):** Rate-limited Wikimedia Commons search/downloads plus Ken Burns & B&W-to-color documentary renderer.
  - **Voiceover (`voice.py`):** Deepgram TTS wrapper with `.request` / `.verified` duplicate-billing guards.
  - **QA & Delivery (`gate.py`, `hold_audit.py`, `deliver.py`):** Stage checks (`topic`, `package`, `production`, `preview`, `review`), `freezedetect` hold scanner, `ebur128` true-peak loudness enforcement (`<= -1.0 dBFS`), black-frame check, exact caption word parity, and verified release packaging.
- `fonts/` — bundled open-source typography (`Barlow`, `Montserrat`, `Cinzel`, `CormorantGaramond`).

## Requirements

- Python `>= 3.12` + [`uv`](https://docs.astral.sh/uv/)
- `ffmpeg` & `ffprobe`
- Optional: **Blender** (`>= 4.2` / `5.x`) for 3D sequences, **Deepgram API key** (`DEEPGRAM_API_KEY` in `.env`) for final voice synthesis, and **Flow / Image-Gen MCP** for AI reconstructions.

## Quick Start

```sh
uv sync --locked
uv run pytest -v tools
```

Copy `template/` to `episodes/<slug>/`, follow `AGENTS.md`, build your preview offline first with `tools/studio.py`, then validate with `tools/gate.py` before rendering final masters and running `tools/deliver.py`.
