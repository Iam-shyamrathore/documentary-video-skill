# When to change the picture

Study: [Vox, How the British failed India and Pakistan](https://www.youtube.com/watch?v=OIVPi0bvmtI).
This is an editing study, not a history source or permission to reuse the footage.
Open `episodes/norris-lake/work/vox-audit/index.html` locally. Left/right steps,
the menu jumps to 42 passages, and audio play follows the reference. Frame numbers
start at zero. The atlas contains graphic images of violence.

## What the frames establish

| Reference | Editorial decision | What to test on an original story |
|---|---|---|
| 00:05-00:39 | The ceremony is comprehensible before the explanation. The fast historical reverse ends on a negotiation photograph, not a date. | Let viewers see something they can interpret, then contradict their interpretation. For Akron: give the two jobs, show how close the teams were in age, then reveal housing was at stake. |
| 00:53-01:05; 08:38-08:50 | A map accumulates labels, clears them, then opens. Frames 1418-1430 go from paper to a fully readable phrase in about half a second. The closure at 12558-12568 removes the phrase, then restores the map. | Design the return when choosing the opening. Use a different device: one location for the NBA team, another for the hometown. At the end, remove the team label but keep the school in view. |
| 01:59-02:08 | Source at page scale, headline, then the body of a column. Each scale answers another question. The second mark wraps onto the next line rather than drawing a box through both. | Identify publication, let the reader locate the line, mark the exact words, leave enough time to read them. If the reader needs a second pass, extend the hold before slowing the stroke. |
| 02:21-02:38 | One portrait becomes two, then three. The third entry changes what the comparison means. This is a long composition with multiple discoveries. | Put Ohio and Florida headlines on opposing sides. Keep them both up; add the writer's own words as the third interpretation. |
| 02:51-03:17 | A leader's later position appears before his earlier statement. Either quotation alone would tell a thinner story. | Compare the return announcement to the passage defending the departure. Do not present it as an apology for leaving. |
| 03:33-03:51 | Footage, close speaker, full dais and a long crowd picture. Frames 5371-5528 hold the crowd for 6.59 seconds. | Alternate context and detail. Never mandate a new photograph every two seconds. Ask what someone can learn by searching this picture longer. |
| 03:51-04:38 | A location precedes consequences. Street photographs slow the pace. The negotiating table returns: people previously anonymous can now be identified. | Show the actual places and consequences before introducing captions. Do not manufacture an address or depict a proposed relocation as a completed trip. |
| 04:38-05:30 | Changing aspect ratio distinguishes source footage. A person follows the work associated with him. A newspaper map leads to cartography that can answer a different question. | Keep historical aspect ratios. For a decision, show the medium in which it was announced and which audience saw it. |
| 05:30-06:07 | Newspaper quotation, wartime footage, headlines and the table distinguish an official explanation from the narrator's argument. | Use a documented statement and separately credited reporting. A visual juxtaposition alone cannot prove motive. |
| 06:07-07:18 | Archival speakers take over. Celebration gives way to transport, paths across a map, then people experiencing that journey. | Use an interview only if it adds voice or evidence. Clear dialogue and music separately. Return from aggregate numbers to a concrete experience. |
| 07:20-08:28 | Two highlighted areas recede. The frame shifts to a new dispute. A succession of speakers and changing broadcast formats carry the passage of time. | Do not introduce a new location, number, subtitle and moving camera simultaneously. Carry one landmark through the change. |
| 08:28-09:20 | Rapid reverse, graphic resolution, then presenter and caveat at frame 12707. The afterword is about 30 seconds, separate from the main argument. | Resolve the story before the limitations note. Put uncertainties that would change a claim beside the claim itself. |

## A measured newspaper move

| Zero-based frame | Time | What changes |
|---:|---:|---|
| 2859 | 119.244 s | Broader newspaper page. |
| 2882 | 120.203 s | Headline crop. |
| 2897 | 120.829 s | First small visible patch of yellow. |
| 2909 | 121.330 s | Headline marker substantially complete. |
| 2971 | 123.915 s | Body text replaces the headline. |
| 2986 | 124.541 s | Second, wrapped highlight near its plateau. |
| 3081 | 128.503 s | New location. |

That is about 0.63 seconds for orientation, 0.50 for the first stroke and
2.59 to read the completed line. Not three seconds of marker animation.
Across the headline crop, tracking the page suggests a scale increase of about
8.6% (product of adjacent scale estimates, consensus above .55, excluding cut).
The emphasis moves with the page. This is the corrective to the old Norris
highlight: use DOM ranges or hand-verified scan polygons in source coordinates
and apply the same transform to the document and annotation.

## How to read the numbers

The source is the 854x480 AV1 copy, SHA-256
`0fd0a6a2471a4b51ad193dc2f31e032bebbf01be39e17b47960415b24094cde0`.
13,431 presentations at 24000/1001 fps; timestamps step by 1001 ticks on a
24,000 Hz clock. First PTS 0; last 560.142917 s. Duration 560.184625 s.
The 157 adjacent identical decoded images are separate from the 157 change
candidates. Those numbers happen to match. Neither is the number of assets.

`tools/frame_read.py` checks decoded frame count against presentation timestamps,
hashes every full BGR image, then calculates luma change, changed area,
saturation, yellow coverage and fitted feature motion at 320x180. A local peak
above 20 luma levels, 2.4x local median and low feature consensus is a review
flag. Flash, jump in scale and paper motion can trigger it. Slow dissolves and
changes inside a layout can be missed. Median gap between flags was 2.27 s;
middle half 1.12-4.64 s. Do not use it as an edit grid. Compare the roughly
0.46 s median gap inside 508.17-517.64 with the crowd hold.

Coverage: every frame processed and represented in 12 thumbnail matrices;
561 larger one-second views plus change and subsecond detail strips inspected.
This is not 13,431 independent full-resolution human readings. Sequence notes
are shared across the frames in each passage. The separate AAC track from
the same video decoded to 560.251 s of mono PCM. Levels are per-frame RMS,
not LUFS or speaker isolation. Machine transcription is navigation only.
The original Opus download gave a decoder warning and was not used for the reader.

Rebuild locally, from the studio root, with the existing source and WAV:

```sh
cd episodes/norris-lake/work/vox-audit
uv run python ../../../../tools/frame_read.py ../vox-reference.mp4 .
mkdir -p atlas
ffmpeg -v error -xerror -i ../vox-reference.mp4 -vf 'scale=320:180:flags=area,tile=10x10:nb_frames=100' -fps_mode passthrough -start_number 0 -q:v 3 atlas/%03d.jpg
uv run python make_reader.py
```

The images and audio stay local. Distribute the method, not the source atlas.
Use this study to form a hypothesis, then check it muted with a new viewer:
Which city is home? Which team was he returning to? Did he regret leaving?
If they confuse the answers, change the evidence or order before adding effects.
