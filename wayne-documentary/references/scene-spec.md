# scene.json reference

One file describes the whole video. The engine (`scripts/board.py`) never needs editing.

## Contents
1. Times and spoken-word cues
2. Points (where things go)
3. Top level
4. Cards
5. Camera
6. Marks: tags, circles, underlines, highlights, strings, routes, stamps, hits
7. Screen overlays
8. Vintage inserts
9. Captions, music, sfx
10. Planning workflow

## 1. Times and spoken-word cues
Every `t`, `t0`, `t1` (and `network_reveal`) is either seconds (`12.4`) or a cue string resolved from `words.json`:

| Cue | Meaning |
|---|---|
| `"@princip"` | start of the first time "princip" is spoken |
| `"@gavrilo princip"` | a phrase (start of its first word) |
| `"@princip#2"` | second occurrence |
| `"@princip#1"` | first occurrence, explicitly (silences the "spoken N times" lint warning) |
| `"@princip+0.4"` / `"@princip-0.3"` | offset in seconds |
| `"@princip>end"` | end of the word instead of its start (good for `t1`) |

Matching ignores case and punctuation; words of 4+ letters also match by prefix (`@investigat` hits "investigators").
Run `wdoc.py cue <project> "phrase"` to list every occurrence with context. `lint` flags any cue that is
spoken more than once without `#n` and any cue it cannot find. Prefer cues to raw seconds: if the voiceover is
re-recorded, rerun `timing` and every mark re-syncs.

## 2. Points
Anywhere a position is needed (`at`, `from`, `to`, `points`, camera `at`):

| Form | Meaning |
|---|---|
| `[2400, 1300]` | world coordinates (world is 5000 x 4100 unless `"world": {"w":..,"h":..}`) |
| `"hero"` | centre of card `hero` |
| `{"card": "hero", "u": 0.5, "v": 0}` | point on the card body, `u,v` in -0.5..0.5 (rotation-exact). `v:-0.46` = top pin, `u:0.5` = right edge |
| `{"card": "memo", "line": 2}` | centre of text line 2 of a doc card (0-based, blank lines count) |
| `{"map": [349, 414]}` | pixel (x, y) in the map image (read it off `wdoc.py grid assets/map.jpg`) |
| any of the above + `"dx"`, `"dy"` | world offset |

Attach strings to card **edges or pins**, never across a face or text. Use `line` refs for anything that must
hug text: they are computed from the exact rendered glyph boxes, so circles and underlines never drift.

## 3. Top level
| Key | Default | Notes |
|---|---|---|
| `theme` | `map_board` | `map_board`, `paper_press`, `dossier`, `chalk`, `digital`, `wayne_violet` |
| `accent` | theme's | override the meaning colour, e.g. `"#d0312d"` |
| `theme_overrides` | – | any theme token, e.g. `{"bg": "#101010"}` |
| `format` | `16:9` | `16:9`, `9:16`, `1:1`, `4:5` |
| `fps` | 30 | |
| `duration` | from `timing.json` | seconds; normally leave out |
| `photo_grade` | `archival` | `archival` (silver-gelatin), `sepia`, `violet`, `none` |
| `map` | – | `{"image", "x", "y", "scale", "tint": true, "opacity": .85, "feather": 320}`; map px * scale + (x, y) = world |
| `grid` | 250 | board grid spacing, 0 = off |

## 4. Cards
Common: `id`, `x`, `y` (world centre), `rot` (degrees, ±2–8 looks right), `t` (appears), `w` (world width), `holder` (`pin`|`tape`|`none`).

| `type` | Extra keys |
|---|---|
| `photo` | `src` (path inside the project), `crop` [l,t,r,b], `grade`, `caption` (handwritten, polaroid strip), `border` |
| `silhouette` | `label` – placeholder portrait for a real person with no usable photo |
| `doc` | `kind`: `note` (ruled paper), `classified` (boxed header), `telegram`, `clipping` (masthead + headline + columns), `terminal` (dark screen, for digital stories); `title`; `size` (base type size, 26); `lines` |

`lines` entries: `"TEXT"`, `["TEXT", size]`, or `{"text", "size", "style": "mono"|"serif"|"hand"|"redact", "accent": true}`.
A line starting with `~~` is drawn as a black redaction bar. For `clipping`, line 0 is the headline.
A photo whose file is missing renders as a labelled silhouette and `lint` warns, so a draft never crashes.

Sizing guide (world units): hero photo 700–1000, portrait 380–450, doc 520–640, clipping 700–1000. Leave
≥150 units between cards that are on screen together. `lint` reports overlaps above 35%.

## 5. Camera
A list of **beats**. Each beat makes an eased move (`move` seconds, default ≤0.9 s) then a slow drift
(`drift`, default +10% zoom) until the next beat. No hard cuts.

| Key | Meaning |
|---|---|
| `t` | when the move starts (use the cue of the word that introduces the thing) |
| `focus` | card id or list of ids: auto-frames them (`fill` = share of screen height, default .62) |
| `overview` | `true`: frames every card visible so far (+ the map) – the network reveal |
| `at` | a point to centre on, with `zoom` (1.0 = 1 world unit per pixel at 1080p) |
| `zoom`, `rot`, `dx`, `dy`, `pan` [dx,dy over the drift], `move`, `drift`, `fill` | fine control |

