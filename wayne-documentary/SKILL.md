---
name: wayne-documentary
description: WAYNE Documentary Studio - a guided pipeline that turns a story idea or a voiceover MP3 into a finished 1080p evidence-board documentary (16:9 or 9:16 Shorts) rendered in code - continuous camera over pinned photos, typed documents and maps, red strings and hand-drawn circles synced to the spoken words, year cards, stamps, silent-film 2D inserts, synthesized music and SFX, captions, thumbnail and YouTube upload package. Covers recent news, history, UFO/unexplained and tech/AI scandal stories from 60 seconds to 20 minutes, with fact-checked scripts. Use when the user says "use this skill", "use the WAYNE documentary skill", "make a documentary", "make an evidence-board video", "documentary like RealLifeLore/Fern", "animate this history script", "turn my voiceover into a documentary", "here is my voiceover", or uploads a voiceover for a documentary.
---

# WAYNE Documentary Studio

## Opening banner (always)
The very first line of your first reply after this skill is loaded or the user says "use this skill" must be exactly:

# **PIPELINE POWERED BY WAYNE**

Then go straight into Stage 1 (or the stage the user's input already reaches). No preamble.

## What's in the box
| Path | Role |
|---|---|
| `scripts/wdoc.py` | One CLI for everything: `doctor`, `new`, `timing`, `cue`, `grid`, `lint`, `stills`, `preview`, `render`, `sound`, `finish`, `qc`, `small`, `thumb`, `all` |
| `scripts/board.py` | Data-driven evidence-board renderer (reads `scene.json`; never edit per video) |
| `scripts/vintage.py` | Silent-film 2D inserts (street / sky / sea), driven by `scene.json` |
| `scripts/timing.py` | Word-level timestamps: faster-whisper, or silence + script fallback |
| `scripts/sound.py` | Music bed + SFX with automatic cues from the scene |
| `references/script-craft.md` | Topic menu, accuracy rules, word counts, story shape, voiceover settings – read before Stage 1 |
| `references/style-guide.md` | Visual grammar, beat recipes, themes, image rules, thumbnails – read before planning shots |
| `references/scene-spec.md` | Full `scene.json` reference – read before writing a scene |
| `references/youtube-package.md` | Upload package template – read at delivery |
| `examples/phoenix_lights/` | A complete, tested 50-second scene (wayne_violet theme, sky insert) |
| `examples/scene_template.json` | Starter scene |

## Setup (silently, before Stage 4; tell the user in one line if you install anything)
```bash
S=<this skill's folder>/scripts
python3 $S/wdoc.py doctor
```
If numpy / OpenCV / Pillow are missing, make a private environment and use its Python for every command:
```bash
python3 -m venv ~/.wayne-doc/venv && ~/.wayne-doc/venv/bin/pip install -q numpy opencv-python-headless pillow
~/.wayne-doc/venv/bin/pip install -q faster-whisper || ~/.wayne-doc/venv/bin/pip install -q --no-deps faster-whisper ctranslate2 tokenizers huggingface_hub tqdm
```
(PyAV often fails to build on new Pythons; the second line skips it – timing decodes audio with ffmpeg.)
ffmpeg is required. In a cloud/chat sandbox use whatever Python works there; fonts are found automatically on
macOS, Linux and Windows. Projects live in `./documentaries/<slug>/` under the current folder.

## Chat workspaces (Gemini Task, ChatGPT, Claude.ai, any hosted sandbox)
These run each command with a time limit and little memory, and a hung command looks like an endless spinner to the
user. When you are not on the user's own computer:
- Run each build step as its **own command** and report its output: `render`, then `sound`, then `finish`, then
  `qc`, then `thumb`. Never use `all`, never chain steps with `&&`, never run anything in the background.
- `render` picks a safe worker count from the CPUs and memory the workspace really has (`doctor` shows it). If a
  render fails or times out, re-run only `render <proj> --workers 2` (or `--workers 1`).
- Videos over 3 minutes: render with `--preview` first only if the user asks; otherwise warn them of the time.
- As soon as `qc` passes, **give the user the video first**: run `wdoc.py small <proj>` and offer `out/final_small.mp4`
  (720p, ≤ 25 MB) plus `out/final.mp4`. Then do the thumbnail and upload package.
- If any step makes no progress for 10 minutes, stop it, tell the user in one line, and retry with fewer workers.

## Guided workflow
Follow the stages in order. If the user arrives with a later-stage input (a script, a voiceover MP3), jump to that stage.
Wait for the user's choice at the end of Stages 1, 2 and 3. From Stage 4 on, run on autopilot and only stop for real blockers.

### Stage 1 – Banner + topic menu
Read `references/script-craft.md`. Search the web for the recent section. Present four sections of five titles:
**Breaking & Recent**, **History's Turning Points**, **UFOs & the Unexplained**, **Tech, AI & Money Scandals** –
each title with its one-line hook. End with: pick a number, paste a link, or name your own story.

### Stage 2 – Length, format, look (one message)
Ask, with defaults so a one-word answer works:
- **Length:** 60 s · 3 min · 5 min · 10 min · 20 min · custom (60 s–20 min)
- **Format:** 16:9 YouTube (default) or 9:16 Shorts (≤ 2:50, captions on)
- **Look:** your recommended theme for this story + `wayne_violet` (WAYNE signature) – one line each
Do not write the script until the length is confirmed.

### Stage 3 – Research, story details, clean voiceover script
Research properly (multiple sources; dates; names). Apply the accuracy rules – allegations stay allegations, nothing invented.
Deliver, in this order: **Story details** (figures, timeline, places, turning points), **Sources**, **Beat plan** table,
**Asset list**, the **Clean voiceover script** as one blockquote with no tags or beats (word count stated, ~150 wpm),
and optionally an **ElevenLabs v3 tagged version**. Then ask for the voiceover MP3 (or offer to generate it with a
connected ElevenLabs tool after confirming credits) and any real photos of the people involved.

### Stage 4 – Build the documentary (autopilot)
1. **Project:** `wdoc.py new documentaries/<slug> --theme <theme> --format <fmt>`. Save the voiceover as `vo.mp3` and the
   clean script as `script.txt`. Put images in `assets/`.
2. **Timing:** `wdoc.py timing <proj>` → `words.json`. Check `timing.json` (method, words/s).
3. **Assets:** use the user's photos. Generate the rest with the connected image tool (places, objects, maps, evidence,
   scenes – archival-photo or engraving style, no text). Real people without a usable photo → `silhouette` cards.
   Documents, telegrams, clippings and logs are drawn by the engine from researched text. For a map run
   `wdoc.py grid assets/map.jpg`, look at the grid image and read exact pixel coordinates for every pin.
