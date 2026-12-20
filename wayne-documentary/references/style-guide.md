# WAYNE Documentary style guide

## 1. Grammar (always)
- **One continuous camera** over one big world surface: pushes, pulls, pans, slight tilts. No hard cuts except the
  planned world changes (iris into and out of a vintage insert, glitch into the end title).
- **Shallow 3D cards:** rotated ±2–8°, soft drop shadow, paper border, pinned or taped.
- **One meaning colour** (the theme accent): circles, underlines, strings, pins, stamps, key words, the end title. Nothing decorative is ever accent-coloured.
- **Marks land on the spoken word.** Every circle, underline, tag and stamp is cued to the word that names it and draws in 8–15 frames.
- **Two typefaces:** typewriter mono for labels, documents and the "old idea"; bold serif for years, names, the thesis and the title.
- **Texture:** grain, vignette, slight flicker. Never clean digital flatness.

## 2. Beat recipes → scene.json
| Beat | Use it when the script… | Recipe |
|---|---|---|
| REVEAL_PHOTO | introduces a person, place or object | photo card `t` on the word + camera `focus` on the same cue |
| NAME_TAG | names someone or something | `tags` at the card's edge, 0.2–0.5 s after the name |
| DOC_FOCUS | cites a document, report, message | `doc` card + `focus` + `circles`/`underlines` on the exact `line` |
| YEAR_CARD | jumps in time | `overlays: year` from the date words to ~1.5 s after |
| CONNECT | links two things ("linked to", "traced to") | `strings` edge→edge on the linking verb |
| ROUTE | movement, journeys, supply chains | `routes` over the map, dur = length of the clause |
| COUNTER | a number that matters ($7.5B, 1,200 dead) | `overlays: counter` (never for invented numbers) |
| STAMP | a verdict (DENIED, FAILED, RESIGNED, CLASSIFIED) | `stamps` – max two per video |
| HIGHLIGHT_LINE | a quoted phrase on paper | `highlights` (Paper Press) or `underlines` |
| THESIS | the "it wasn't X, it was Y" turn | `overlays: thesis` |
| VINTAGE INSERT | the dramatic, unphotographed moment | `inserts` 6–12 s |
| CHAPTER | long videos, every 2–4 min | `overlays: chapter` |
| NETWORK_REVEAL | the summary | camera `overview` + `network_reveal` (all tags return) |
| TITLE_GLITCH | the last line | `overlays: end` |

**Pacing:** early holds of 3–5 s per beat, faster toward the climax (1.5–3 s). Something must change on screen at
least every 4 s – a move, a tag, a mark. Tags fade after ~7 s so the board never clutters.

**Density per minute (target):** 4–6 cards, 6–10 tags, 4–6 marks (circles/underlines/strings), 8–12 camera beats,
1 overlay. Over 5 minutes: one chapter card per act and one vintage insert per 3–5 minutes.

## 3. Themes (surfaces)
| Theme | Look | Best for |
|---|---|---|
| `map_board` | dark teal, tinted map, red pins and strings | events across places, wars, routes, smuggling |
| `paper_press` | cream grid paper, tape, marker highlights | news, politics, corporate scandals |
| `dossier` | charcoal, taped polaroids, typewriter | biographies, cold cases, spies |
| `chalk` | green-black, chalk-white tags | crimes, conspiracies, heists |
| `digital` | black, cyan terminal text, neon glow | tech, AI, hacks, crypto, the modern turn |
| `wayne_violet` | **WAYNE signature**: deep violet board, neon-purple accent and glow | UFO / unexplained, channel showcase pieces, anything that should look unmistakably WAYNE |

Recommend one theme per story, but always offer `wayne_violet` as the signature alternative.

## 4. Vintage inserts
For the action beat no camera caught (an attack, a crossing, a sighting).
- Sepia paper, ink lines, red only for the route, target circle, subject label and intertitle dots.
- Animated on twos (12 fps) with boiling lines; full 30 fps only around the flash.
- Structure: iris in → schematic map with the red dashed route and the target circled → iris → side-view scene
  (`street` / `sky` / `sea`) → intertitle card → iris out back to the board.
- Sound is automatic: projector clatter, hiss, ducked board SFX, and a hum for `sky`.
- Non-graphic always: flashes, smoke, silhouettes and intertitles instead of injuries.

## 5. Images
- Real people: user-supplied photos, or public-domain / openly licensed archive photos the user has the right to use.
  Otherwise use a `silhouette` card with their name. Never generate a photorealistic image of a real person and
  present it as a photograph.
- Generated images are for places, objects, maps, evidence flat-lays, vehicles, landscapes and illustrative scenes.
  Prompt them as period-authentic archival photographs or engravings, 3:2 or 4:3, no text, no logos, no watermarks.
  The `archival` grade makes everything match on the board.
- Maps: a clean regional map (generated "vintage cartographic map of X, muted, no labels" or a public-domain map).
  Read pin positions with `wdoc.py grid assets/map.jpg` – never guess.
- Documents (memos, telegrams, clippings, logs) are drawn by the engine from text – no image needed – but they must
  only contain facts from the research. Masthead names are generic ("THE DAILY RECORD"), never a real newspaper's name.

## 6. Thumbnails
Two routes, offer both:
1. **Documentary look:** the board's most striking frame (`wdoc.py thumb <proj> <t> "HEADLINE" --accent-word WORD`).
2. **WAYNE palette (hero thumbnail via the connected image model):** near-black / deep-violet background, neon purple
   glow and rim light, purple sparkles, headline in white with a thick black outline plus ONE word in glowing neon purple
   (#A855F7), optional rounded deep-purple pill label with a glowing border. 16:9, 2K.
Always ship a 1280x720 JPG under 2 MB. 3–5 words max. No fake revenue cards, no fabricated quotes, no real logos
unless they are part of the true story.
