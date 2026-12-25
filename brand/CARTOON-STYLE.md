# The Detective: the cartoon style

The channel's second style. The dark photo style in `BRAND.md` stays; choose one for each video.
Built on 24 December 2026 from a frame-by-frame study of two videos the owner chose, with an original host, cast and look.

![The style in twelve frames](examples/cartoon-style.jpg)

**The rule from `BRAND.md` still comes first: viewers can always see what is proven and what is only alleged.** Pink means alleged here too. The host carries no pink badge any more: with his own red tie, pink is once again only ever "alleged".
Built 25 December 2026 around the owner's own character art.

## What the owner chose

| Question | Choice |
|---|---|
| Host | The owner's own character (the detective he supplied) |
| Colours | Full colour |
| Jokes | Small ones, never about victims |
| Pace | As fast as the videos studied, a new picture every 2 to 3 seconds |
| Real people | Real photo first, then the cartoon version |

## What the study measured

| | Things You Do Daily | Cold Cases 2 | This style |
|---|---|---|---|
| Picture changes a minute | 27 | 20.5 | 20 to 28 |
| Average time per picture | 2.2 s | 2.9 s | 2 to 3 s |
| Longest picture | 13.9 s | 19.9 s | 6 s |
| Host or text on plain black | 33% of the time | 43% | About a third |
| Words a minute | Not measured | About 210 | 170 to 190 |

Kept from the study: the speed, frozen poses, quick pops, blur with a red circle, and photo then cartoon.
Not kept: that channel's stick figure, red cap, logo, plain red brand colour and pixel lettering.

## The host

The host is the owner's character. His art lives in `brand/characters/`:

| File | What it is |
|---|---|
| `main-character.png` | the drawing as supplied. Never edit it |
| `main-character-cutout.png` | the same drawing with the black background removed |
| `hero.json` | his measured palette, geometry, poses and rules |
| `hero-sprites/` | 16 poses built from the cutout |
| `hero-sheet.jpg`, `hero-sheet-2.jpg` | the pose set, on black and on a colour set |
| `cast-sprites/`, `cast-sheet.jpg` | everyone else, redrawn in his look (60 figures) |

`brand/cartoon/hero.py` builds the poses. It cuts him into parts (hat, head, torso, glove
hand) from your drawing and moves those parts; it only draws what the drawing does not
have: legs and extra arms. His eyes and lenses are never touched. The `hatoff` sprite in
`hero-sprites/` is kept for reference only - it is not used in videos.

- Tan fedora with a dark band, white egg head, heavy-lidded eyes, grey stubble, grey suit,
  brown vest, red tie, white glove hand. Cream paper edge, like everyone else.
- Expression comes from the brows, the mouth and a head tilt. Not from the eyes.
- He talks on black with one coloured circle behind him, exactly as drawn.
- On a colour set he gets a 5 px cream edge and a soft shadow, so he never sinks into the scene.
- No moving lips. He holds one pose for a phrase, then snaps to the next with a tiny squash.
- Cut between waist-up and close-up every 1 to 2 seconds when he speaks for longer.
- Small in a bottom corner, he reacts to a scene. He never covers the main thing.
- **He never takes the hat off.** The owner chose this on 25 December.
- **When a death is described, everything stops moving.** No joke, no sound effects, no drums, no pop. The picture holds, or cuts to black for a beat. That stillness is the signature of the style.
- **He has no name tag.** He is never labelled on screen.

## Everyone else

The owner chose: everyone is redrawn to match the host's soft, shaded look. That means
shading from one side, warm dark-grey outlines (`#3A3431`), and his muted palette. The flat
bright shapes from the first demo are retired. Until that redraw is done, the demo's cast
is a reference only.

- Same paper figures, told apart by hair, hat and clothes. Each police force keeps its own uniform and colour.
- An unknown killer is a dark figure with two cream eyes. Never funny, never cute.
- Real suspect: real photo, name strip, red arrow, then the cartoon version steps out from behind the photo.
- Victims: names, a photo you have the right to use, or a calm standing figure. Never show them being hurt, and never as a body.
- Missing people become a dashed outline.

## Colours

