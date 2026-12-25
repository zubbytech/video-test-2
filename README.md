# Allegedly

Everything needed to make videos for the channel. Read `brand/BRAND.md` for how they should look and sound, or `brand/CARTOON-STYLE.md` for a video in the cartoon style with the Detective.

| Folder | What goes in it |
|---|---|
| `brand/` | Brand guide, logos, channel art, colours, fonts and examples |
| `assets/` | Media shared across videos: music, sound effects, images, b-roll |
| `projects/` | One folder per video |
| `research/` | Notes and downloads from studying other channels. Ignored by Git |
| `tools/` | Scripts the research skills use |

## Start a new video

```bash
cp -r projects/_template projects/2026-12-my-video
```

1. Fill in `brief.md`.
2. Put the voiceover and music in `audio/`, and clips in `footage/`.
3. Build the video in `edit/`, or ask the agent to.
4. Edit `graphics/thumbnail.svg` for the thumbnail.

## Scenes

The video is made with HyperFrames, which turns web pages into video.
`edit/index.html` lists the scenes in order. Change the words, start time and length of each one there.

| Scene | What it shows |
|---|---|
| `opening` | The logo |
| `chapter` | Chapter title and progress line |
| `timeline` | Two proven moments, then an alleged one |
| `claim` | An unproven sentence, ending in "allegedly." |
| `evidence` | One object or photo; set `"alleged":false` if it is proven |

Run these from the video's `edit/` folder. They need Node 22.19 or newer, and FFmpeg.

```bash
HF="node ../../../.agents/skills/hyperframes/scripts/plugin-cli.mjs"
export HYPERFRAMES_NO_TELEMETRY=1
$HF check
$HF render --quality high -o ../exports/video.mp4
```

Footage, audio, exports, music and b-roll are ignored by Git, so back them up separately.

## Research other videos

Ask the agent, for example "analyse this video <link>", "analyse @channel" or "what is working in my niche this week".
Start with "run the about me interview", so it knows your goals and how you talk.

To run the scripts on your own computer, install Python 3.10 or newer, FFmpeg and Node, then:

```bash
pip install -r tools/requirements.txt
python tools/yt.py transcript <link>
python tools/script_check.py <script.md>
```

View counts and channel scans also need a free YouTube key: see `tools/YT_API_KEY_SETUP.md`.
Keep the key in `tools/.env`, which Git ignores.


The cartoon style uses the owner's own host art in `brand/characters/`; poses are built by `brand/cartoon/hero.py`.
