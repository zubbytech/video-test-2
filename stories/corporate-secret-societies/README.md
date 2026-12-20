# Bizarre Corporate Workplaces That Operate Like Secret Societies

5-minute relief-map documentary, 1920x1080 @ 30 fps, chronological 1600 → today.
Produced with the `viral-documentary-style-ai-with-shane` skill.

## Files

| File | What it is |
|---|---|
| `script.md` | Human-readable timed script: timecode, VO text, camera move, visuals, SFX per beat |
| `story.json` | Same beats, machine-readable (ids, provisional timings, cue notes) |
| `assemble_audio.py` | Stage 4a — concatenates the 10 narration clips, locks beat in/out from the real audio, mixes orchestral bed + event-matched SFX |
| `render_video.py` | Stage 4b — map cut: spline camera, territory fills, portraits, PiP paintings, year pill, stamps, arrows |
| `render_cinematic.py` | Stage 4c — **the delivered cut**: full-frame paintings, a camera move inside every shot, cuts snapped to speech pauses, dissolves / dips / reframes, one filmic finish over the whole film |

## Reproduce

```bash
./setup.sh --build-map                                    # deps + relief cache
python3 stories/corporate-secret-societies/assemble_audio.py
python3 stories/corporate-secret-societies/render_cinematic.py --preview 0 66   # 66 s proof
python3 stories/corporate-secret-societies/render_cinematic.py --full           # delivered film
```

`render_video.py` is the earlier map-and-PiP cut and still runs, but the delivered
file comes from `render_cinematic.py`.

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

## The cinematic cut (Stage 4c)

The map-and-PiP version passed review but still read as a slideshow, so the
delivery build throws the paintings full-frame and directs them.

**Shot grammar.** One shot per sentence, 24 shots, each with a camera move baked
into it: dolly push, pull-back reveal, truck left/right, tilt, diagonal drift.
No stills, no zoom-and-hold. Moves are deliberately gentle (8-16% scale travel
over the shot) — prestige-documentary pacing, not a thriller.

**Cuts land on speech.** Every shot boundary is snapped to the nearest detected
speech pause (`timings.json: pauses`, ±1.3 s) at load time, so the picture
changes when the sentence changes. Three long scenes are covered by a *reframe*:
two shots on the same painting at different crops, cut on a pause (fleet 47-65 s,
utilidors 146-169 s, empty office 252-276 s, final lobby 276-306 s).

**Transitions.** Hard cuts carry the rhythm; dissolves (18-24 f) mark era changes,
dips-to-black (14-16 f) mark chapter turns, and the film opens from black and
closes on a card.

**One photographic finish.** Every frame — paintings alike — goes through the
same pipeline: per-channel grade LUT (teal-shadow / warm-highlight), an 7%
filmic S-curve, animated film grain, radial vignette. That is what makes 20
separately generated paintings read as one film instead of a slideshow.

**Type.** Tracked Inter: centred opening title over a soft scrim, chapter label
top-left at each era, per-shot caption bottom-left (place · date), four kinetic
fact cards, closing card. Nothing covers a face.

**No map inserts in this cut.** The flat vector relief map broke the painterly
illusion next to the paintings, so the two map inserts from the earlier build
were replaced by reframed painting shots; the map renderer stays available in
`render_video.py`.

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