| Use | Colour |
|---|---|
| Black ground, dark text | `#101113` |
| Host hat / band / suit / vest / tie | `#A2907C` `#4A4642` `#5E5854` `#89614F` `#8C3F3D` |
| Host outlines | `#3A3431` (not black) |
| Paper and light text | `#FBF6E6`, `#F2E9D0` |
| Circles, arrows, "no", stamps | Red `#E2553D` |
| Big moments, badges | Yellow `#F0B43C` |
| Behind the host | Teal `#2F7F79`, amber `#C98F3C`, brick `#B5533C` |
| Good news, solved | Green `#6E9A52` |
| Alleged only | Pink `#FF93BE` |

Scenes use strong flat colours with no outlines inside the shapes. Real photos stay black and cream, so the viewer never mistakes a drawing for evidence.

## Lettering

- Schibsted Grotesk, ExtraBold and Black. Normal capitals, not all capitals. Stamps are the only exception.
- Words in a scene sit on a strip of paper, tilted 2 to 5 degrees. One to four words.
- Give every line time to be read: half a second, plus a third of a second for each word.

## Movement

| What | How | Time |
|---|---|---|
| New scene | Hard cut on the word | 0 s |
| Object, label | Pops from nothing, slightly past full size | 0.27 s |
| Person | Jumps up from the bottom | 0.3 s |
| Heavy thing | Drops from the top | 0.2 s |
| Stamp | Slams from large to small | 0.1 s |
| Look here | Everything blurs and darkens, a red circle stays sharp | 0.18 s |
| Lists | One item at a time, each on its spoken word | |
| Walking | Two leg positions, changed about six times a second | |
| Background | Rays turn slowly, scenes creep in by 2 to 6% | Whole picture |

Every picture appears on the word it shows. No slow fades between scenes.

## Jokes

- The joke is on the host, bad police work, paperwork or a silly claim.
- Take the script literally: "silo" becomes farm silos, "hit a wall" becomes a wall.
- No joke in any sentence about a victim, a family or how someone died.
- Never two jokes in a row before a serious line. Leave one plain picture between them.

## Sound

- The voice is always the loudest.
- Light "sneaking" music: plucked bass, soft brushes. About 16 dB under the voice.
- A small pop, swish or thud on what moves. Never on every single thing.
- Drums stop when a death is told. Everything stops for one second before the big answer.

## The big answer

1. A stamp shows the old answer.
2. Silence. The host looks at the viewer.
3. A full yellow screen with two or three words and one deep hit.
4. The real photo and name, then what is proven and what is not, line by line, with sources.

Leave a gap of about 9 seconds in the voice for this.

## Tools

| File | What it does |
|---|---|
| `brand/cartoon/hero.py` | builds the host's poses from your drawing |
| `brand/cartoon/cast2.py` | draws the rest of the cast in his palette and shading |
| `brand/cartoon/stage.py` | the renderer: shots in, video out. Needs Pillow and ffmpeg only |
| `brand/cartoon/sound.py` | voice, music and effects, all synthesised, mixed to -14 LUFS |
| `brand/cartoon/kit.py` | the old HTML version. Kept for reference, it needs a browser |

`stage.py` replaced `kit.py` on 25 December: this sandbox can no longer download a browser,
so shots are drawn straight onto frames and piped to ffmpeg. Same commands, same look, and it
films the whole 1 minute 44 seconds in about six minutes.

## Making one

- `cartoon/cast.py`, `props.py` and `sets.py` are the drawings. `kit.py` times them, `sound.py` makes the music and effects.
- `../projects/2026-12-cartoon-style-demo/make/build.py` is a finished example: 48 pictures in 104 seconds.
- Reuse the cast and places. Draw a new object only when the script names one.
- Credit photos and sources in the grey line at the bottom, as in `BRAND.md`.

## Two ways to make a film

| | With a host (Dec 25, demo) | Without a host (Dec 26, Vanished) |
|---|---|---|
| Who talks | the owner's detective, on screen | nobody: the pictures carry it |
| People | his pose set + the cast | every person drawn individually (`brand/cartoon/people.py`) |
| Places | 10 case sets | 11 drawn places (`brand/cartoon/places.py`) |
| Build | `projects/2026-12-cartoon-style-demo/make/build2.py` | `projects/2026-12-vanished/make/build.py` |
| Sound | `brand/cartoon/sound.py` | `projects/2026-12-vanished/make/sound2.py` |

Both draw every frame with `brand/cartoon/stage.py` and need nothing but Pillow and ffmpeg.

The hostless way leans on three shot types: a place with drawn people in it, a close-up of
one drawn person on a colour plate, and lettering that states the claim. CCTV frames, floor
plans and city maps do the job the host used to do.
