# Phoenix Lights – tested example

A 49-second documentary built entirely from `scene.json` (no images: every card is an engine-drawn
document or a silhouette), in the `wayne_violet` theme with a `sky` vintage insert.

To rebuild it, copy this folder, add a voiceover of `script.txt` as `vo.mp3`, then:

    python wdoc.py timing <folder>
    python wdoc.py lint <folder>
    python wdoc.py stills <folder>
    python wdoc.py all <folder>

`words.json` here came from a test read of the script, so re-run `timing` on your own voiceover.
