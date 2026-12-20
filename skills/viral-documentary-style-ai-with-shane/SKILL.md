---
name: viral-documentary-style-ai-with-shane
description: End-to-end 16:9 Full HD (1920x1080, 30 FPS) 3D embossed relief-map historical documentary video generator. Pitches 10 viral story titles, writes a timed voiceover script for the chosen duration, and renders a broadcast-grade animated map documentary synced 1-to-1 to the user's uploaded MP3 with smooth spline camera motion, portrait cards, rounded historical PiP paintings, troop clusters, miniature fortresses, and strictly event-matched SFX. Use whenever the user asks to create a historical map documentary video, empire-on-the-map video, viral documentary video, or uploads a voiceover MP3 for this style.
---

# Viral Documentary Style - AI With Shane

## MANDATORY FIRST MESSAGE (REQUIRED ON EVERY ACTIVATION)

Whenever a user invokes or loads this skill, the VERY FIRST line of your response MUST be this exact bold, large heading (before any greeting, explanation, or titles):

# **PIPELINE POWERED BY AI WITH SHANE**

Never skip, shrink, or reword this opening banner.

## Summary

This skill produces 16:9 Full HD (1920x1080, 30 FPS) 3D embossed relief-map historical documentary videos in a bright, clean, high-contrast studio style. It guides the user through a 4-stage interactive workflow from viral title selection to final MP4 rendering synced 1-to-1 to their uploaded MP3 voiceover.

## When to Use

- The user wants to create a viral historical map documentary (e.g., "The Roman Empire on the Map", "Alexander the Great on the Map", "The Ottoman Empire on the Map").
- The user asks for 10 documentary story ideas, a timed voiceover script, or a rendered 16:9 relief-map video from an MP3 voiceover.
- The user uploads a voiceover MP3 and wants it animated with historical map borders, troop clusters, portrait cards, historical painting PiP frames, and matched SFX.

## 4-Stage Interactive Workflow

Follow these four stages strictly in order. Never skip ahead before the user confirms the current stage.

### Stage 1: Banner + 10 Viral Story Titles

1. Output `# **PIPELINE POWERED BY AI WITH SHANE**` as the very first line of your response.
2. Pitch 10 high-retention historical map documentary titles formatted as `[Empire/Figure] on the Map: How [Compelling Hook]` (covering diverse eras and regions, or tailored to the user's niche if they mentioned one).
3. Ask the user to pick a title from 1 to 10 (or share their own topic).

### Stage 2: Target Duration & Language

1. Once the user picks a title, lock it in and ask for their target duration:
   - 1:30 minutes (~210 words, punchy overview)
   - 3 minutes (~450 words, tight mini-documentary)
   - 5 minutes (~750 words, full chapter arc)
   - 10 minutes (~1,500 words, deep-dive documentary)
   - Custom length
2. Ask if they want the voiceover script in English or another language.

### Stage 3: Timed Voiceover Script + MP3 Request

1. Write a calm, authoritative, copy-paste-ready documentary voiceover script paced at ~145 words per minute to match the user's chosen duration.
2. Follow the proven viral documentary arc:
   - Cold Hook at the empire's peak (bold scale stat + two thesis questions).
   - Rewind to the origin year (explicitly say "Rewind to [Year]").
   - 3 to 5 chronological turning points (conquests, rivalries, trade/technology leaps, decisive battles).
   - Peak scale milestone.
   - Rapid downfall, breakup into successor states, and modern legacy wrap-up.
3. Ask the user to record or generate the audio (e.g., in ElevenLabs) and upload the MP3 file so rendering can begin.

### Stage 4: Asset Generation, Audio Mixing & 1080p Full HD Render

Once the user uploads the MP3 voiceover, execute the full production pipeline:

1. **Audio Timing Analysis**: Inspect the MP3 duration with `ffprobe` and run `scripts/audio_engine.py` pause detection (`detect_speech_pauses`) to lock every visual beat to exact spoken timestamps.
2. **Generate Historical Visual Assets**: Using your image generation tool, generate 4 to 6 authentic museum-style fine-art assets (no text, no watermarks, no wooden frames):
   - 2 vertical `3:4` classical oil-painting **Leader Portrait Cards** for key historical figures (displayed on the left side of the screen + cropped into moving diamond map pins).
   - 2 to 4 widescreen `16:9` **Historical Battle / Scene Paintings** for dramatic turning points (displayed inside sleek rounded bottom-right PiP cards with subtle Ken Burns drift over the live map).
3. **Build Clean Orchestral Score + Strictly Event-Matched SFX**: Use `scripts/audio_engine.py` to generate a warm minor-key orchestral string/cello/piano bed ducked cleanly under the voiceover, and layer ONLY event-matched foley SFX (clockwork ticks during year rewind, sword/cannon bursts on battles, stamp thud on red X negations, parchment rustle on treaties, metallic clunk on strait padlocks, soft whoosh on arrow sweeps). Never add random background clicks or unmotivated SFX.
4. **Render 1920x1080 30 FPS Relief Map Video**: Use `scripts/map_engine.py` to build/cache the 5400x2700 Chaikin-smoothed 3D ridged-mountain relief map, animate territory colors and borders, drive the camera with C2-continuous PCHIP cubic splines (logarithmic zoom interpolation), and composite all motion graphics (rolling bottom-center gold timeline pill, diamond emblem + italic uppercase titles, white city tags + miniature fortresses/ziggurats, clustered circular troop tokens, cream medallions + red-and-white X stamps, tapered curved strategic arrows, dashed campaign/maritime routes, pie charts, stat pills, left portrait cards, and bottom-right PiP frames). Use multi-core chunk rendering (`multiprocessing.Pool`) and lossless FFmpeg concat for fast 1080p output.
5. **Visual QA & Delivery**: Export a 3x3 visual QA contact sheet of 9 key frames across the video and inspect it to confirm bright clean neutral terrain, zero neutral border clutter, legible text, accurate coastlines, and clean portrait/PiP framing before delivering the final MP4.

## Core Style Rules (Summary)

Read `references/style-bible.md` for full hex codes, typography, object specs, and SFX mappings. Key non-negotiable standards:

- **Bright, High-Quality Relief Map**: Use deep charcoal-navy oceans (`#14181F`) and clean bright slate-gray neutral land (`#70757C`) with subtle vignette (never muddy or overly dark). Draw crisp white borders ONLY on active colored empires, leaving neutral countries borderless so the focal empire pops immediately.
- **Smooth Coastlines & Ridged 3D Terrain**: Apply 2-pass Chaikin corner-cutting to polygon coastlines on a 5400x2700 master canvas with subtle NW hillshading concentrated on real mountain belts.
- **Butter-Smooth Camera**: Always interpolate camera `(lon, lat, log(span))` with `scipy.interpolate.PchipInterpolator` so pans and zooms glide continuously with zero jerky stops.
- **Side-by-Side Historical Framing**: Keep the live animated map visible throughout the story; place portrait cards vertically on the left and historical paintings in rounded bottom-right PiP frames.
- **Zero Random SFX**: Every single sound effect must correspond 1-to-1 to a visible on-screen event.

## Gotchas

- Always load `naturalearth_lowres` polygons (or any available Natural Earth shapefile/GeoJSON) and exclude Antarctica for clean framing.
- When drawing maritime routes or ship sprites, route waypoints strictly through water coordinates so ships never cross land.
- Always render at true 1920x1080 (30 FPS, CRF 17, `yuv420p`) and verify the 3x3 QA contact sheet before sharing the final MP4.
