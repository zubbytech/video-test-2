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

## Painting coverage (Stage 4 v2)

Every sentence gets its own painting. `PIP_CUES` in `render_video.py` maps
`(beat, u_start, u_end, image, caption)`, and each window start is snapped to the
nearest detected **speech pause**, so cuts land on sentence boundaries in the
actual narration — not on arithmetic. 20 paintings, 89% of the 5:06 runtime has
a painting on screen; the remaining 11% is beat-boundary map/stat-pill beats.

| Beat | Sentence | Painting |
|---|---|---|
| hook | army of 260,000 | sepoy army on parade, c.1800 |
| hook | the workplace today | glass towers at blue hour |
| 1600 | Elizabeth signs the charter | candlelit charter chamber |
| 1600 | the Secret Committee | shuttered boardroom, sealed letters |
| 1600 | coins, treaties, wars | East Indiamen off the coast |
| 1914 | five dollars a day | assembly line, Highland Park |
| 1914 | the investigators | investigator at a kitchen door |
| 1927 | the songbook | sales rally, white shirts |
| 1927 | congregation, camps | company summer camp |
| Japan | calisthenics | factory courtyard, 8 a.m. |
| Japan | dormitories | company dormitory room |
| 1971 | Utilidors | service tunnel beneath the park |
| 1975 | the Saturday cheer | break-room chant at dawn |
| 1987 | wolf culture | boot-camp hall, Shenzhen |
| 1987 | the walled campus | replica European towers |
| 2020 | $5 trillion | towers at blue hour |
| 2021 | the union vote | community-hall vote |
| 2021 | half the company gone | empty open-plan office |
| legacy | empty buildings with a dress code | empty lobby, jacket on a chair |

## Known constraints

- 2 vCPU sandbox → ~60–110 ms per 1080p frame, i.e. ~10–17 min for the full 5-minute film.
- Zooms tighter than ~`span 26°` start to upscale the 5400x2700 master (soft coastlines).
- Territory shapes are modern Natural Earth polygons, so the 1800 East India Company
  footprint is period-approximate.
