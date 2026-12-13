# History Studio: the hidden business of everyday things

Open `delivery/Episode 001 - TV Remote Buttons` for the selected branded cut.
Production files live under `episodes/remote-branded` and logo files in `brand`.
Do not regenerate the narration.

### Restoring Episode 001 from a private GitHub clone

Git excludes the two large video files. Once the `episode-001` release
is available, run these commands from the clone root with authenticated `gh`:

```sh
gh release download episode-001 -p Video.mp4 -D "delivery/Episode 001 - TV Remote Buttons"
gh release download episode-001 -p review.mp4 -D episodes/remote-branded/production/natural
shasum -a 256 -c episode-001.sha256
```

For another IDE, copy the studio root, including `reference/remote-edit`
(test fixtures and comparison clips), `research`, `tools`, `template`,
`brand`, `fonts`, `episodes/remote-branded` and `delivery`. Exclude `.env`,
`.venv` and caches. Use `uv sync --locked` then `uv run pytest -q tools`.
Rebuilding the picture requires Node, Chrome, FFmpeg and the draft's local
Three.js and Playwright Core. If dependencies were excluded, restore them
with `npm ci` inside `episodes/remote-branded/draft` in a fresh copy.
The numbered delivery folder alone is sufficient for playback, not editing.

For each future episode fill in `template/upload.json` in the episode folder.
Use a unique positive number, a short folder label and one source label per
topic source in order. Keep the selected JPEG at `thumbnails/Selected.jpg`.
Run `uv run python tools/deliver.py episodes/<slug>` from the studio root.
This checks the review master and creates one numbered handoff with Video.mp4
(picture and full mix only), Thumbnail.jpg, English.srt, YouTube.txt, Script.txt,
Sources.md and Credits.md. It never replaces an existing handoff or publishes.
Review the upload metadata and complete release approvals separately.

## Quality gates

From this folder, run `uv run pytest -q tools`. Run the stage appropriate
to the assignment. A failed command means STOP at that stage. Review files
can still be shared as drafts. Example:

```sh
P=episodes/remote-branded
uv run python tools/gate.py "$P" topic
uv run python tools/gate.py "$P" package
# Stop here on the supplied candidate. Next commands require actual approvals and media.
uv run python tools/gate.py "$P" production
uv run python tools/gate.py "$P" review
uv run python tools/gate.py "$P" release
uv run python tools/gate.py "$P" results
```

1. Topic: copy template/idea.json to the episode as topic.json. A working
   title, object, lane and question suffice. No proof or source links needed.
   A passing idea check means "investigate," not "confirmed."
2. Package: expand topic.json using template/topic.json. Choose products,
   retail or services. Read NEXT.md and PITCH.md. Supply three real IDs across at least two channels,
   two above baseline and one below. The gate recalculates them from dated
   .psv files, not a writer's score. Check topical relevance and independence
   yourself. Use local sources with exact locators where possible. No income
   promised; cash plus labor is an estimate in USD, never a spending permit.
   Copy template/package.json. Script is plain text, one beat per
   line without timecodes. One source-mapped visual change per beat, not just
   a summary of the speech. Copy exact opening, turn and payoff
   passages. Write the first title for this script. Verify the other two
   promises manually before testing. Two domains do not establish independence.
3. Production: use `template/commission.json` only with actual producer
   permission. Bind the package hash printed in step 2, reviewer, evidence
   file, decision `approved`, model and authorized character cap. Split the
   script into `production/lines/001.txt` onward, one nonempty line per file:
   `uv run python tools/gate.py "$P" package --prepare-lines` (offline).
   Don't edit lines independently. The gate checks scope; use the voice CLI
   below for each approved line. If a .request exists without a .verified
   receipt, reconcile the provider charge and original response with the
   producer before any retry. Flow is optional and separately authorized.
4. Review: use `production/jordan/001.wav` onward with verification receipts,
   mono 48 kHz 16-bit originals. `production/natural` needs Jordan-aligned.wav
   with only silent gaps added, English.srt with the same spoken words as the
   commissioned script, and shots.json containing arrays
   `[beat,name,startFrame,frameCount]` from zero. Set actual take and chapter
   counts. Every spoken beat number must occur in shots.json. Supply Credits.md
   inside production/natural and assets.json at episode root, one entry per
   shot, listing all assets including sound, score and footage. File and proof
   paths are episode-relative. Use `original`, `archive` or `illustration`,
   with disclosure for illustration. Include SHA-256 of each file. Rights may
   be pending for private review. Deliver H.264, default AAC mix, original ALAC and mov_text. The gate
   decodes the movie and writes gate-report.json beside it. Inspect every hold
   including credits. The detector misses slow decorative movement; inspect every
   scene transition, geography label, claim, and actual moving clip independently.
   Compare the default mix with the solo track by ear. A passing gate checks
   structure and media, not truth, emotional quality or third-party rights.
