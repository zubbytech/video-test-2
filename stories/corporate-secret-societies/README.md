# Bizarre Corporate Workplaces That Operate Like Secret Societies

5-minute relief-map documentary, 1920x1080 @ 30 fps, chronological 1600 → today.
Produced with the `viral-documentary-style-ai-with-shane` skill.

## Files

| File | What it is |
|---|---|
| `script.md` | Human-readable timed script: timecode, VO text, camera move, visuals, SFX per beat |
| `story.json` | Same beats, machine-readable (ids, provisional timings, cue notes) |
| `assemble_audio.py` | Stage 4a — concatenates the 10 narration clips, locks beat in/out from the real audio, mixes orchestral bed + event-matched SFX |
| `render_video.py` | Stage 4b — 1920x1080 @ 30 fps renderer: spline camera, territory fills, portraits, PiP, year pill, stamps, arrows |

## Reproduce

```bash
./setup.sh --build-map                                    # deps + relief cache
python3 stories/corporate-secret-societies/assemble_audio.py
python3 stories/corporate-secret-societies/render_video.py --preview 30 12   # quick slice
python3 stories/corporate-secret-societies/render_video.py --full            # full film + mux + QA
```

Outputs land in `build/`:
`build/audio/voiceover.mp3`, `build/audio/mix.wav`, `build/audio/timings.json`,
`build/video_noaudio.mp4`, `build/corporate-secret-societies.mp4`, `build/qa.jpg`.

## How the visuals map to the narration

- **Beat timings come from the audio**, not the script: `assemble_audio.py` records each
  beat's exact start/duration after concatenation (10 clips + 0.5 s gaps), and
  `render_video.py` drives every overlay from `timings.json`. Re-record the VO with
  different pacing and the visuals follow automatically.
- **Territory fills are cultural footprints, not borders**: the East India Company
  spread (India/Bangladesh/Pakistan/Sri Lanka/Myanmar), the US footprint for
  Ford and IBM, Japan for the company-household beat, China for Huawei. Screen-space
  white outlines stay 2 px at every zoom level.
- **SFX are event-matched only** (style bible rule): clockwork ticks under the
  1600→1800 year roll, stamp thuds on every red X, lock clunks on the Utilidors and the
  entity list, war drum on "wolf culture", coins on dividends, bells on songbook and
  final resolve. 87 events, all logged in `build/audio/timings.json`.
- **No fictional on-screen people**: the three portrait cards are historical figures
  (Ford, Watson, Matsushita); Huawei is represented by its map footprint and the
  Shenzhen tag rather than a portrait of a living executive.

## Known constraints

- 2 vCPU sandbox → ~60–110 ms per 1080p frame, i.e. ~10–17 min for the full 5-minute film.
- Zooms tighter than ~`span 26°` start to upscale the 5400x2700 master (soft coastlines).
- Territory shapes are modern Natural Earth polygons, so the 1800 East India Company
  footprint is period-approximate.