No `camera` list → automatic: one beat per card at its reveal, overview 6 s before the end.
Alternate `rot` between about -1.5 and 1.5 between beats. Keep beats ≥1 s apart; `lint` flags holds over 14 s.

## 6. Marks (all world-anchored; they move with the camera)
| List | Entry |
|---|---|
| `tags` | `{"at", "text", "t", "off": [dx, dy] screen px at 1080p, "hold": 7, "upper": true}` – black-tape mono label, types on at 22 chars/s, red leader to a dot. Fades after `hold`; all return at `network_reveal`. Clamped on screen. |
| `circles` | `{"on": {"card","line"}` or `"at": point, "rx", "ry", "t", "dur": .45, "pad_x", "pad_y"}` – hand-drawn wobble ellipse. `on` a card without `line` circles the whole card. |
| `underlines` | `{"card", "line", "t", "dur": .45, "y_pad": 6}` – hugs the baseline at the card's rotation |
| `highlights` | `{"card", "line", "t", "dur", "color": "#ffd84a" or "accent"}` – translucent marker swipe (Paper Press) |
| `strings` | `{"from", "to", "t", "dur": .8, "sag": 25}` – red string with pins |
| `routes` | `{"points": [..], "t", "dur": 1.2, "dashed": true}` – animated route with a moving head |
| `stamps` | `{"text", "at", "rot": -12, "t", "size": 120, "color"}` – slams on with overshoot, shake and RGB split. One or two per video. |
| `hits` | `{"t", "type": "flash" | "shake" | "split", "strength": 14}` – impact moments |

## 7. Screen overlays (`overlays`, fixed to the screen, dim the board)
Each has `t0`, `t1` (default t0 + 4), optional `dim` (default .7).

| `type` | Keys |
|---|---|
| `year` | `small` (e.g. "28 JUNE"), `big` (digits roll into place), warm flash |
| `thesis` | `old` (mono, typed, struck through), `new` (serif answer + accent full stop), `size` |
| `quote` | `text`, `who`, `size` – only for real, sourced quotes |
| `text` | `text`, `size` – a big centred line |
| `counter` | `from`, `to`, `prefix`, `suffix`, `decimals`, `label`, `dur` – numbers that matter |
| `chapter` | `kicker` ("CHAPTER 2"), `title` – long videos, every 2–4 min |
| `lower` | `name`, `role` – lower-third name strap |
| `end` | `title`, `sub`, `brand` – accent serif title with glitch-in, fades to black at the very end |

## 8. Vintage inserts (`inserts`)
Silent-film 2D sequence for the unphotographed dramatic moment. The board is replaced for `t0`–`t1` (6–12 s).
```json
{"type": "vintage", "t0": "@stepped-0.4", "t1": "@wounded>end+0.3",
 "title": "SARAJEVO  ·  28 JUNE 1914",
 "map": {"until": 0.35,
         "roads": [[[0,640],[1920,640]], [[930,640],[930,120]]],
         "water": [[[-20,760],[1940,760]]], "land": [[[80,180],[300,180],[300,330],[80,330]]],
         "labels": [[1300,670,"APPEL QUAY"]],
         "route": [[1650,640],[960,640],[930,470]], "circle": [960,540,120,95], "note": "WRONG TURN"},
 "scene": {"kind": "street", "label": "G. PRINCIP", "flash": 0.62, "vehicle": true},
 "intertitle": {"from": 0.8, "lines": ["Two shots.", "The Archduke and Sophie", "are fatally wounded."]}}
```
Map coordinates are on a 1920x1080 canvas. `scene.kind`: `street` (crowd, vehicle, a figure steps out, flash, smoke),
`sky` (night ridge, glowing formation drifting, witnesses looking up – UFO stories; no flash unless set),
`sea` (ship crossing, smoke). `flash` is a fraction of the insert, absolute seconds, or `false`.
Omit `map` or `intertitle` to skip that phase. Iris wipes, sepia, grain, scratches, flicker and gate weave are automatic.
In 9:16 the film frame is shown whole on a blurred fill.

## 9. Captions, music, sfx
- `captions`: `{"on": true, "max_words": 3, "emphasis": ["princip"], "size": 76, "y": .74, "karaoke": true}` – on by default for 9:16. Groups break at punctuation and pauses; hidden while an overlay is up.
- `music`: `{"mood": "dark"|"tense"|"mystery"|"wonder", "level": 1.0}` – synthesized bed. Use `finish --music file.mp3` to add a licensed track under it.
- `sfx`: extra manual cues, e.g. `{"impact": ["@shot"], "whoosh": [31.2]}` (seconds only here).
Every card reveal, tag, mark, stamp, overlay and insert already gets its sound automatically.

## 10. Planning workflow
1. `wdoc.py timing` → read `words.json` (or `cue` specific phrases).
2. Write the beat sheet: one row per sentence → card / mark / overlay / camera beat, all as cues.
3. Lay cards out in story order across the world (left→right, top→bottom), map in the middle if used.
4. `lint` until OK → `stills` → open `out/contact_sheet.jpg` and look at every tile. Fix anything off by a few pixels,
   overlapping a face or headline, or unreadable. Repeat. Only then `render`.
