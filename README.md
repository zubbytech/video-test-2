# video-test-2 — Viral Documentary Style pipeline

Repo for the **`viral-documentary-style-ai-with-shane`** skill: 16:9 Full-HD
(1920x1080 @ 30 fps) 3D embossed relief-map historical documentaries, rendered
1-to-1 against an uploaded voiceover MP3.

The environment is installed and verified end-to-end here (see
`build/smoke/smoke.mp4` + `build/smoke/qa_contact_sheet.jpg`).

## What is installed

| Piece | Where | Notes |
|---|---|---|
| Skill package | `skills/viral-documentary-style-ai-with-shane/` | `SKILL.md`, `references/style-bible.md`, `scripts/{map_engine,audio_engine}.py` |
| Python stack | system site-packages | numpy, scipy, opencv-python-headless, pillow, pydub, geopandas 0.14.4, imageio-ffmpeg |
| ffmpeg / ffprobe | `bin/ffmpeg`, `bin/ffprobe` | static ffmpeg 9.0.2 from the `imageio-ffmpeg` wheel (no root / no apt), plus a python `ffprobe` shim implementing the `-of json -show_streams` contract pydub needs |
| Inter fonts | `fonts/` | Inter v3.19 static OTFs (Black Italic, Bold, ExtraBold, …) — `map_engine.py` now resolves them from here instead of `/usr/share/fonts` |
| Country polygons | geopandas 0.14.4 | `naturalearth_lowres`, 176 countries (Antarctica dropped at build time) |
| Relief master cache | `build/cache/relief_world.npz` | 5400x2700 Chaikin-smoothed + ridged hillshade, built in ~2 s, 102 MB, gitignored |
| Compositor + helpers | `tools/` | `render_core.py`, `build_map_cache.py`, `smoke_test.py` |

## Delivered film

**`deliverables/bizarre-corporate-workplaces-1080p.mp4`** — 5:06, 1920x1080 @ 30 fps,
H.264 CRF 23 + AAC 192k (68 MB, committed because sandbox resets do not persist ignored
build dirs). Contact sheet: `deliverables/qa-contact-sheet.jpg`. Story sources live in
`stories/corporate-secret-societies/`.

## Install / re-install

```bash
./setup.sh              # deps + ffmpeg shims + fonts + verification
./setup.sh --build-map  # also build the relief master cache
source env.sh           # puts bin/ on PATH, sets DOC_FONT_DIR
```

Everything is idempotent; a fresh sandbox only needs `./setup.sh`.

## Verify the pipeline

```bash
python3 tools/smoke_test.py
```

Runs the full chain on a synthetic 6 s voiceover: pause detection →
orchestral bed + event-matched SFX mix → 180 frames of animated relief map with
territories, screen-space white borders, title and gold year pill → H.264/AAC mux.

Observed in this sandbox (2 vCPU / 3 GB): **~150 ms per 1080p frame**, i.e.
a 3-minute video ≈ 13–15 min of render, a 5-minute video ≈ 25 min.

| Output | Path |
|---|---|
| Final muxed clip | `build/smoke/smoke.mp4` |
| 3x3 visual QA sheet | `build/smoke/qa_contact_sheet.jpg` |
| Mixed audio stem | `build/smoke/mix.wav` |

## Production workflow (skill stages)

1. **Stage 1** — 10 viral titles, user picks one.
2. **Stage 2** — duration (1:30 / 3 / 5 / 10 min) + voiceover language.
3. **Stage 3** — ~145 wpm timed script; user records/uploads the MP3.
4. **Stage 4** — `audio_engine.detect_speech_pauses()` locks every beat to the
   spoken timeline, image assets are generated (2 portrait cards, 2–4 PiP
   paintings), audio is mixed, frames are rendered, QA sheet inspected, MP4 delivered.

Drop the voiceover at `assets/vo/<name>.mp3` (or upload it in chat) and the
per-video story module drives `tools/render_core.py`.

## Known limits of this sandbox

- **2 vCPU / 3 GB RAM**: render is single-process here; `map_engine`'s
  multi-core chunk rendering has little to gain, so we stream frames straight
  into ffmpeg instead of 1080p PNG chunks.
- **Master resolution caps zoom**: below ~`span = 30°` the 5400x2700 master is
  upsampled (soft coastlines). Stay at macro/regional zooms, or rebuild the
  master larger for a tactical close-up shot.
- **Territories are modern-country polygons**: historical empires are assembled
  from Natural Earth countries, so borders are period-approximate, not surveyed.
  Custom polygons can be dropped into `TerritoryPainter` if exact borders matter.
- No root: no apt, no system ffprobe, no `/usr/share/fonts` writes — hence the
  shims and repo-local font directory.
