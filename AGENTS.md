# Everyday business documentary desk

Producer rule: curiosity comes before confirmation. Brainstorm, shortlist
and investigate an observation, suspicion, anecdote or unanswered question
even with no sources yet. Don't stop to ask the producer for proof or reject
a good idea because the answer is uncertain. A failed hypothesis or a missing
number can itself be the payoff. Distinguish evidence, inference and open
questions in the finished story; never promote a guess to a fact.

## Required checkpoints (any editor or model)

Read PITCH.md before choosing the topic. Use NEXT.md and research/economics/report.md.
Run `uv run python tools/gate.py episodes/<slug> STAGE` in this order:
topic -> package -> production -> review -> release -> results. Follow README.md.
Every later check reruns prerequisites; run production BEFORE spending or rendering.
Use only tools/voice.py for new paid takes. Fix failures upstream and rerun.
If blocked, leave a private draft and name the failing gate. Never lower a
threshold, invent a review, or fill in producer approval to pass a check.
Require `release` plus explicit human authorization before calling a film
cleared. This workflow never publishes. Keep the 57-take pilot as an example,
not a required length. Use project-relative paths for all new episodes.

Active cut: `episodes/remote-branded/brief.md`. Give every completed edit
its own numbered folder in `delivery/` using `tools/deliver.py` and the
episode's `upload.json`. Keep drafts and production files out of that folder.
This does not approve release. Open with a concrete viewer
action or familiar problem, reveal the surprise promptly, then demonstrate
how it works. People, not companies, are the point of view. See PITCH.md
for the read-through and edit checks. English-language
documentaries for a broad audience about the hidden business of everyday
products, shopping and services. Exclude sports and athlete profiles.
Do not revive the legacy pitch list. LeBron and Norris are historical technical
references only, neither a commission nor a requirement in the portable kit.

Start here in any agentic editor. Read QUALITY.md before working, README.md for
commands and tasks/todo.md plus the active episode's brief.md for handoff.
Apply the quality rules at each stage and update them before handing off.
The original reference/SKILL.md supplies the editing recipe.
Use this project brief instead of its provider, licensing and default length advice.
Do not install packages globally from the reference or overwrite customized tools.

## Editorial sequence

1. Brainstorm before production. Maintain 40 distinct pitches across products,
   retail and services. Start from a decision that ordinary viewers recognize.
   Ask whether an unseen payment affects choice. For each, give a title and
   question. Rank five for surprise, human stakes, evidence, visual access and
   modern relevance (1-5 each). Include a research question or source lead and opening image
   for each finalist. Do not present guesses as viewer data. Let the user pick.
2. Agree runtime and format. Copy template to episodes/<slug>. Maintain brief.md
   there across sessions. Locate a primary record and independent context;
   record exact page, item ID or timecode for each important claim. Verify dates,
   names, geography and quotations. Attribute contested accounts. No invented
   dialogue or inner thoughts. Check rights on each item, even in federal collections.
3. Open on a revealing detail, widen to the stakes, follow the turning point,
   then return to that detail with new meaning. Write for the ear, about 135-150
   words/minute initially. Review the sourced script before synthesizing it.
4. Use the producer's chosen narrator, Deepgram Jordan (`flux-jordan-en`),
   with default speed and expressivity.
   Do not repeat casting unless requested. Check names and dates for each episode.
   Generate by paragraph or scene;
   time the edit to the measured voice, not the word estimate.
5. Prefer authentic records for evidence. Use Flow MCP for generated stills and
   clips. Check flow_status first; stop on a session hint. Plan one shot per
   scene, including period, location, documented details, subject action, lens,
   one camera move and light. Keep important details in the center 75% vertically
   for letterboxing. Start with a keyframe: flow_generate, type image, aspect_ratio
   16:9, max_credits 0, variants 1, retries 0. For video quote total first and
   set per-shot caps. Obtain approval before billable runs or retries. Track IDs
   and poll flow_wait, never resubmit a pending job. Copy outputs into the episode.
   Label realistic reconstructions on screen and in credits. Never substitute a
   synthetic record for a real one. Check clothing, architecture and motion.
6. Use restrained pushes on photos, maps only to explain geography, and date
   cards at real transitions. Keep subtitles to two lines, proof names against
   the script. Mix licensed music below narration; check on headphones and phone.
   Inspect every cut and the full export for gaps, anachronisms, caption timing,
   clipping and a complete last sentence. Deliver MP4, transcript, credits and
   source ledger. Do not publish automatically.
7. After pilot approval, put the chosen settings and example timestamps here.
   Keep the approved timeline and representative frames for the next editor.
   Until then the template is a technical starting point, not a quality benchmark.

If the old pilot archive is available, see episodes/norris-lake/REBUILD.md.
Use its V2 instructions. The approved visual reference is the Esco study,
not the old first chapter. Preserve the Jordan voice and P3 design direction;
the complete V2 film and its mix are review candidates, not producer-approved.
The pilot uses cut.json rather than the template timeline. Start with an
editorial reason for each motion shot. Get the producer's explicit Flow video
budget before submitting. Never carry that budget into another episode.