5. Release: require cleared assets and nonempty proof for each. Rerun review
   after any ledger change. Only the producer supplies `producer-review.json`.
   Bind `sha256` and `package_sha256` from the report. Each of `rights`, `facts`,
   `phone`, `headphones`, `story`, `approval` must be an object with `decision`
   set to `approved`, `reviewer` name, and `evidence` file relative to the episode.
   `holds` maps every start-second string from the report to an editorial reason.
   If a hold is unintentional fix the shot instead. Confirm actual authorization
   outside the file; it is an audit record, not a cryptographic signature.

6. Results: after authorized publication, enter cumulative days 7 and 28 in
   results.json, with local Analytics evidence, ISO publication date, video
   ID, cut hash, USD costs, net YouTube revenue and separate sponsorship.
   Never enter invented metrics. A non-monetized window with zero YouTube
   revenue has unknown RPM, not a measured zero bid. Choose repeat, rework
   or retire and explain the decision. Do not overwrite an earlier snapshot.

These are local process checks, not access controls. They cannot authenticate a
human review, authorize an API, or stop a separate program ignoring these rules.
The portable kit includes the research report, comparison data and links, not
private transcripts, third-party media, live analytics or approvals.

Open this folder and tell the agent: "Read AGENTS.md and tasks/todo.md. Resume
from the last verified step." Copy the folder without .venv, caches or credentials.
An IDE needs local command execution and MCP for Flow. Accounts do not travel.

## Setup

Install uv, FFmpeg including ffprobe, Node 22+, Chrome and whisper.cpp
(whisper-cli; Flow downloads its speech model on first transcription).
From this folder run `uv sync --locked` and `uv run pytest -q`.

If Flow is not already registered, install the [server](https://github.com/GTAI-1/flow-mcp)
on the same computer. Tested revision:

```sh
git clone https://github.com/GTAI-1/flow-mcp.git ../flow-mcp
git -C ../flow-mcp switch --detach 25be19999742534bd3a066202f86e22acac8ddc7
npm --prefix ../flow-mcp ci --ignore-scripts
npm --prefix ../flow-mcp run build
npm --prefix ../flow-mcp run login
```

Register stdio server `flow` with command `node` and a single argument:
the absolute path to `../flow-mcp/dist/index.js`. Sign in manually in its
Chrome window and open a project. Confirm `flow_status` reports both flags true.

## Voice

Use the IDE secret environment for `DEEPGRAM_API_KEY` or set it in the
calling terminal. Never share the key in chat. For a local-only file, use
`.env` with `DEEPGRAM_API_KEY=` followed by the value and restrict file access.
Use `uv run --env-file .env python ...` in that case. Exclude .env from copies.

```sh
uv run python tools/voice.py template/audition.txt episodes/auditions/jordan.wav
```

Default is a character count, not speech. For an approved commissioned line:
`uv run python tools/voice.py "$P/production/lines/001.txt" "$P/production/jordan/001.wav" --generate`.
This rechecks production before sending. Never send the audition as a paid line.
The audition text is fictional. [Voice catalog](https://developers.deepgram.com/docs/flux-tts/voices)
and [batch API](https://developers.deepgram.com/docs/flux-tts/batch).

## Edit

Copy `template` once per story. Replace its timeline, using seconds with no
overlaps or gaps. See `episodes/check` for a synthetic mixed-media test.
Photo `img` resolves to `color/NAME.png` or `img/NAME.jpg`. Video `clip`
resolves to `clips/NAME.mp4` (optional `offset` in seconds, constant frame rate,
center crop, silent). Map shots need an episode-local `maps/world.jpg` (2:1
equirectangular). Prepare a narration-led `audio/mix.wav` matching the timeline.

```sh
P=episodes/check
uv run python tools/b2n_render.py "$P" preview 0.6 1.5 2.5
uv run python tools/b2n_render.py "$P"
ffmpeg -n -i "$P/out/video_noaudio.mp4" -i "$P/audio/test.wav" -c:v copy -c:a aac -b:a 256k -movflags +faststart "$P/out/proof.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,duration "$P/out/proof.mp4"
```

This proof is not a release master. For a complete container example including
captions, chapters and the second audio track, see tools/test_studio.py.
