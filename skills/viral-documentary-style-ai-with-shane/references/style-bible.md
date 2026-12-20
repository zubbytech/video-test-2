# Viral Historical Map Documentary Style Bible (AI With Shane)

## 1. Visual Architecture & Exact Color Palette

- **Resolution & Frame Rate**: 1920x1080 (16:9 Full HD), 30 FPS, H.264 (`libx264`, `-crf 17`, `yuv420p`), AAC 192 kbps stereo audio.
- **Master Map Canvas**: 5400x2700 pixels, geographic bounds lon `[-168, 180]`, lat `[-56, 76]`, Antarctica removed, 2-pass Chaikin polygon smoothing, subtle NW directional hillshade boosted along real mountain ranges (Himalayas, Alps, Rockies, Andes, Caucasus, Urals, Anatolia, Iranian Plateau, Ethiopian Highlands, Iberian Meseta).
- **Ocean Color**: `#14181F` (RGB `20, 24, 31`) with soft coastline drop shadow.
- **Neutral Landmass**: `#70757C` (RGB `112, 117, 124`) with ZERO internal borders between neutral countries.
- **Active Empire Fills** (with crisp `1.5-2px` white borders on colored territories only):
  - Imperial Crimson Red: `#E24844` (RGB `226, 72, 68`)
  - Imperial Habsburg / Seleucid Gold: `#DAA226` (RGB `218, 162, 38`)
  - Royal Macedon Purple: `#9E3E92` (RGB `158, 62, 146`)
  - Royal Blue (France / Sweden / Greece): `#3E74CA` (RGB `62, 116, 202`)
  - Ottoman / Spanish / Persian Amber-Orange: `#CC8014` to `#CE6C1C`
  - Ptolemaic Teal: `#3092A2` (RGB `48, 146, 162`)
  - Forest Green (Persia / India / Romania): `#4C8E56` (RGB `76, 142, 86`)
  - Prussian / German Slate Blue: `#586C88` (RGB `88, 108, 136`)
- **Occupied / Contested Zones**: Animated 45-degree diagonal hatched stripes blending attacker color with neutral gray.
- **Vignette**: Subtle edge darkening only (minimum `0.85` brightness at corners) so the map remains vivid and readable.

## 2. Camera Movement Grammar

- **PCHIP Cubic Spline Interpolation**: Define keyframes `(time_sec, center_lon, center_lat, view_lon_span)` and interpolate `lon`, `lat`, and `log(span)` via `scipy.interpolate.PchipInterpolator`.
- **No Dead Static Frames**: Every beat should have gentle drift or zoom progression.
- **Three Zoom Scales**:
  - Macro Continental (`span = 160-265 deg`) for global empires and peak scale hooks.
  - Regional Theater (`span = 36-75 deg`) for campaigns, partitions, and trade networks.
  - Tactical Focus (`span = 24-36 deg`) for decisive battles, sieges, and capitals.

## 3. Signature Motion-Graphics Objects

- **Bottom-Center Rolling Year Pill**: Dark charcoal rounded pill (`#1A1D24`) with 3px warm gold rim (`#E0B042`) and bold gold numerals (`#F4C64E`), ticking rapidly during rewinds or decolonization waves.
- **Empire Title + Diamond Flag Pin**: Rotated diamond emblem floating above bold italic uppercase white title (`Inter Black Italic`) with soft drop shadow.
- **City Tags & Miniature Landmarks**: Clean white rounded pills (`#FAFBFD`) with bold dark uppercase text (`Inter ExtraBold`), optional dark gold-text sub-pill for founding/event year, expanding gold radar rings, and miniature illustrated isometric fortresses or Babylonian ziggurats.
- **Clustered Circular Troop Tokens**: 3 to 5 overlapping metallic-rimmed circular faction tokens (`r = 21px`) with drop shadows that march along fronts and collide with puffing white cannon-smoke bursts.
- **Cream Concept Medallions + Red-and-White X Stamp**: Parchment circles (`#F5ECD7`) holding clean vector icons (`crown`, `ship`, `coins`, `lock`, `swords`, `rings`, `target`). When something is defeated, lost, or banned, an eased bounce-in red-and-white `X` slams across the medallion.
- **Left-Side Vertical Portrait Cards + Moving Map Pins**: Rounded `370x520` museum portrait cards sliding in on the left (`x = 52, y = 152`) with dark bottom gradient, italic white name, and gold reign years, paired with a `94x94` rotated diamond portrait pin moving along the live map.
- **Bottom-Right Rounded Historical PiP Cards**: `590x332` rounded frames (`radius = 20px`) anchored bottom-right (`48px` from right, `98px` above bottom) with subtle Ken Burns zoom and clean bottom-left caption.
- **Tapered Curved Strategic Arrows & Dashed Routes**: Variable-width tapered curved arrows with arrowheads and drop shadows for imperial expansion; dark-outlined dashed lines (`#52CCF6` or `#F2F5F8`) for campaign and maritime routes.
- **Data Callouts**: Circular pie charts (e.g., `1/4`, `1/6`) and crisp white stat pills (`≈ 5 200 000 KM²`, `12 YEARS · 0 DEFEATS`).

## 4. Audio & Strictly Event-Matched SFX Rules

- **Music Bed**: Warm, cinematic minor-key orchestral strings, cello drone, and gentle sparse piano/harp motif. Zero random background percussion ticks.
- **Voiceover Ducking**: Smoothly sidechain-duck the music bed under narration (~11-12% during speech, ~20% during pauses).
- **Event-to-SFX Mapping** (use ONLY when the matching visual event occurs on screen):
  - Year pill rewind / rapid roll -> crisp mechanical clockwork `sfx_tick`
  - Tapered strategic arrow sweep or major zoom -> soft airy `sfx_whoosh`
  - Stat pill, pie chart, or city founding -> subtle muffled `sfx_pop`
  - Red `X` negation stamp (defeat, loss, assassination, bankruptcy) -> heavy `sfx_stamp_thud`
  - Strait or chokepoint padlock -> metallic `sfx_lock_clunk`
  - Charter, treaty, or compromise -> `sfx_parchment`
  - Ancient battle clash -> `sfx_sword_clash` + `sfx_war_drum`
  - Gunpowder / WWI artillery clash -> `sfx_cannon`
  - Naval fireships & storm -> `sfx_fire_storm`
  - Monsoon storm battle -> `sfx_monsoon_thunder`
  - Wealth / treasury highlight -> `sfx_coins`
  - Royal marriage or final resolve -> `sfx_bell`
  - Mass crowd / independence scene -> soft `sfx_crowd`
