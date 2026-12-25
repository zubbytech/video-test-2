# The People Who Vanished In Plain Sight

10:00, 1920x1080, 30 fps. The owner's narration, drawn entirely in code.

No presenter character. Every person is drawn on their own (`brand/cartoon/people.py`),
every place is drawn on its own (`brand/cartoon/places.py`), and the lettering does the
work a host used to do.

## Files

| File | What it is |
|---|---|
| `audio/voiceover.wav` | the supplied narration, 9:59.9, 24 kHz mono |
| `script.txt` | the same script as text, used for sentence timings |
| `make/timings.json` | every sentence with its time, snapped to the pauses in the recording |
| `make/build.py` | the board: 99 sentences → 210 shots, plus every shot type |
| `make/preview.py` | fast contact sheet for checking framing without rendering |
| `make/sound2.py` | voice cleanup, music bed, effects, mix at -13.6 LUFS |
| `edit/assets/` | 11 drawn places, 12 drawn props, sprite registry |

## How the times are made

`silencedetect` on the narration gives 189 pauses. Sentence lengths are apportioned
across the 600 seconds and each boundary is snapped to the nearest real pause, so cuts
land on the narrations own gaps rather than on a guess.

## Rebuild

    python3 ../../../brand/cartoon/places.py edit/assets          # places and props
    python3 ../../../brand/cartoon/people.py                      # the individual people
    cd make
    python3 build.py                                              # board only
    python3 preview.py 30 96 240 470 sheet                        # QA: /tmp/prev-sheet.jpg
    python3 build.py <ffmpeg> /tmp/film.mp4 edit/assets/audio/mix.m4a

Sound, once:

    python3 sound2.py . ../audio/voiceover.wav <ffmpeg> ../edit/assets/audio/mix.m4a