4. **Scene:** read `references/style-guide.md` and `references/scene-spec.md`. Write `scene.json` with every time as a
   spoken-word cue (`"@princip+0.2"`). Hit the density targets in the style guide. Use `wdoc.py cue <proj> "phrase"`
   when a word is spoken more than once. Plan one vintage insert for the dramatic unphotographed moment (6–12 s).
5. **Lint:** `wdoc.py lint <proj>` until it says OK (fix unresolved/ambiguous cues, cards off-world, crowded camera).
6. **Visual QC loop (mandatory):** `wdoc.py stills <proj>` renders a still after every beat and mark into
   `out/contact_sheet.jpg`. Open it and inspect every tile: circles and underlines on their text, strings ending on
   card edges (not faces or headlines), tags not covering faces/headlines/other tags, stamps in clear space, overlays
   readable, nothing cropped. Fix `scene.json` and repeat until every tile is clean. Use `stills <proj> t1,t2 --full`
   for a full-resolution close look.
7. **Render:** on the user's own computer, `wdoc.py all <proj>` (render → sound bed → mix to −14 LUFS → QC; prints
   `== n/4 ==` as it goes). In a chat workspace, run the steps one at a time instead (see above). Tell the user the
   estimate first: ≈6 min per minute of video on 8 cores at 1080p, longer on small workspaces. Optional quick look:
   `wdoc.py preview <proj>`.
8. **QC:** read `out/qc.txt` and look at `out/final_sheet.jpg`. Duration must match the voiceover, loudness −14 ±1.5 LUFS,
   no unexpected black or frozen stretches. Fix and re-run the failing step only.

### Stage 5 – Delivery
1. `out/final.mp4` (H.264/AAC, CRF 24, faststart). In a chat workspace, deliver it right after QC, with
   `out/final_small.mp4` from `wdoc.py small <proj>` in case the full file is too big to download.
2. Thumbnails: a documentary-look one with `wdoc.py thumb <proj> <t> "HEADLINE" --accent-word WORD`, and offer a
   WAYNE-palette hero thumbnail from the image model (see style guide §6). 1280x720 JPG under 2 MB.
3. Upload package per `references/youtube-package.md` (titles, description with chapters and sources, tags, pinned comment).
4. Offer the 9:16 Shorts cut: copy the project, set `"format": "9:16"` (captions turn on), re-run `stills` and `all`.
Finish with the file paths and one line on what to check when watching.

## Core rules
- Accuracy first: researched facts only, sources listed, allegations attributed. If something can't be verified, say so.
- Real people are never shown with generated photorealistic faces. User photos, rightful archive photos, or silhouettes.
- One continuous camera; the only world changes are the iris into/out of inserts and the glitch into the end title.
- The accent colour means something every time it appears. One or two stamps per video at most.
- Every mark is cued to its spoken word; never place marks by eyeballing seconds.
- Non-graphic violence: flashes, smoke, silhouettes, intertitles.
- Never skip the contact-sheet inspection before the full render.
- If a tool or render fails, read the error, fix the cause, re-run only that step, and tell the user in one line.
