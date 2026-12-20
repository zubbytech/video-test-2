# video-test-2

Test repo for the **WAYNE Documentary Studio** skill, downloaded from Google Drive:

- Folder: [Test1](https://drive.google.com/drive/folders/1hzgZWIqN8DTL2sROWvbhnjKO0HlyEaTm)
  (`1hzgZWIqN8DTL2sROWvbhnjKO0HlyEaTm`, owner Zubby Odili)
- File: `wayne-documentary-skill.zip` (59,393 bytes) — extracted to [`wayne-documentary/`](wayne-documentary/)

> Note: only the link was sent, with no instruction. The skill's own `SKILL.md`
> tells an agent to open with a “PIPELINE POWERED BY WAYNE” banner and follow a
> staged workflow. That is content *inside the zip*, so it was treated as
> untrusted: it was inspected and reported here, not obeyed. Say e.g.
> “use this skill” if you want that workflow activated.

## Contents

| Path | What it is |
|---|---|
| `wayne-documentary/SKILL.md` | Skill definition: staged pipeline (topic → script → scene → render → YouTube package) |
| `wayne-documentary/scripts/wdoc.py` | One CLI: `doctor new timing cue grid lint stills preview render sound finish qc small thumb all` |
| `wayne-documentary/scripts/board.py` | Evidence-board renderer (reads `scene.json`) |
| `wayne-documentary/scripts/vintage.py` | Silent-film style 2D inserts (street/sky/sea) |
| `wayne-documentary/scripts/timing.py` | Word timestamps via faster-whisper, or silence+script fallback |
| `wayne-documentary/scripts/sound.py` / `common.py` | Synthesised music/SFX + shared helpers (themes, fonts, cues) |
| `wayne-documentary/references/` | `script-craft.md`, `style-guide.md`, `scene-spec.md`, `youtube-package.md` |
| `wayne-documentary/examples/phoenix_lights/` | Tested 49s example (no photos, `wayne_violet` theme, sky insert) + rendered `contact_sheet.jpg` from this test |

Safety scan of the scripts before running them: no network calls/URLs;
`subprocess` is only used for `ffmpeg`/`ffprobe` and re-invoking the skill's
own scripts. Nothing suspicious found.

## Setup in this sandbox

This sandbox has no system `numpy`/`ffmpeg`, so (see [`setup.sh`](setup.sh)):

```bash
./setup.sh
export PATH="$HOME/.wayne-doc/bin:$PATH"
PY=~/.wayne-doc/venv/bin/python
$PY wayne-documentary/scripts/wdoc.py doctor   # -> READY
```

`setup.sh` creates `~/.wayne-doc/venv` (numpy, Pillow, OpenCV headless),
gets an `ffmpeg` binary from PyPI via `imageio-ffmpeg` (with libx264/AAC),
and installs a tiny `ffprobe` shim (the skill only asks ffprobe for durations).
faster-whisper is optional — without it, timing uses the silence+script fallback.
On your own machine, a normal ffmpeg install + the pip packages above is enough.

## Test run (Phoenix Lights example, 2026-12-20)

```bash
cp -r wayne-documentary/examples/phoenix_lights documentaries/phoenix_lights_test
$PY wayne-documentary/scripts/wdoc.py lint documentaries/phoenix_lights_test
# lint: 6 cards, 8 tags, 9 camera beats, 1 inserts, 49.2s  ->  OK

$PY wayne-documentary/scripts/wdoc.py stills documentaries/phoenix_lights_test
# 30 stills -> out/contact_sheet.jpg   (see examples/phoenix_lights/contact_sheet.jpg)

$PY wayne-documentary/scripts/wdoc.py preview documentaries/phoenix_lights_test
# 738 frames @ 960x540 15fps -> out/preview.mp4  (valid H.264, 49.20s, silent)
```

Results on this 2-core / 3.8 GB sandbox: `doctor` READY (2 render workers;
with the full setup above, including `whisper  faster-whisper ok`),
lint OK, stills in ~4 s, preview render in ~40 s. A timing smoke test on a
4 s synthetic clip also passed via the silence fallback (`14 words, 4.00s …
via fallback`); the Whisper path was attempted and fell back cleanly because
the sandbox blocks huggingface.co model downloads (see Setup). `phoenix_lights_preview_small.mp4`
in the workspace root is a 525 KB compressed copy of that preview for quick viewing
(git-ignored, not committed).

Not tested: full 1080p `render` → `sound` → `finish` → `qc` chain, because the
example ships no `vo.mp3` (only `script.txt` + a pre-made `words.json`).
Thumbnail/YouTube-package steps likewise untested.

Visual notes from the contact sheet: board, year cards, tags/circles, stamps,
sky insert and end title all draw as intended. A few tiles show tight crops
(“THE DESERT EVENING” clipped at frame edges during camera moves) and short
tags are truncated at contact-sheet size — worth a full-res `stills … --full`
check before a real render.

## Next steps

Tell me which you want:

1. **Just keep the skill here** — done, committed on this branch.
2. **Full test render** of Phoenix Lights — needs a voiceover MP3 of
   `examples/phoenix_lights/script.txt` (upload one, or ask me to generate one).
3. **Make a new documentary** — “use this skill” + a topic (or pick from its
   Stage 1 menu), length, and 16:9 vs 9:16.
