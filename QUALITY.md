# Documentary Video Skill — Quality Bar

Every finished documentary episode must pass both human visual inspection and `tools/gate.py review`:

1. **Story & Clarity**
   - Hook in line 1 (`opening`), turn cleanly in the middle (`turn`), resolve honestly in the final third (`payoff`).
   - Accessible everyday language—anyone unfamiliar with the topic or jargon should follow every beat effortlessly.
   - Cite at least two independent domains in `topic.json`; never invent quotes, dialogue, or sources.

2. **Visual Motion & Design**
   - Continuous 30 fps element motion—never hold a frozen still or lazy Ken Burns zoom across dead air (`hold_audit.py` flags >1.5s frozen spans).
   - Use the cohesive palette (`INK #0A1921`, `PAPER #F6EFE0`, `GOLD #FFC854`, `TEAL #2E9E8F`, `RUST #D9533D`) from `tools/studio.py` and bundled typefaces in `fonts/`.
   - Keep frames free of card-box UI clutter, overlapping labels, or generic pill tags.
   - Inspect contact sheets spaced across early/mid/late beats visually before final export.

3. **Audio & Subtitles**
   - Offline `say_scratch` timing first; pay Deepgram (`tools/voice.py`) only after `package --prepare-jordan` passes.
   - Never re-run a failed `.request` take without first checking provider logs.
   - Clean 48 kHz AAC mix + optional ALAC voice stem, true peak `<= -1.0 dBFS`, no audible clipping.
   - Embedded `mov_text` subtitles wrapped cleanly to 1–2 lines, matching `script.txt` word-for-word.

4. **Technical Verification**
   - `1280x720` or `1920x1080` H.264 MP4 (`>= 24 fps`, `+faststart`), zero unintended black frames (`>= 0.25s`).
   - `uv run pytest -q tools` passes before shipping or pushing.
