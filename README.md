# Documentary Video Skill — Claude Code & Codex Video Studio

An open-source agent skill (`SKILL.md`) and modular Python filmmaking toolkit that lets **Claude Code**, **OpenAI Codex**, **Antigravity**, or any coding agent research, script, animate, voice, verify, and ship **documentary-style videos** end-to-end.

## Install as an Agent Skill

```sh
npx skills add Iam-shyamrathore/documentary-video-skill
```

Or clone and link into your agent's skills folder (`~/.claude/skills/documentary-video-skill`, `~/.codex/skills/documentary-video-skill`, or `~/.agents/skills/documentary-video-skill`).

## Capabilities Included

| Module | Documentary Capability |
| --- | --- |
| `tools/studio.py` | 30 fps textured ink/paper canvases, typography (`Barlow`, `Montserrat`, `Cinzel`, `CormorantGaramond`), easing curves, free macOS `say_scratch` offline timing, sentence-aligned `English.srt` (`build_srt`), and H.264 + AAC + ALAC + `mov_text` export (`encode_mp4`). |
| `tools/maps.py` | Web Mercator projection (`merc`), Terrarium RGB terrain elevation (`terrarium_elevation`), directional `hillshade`, dark-teal map grading, animated parabolic route curves (`route_arc`), pulsing pins (`draw_pin`), and tile caching. |
| `tools/blender_stage.py` | Headless Blender 4.x/5.x `EEVEE` raytracing & `CYCLES` Metal GPU + `AgX` configuration, camera targeting, alternating-track NLA action crossfading (`ensure_nla_sequence`), emission drivers, and resume-safe PNG rendering. |
| `tools/flow.py` | Structured center-75% shot spec builder with explicit credit caps and SHA-256 asset registration for Flow, Veo, Imagen, or image-gen MCP tools. |
| `tools/commons_tool.py` & `tools/b2n_render.py` | Rate-limited Wikimedia Commons archival search/download plus Ken Burns & B&W-to-color documentary renderer. |
| `tools/voice.py` | Deepgram TTS wrapper with `.request` / `.verified` receipts to prevent duplicate charges. |
| `tools/gate.py` & `tools/hold_audit.py` | Fail-closed quality gates (`topic -> package -> production -> preview -> review`), FFmpeg `freezedetect` hold scanner, `ebur128` true-peak check (`<= -1.0 dBFS`), black-frame check, and word-for-word caption parity. |
| `tools/deliver.py` | Clean final bundle exporter (`Video.mp4`, `English.srt`, `Script.txt`, `Credits.md`, `sha256.txt`). |

## Requirements

- Python `>= 3.12` + [`uv`](https://docs.astral.sh/uv/)
- `ffmpeg` & `ffprobe`
- Optional: **Blender** (`>= 4.2` / `5.x`) for 3D renders, **Deepgram API key** (`DEEPGRAM_API_KEY` in `.env`) for final TTS voiceover, and **Flow / Image-Gen MCP** for AI reconstructions.

## Quick Start

```sh
uv sync --locked
uv run pytest -v tools
```

Copy `template/` to `episodes/<slug>/` and follow [`SKILL.md`](SKILL.md) / [`AGENTS.md`](AGENTS.md) to produce your first documentary episode.
