#!/usr/bin/env python3
"""Stage 4a — assemble the voiceover, lock beat timings, mix score + SFX.

Reads the 10 per-beat narration clips in assets/vo/, concatenates them with
breathing gaps, records exact beat in/out points, then mixes the orchestral bed
and strictly event-matched foley via the skill's audio_engine.

Writes:
  build/audio/voiceover.mp3   full narration
  build/audio/timings.json    beat in/out + pause list
  build/audio/mix.wav         final stem for the video mux
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))

import render_core as rc  # noqa: F401  (sets PATH for pydub)
from pydub import AudioSegment
import audio_engine as ae

GAP = 0.50        # between beats
LEAD = 0.80       # before the first word
TAIL = 1.40       # after the last word

# (beat index, word index, sfx name, gain, pan)
CUES = [
    (0, 51, "bell", 0.42, 0.0),
    (1, 12, "parchment", 0.55, -0.25),
    (1, 54, "coins", 0.42, 0.25),
    (2, 9, "pop", 0.42, 0.0),
    (2, 52, "stamp_thud", 0.72, 0.0),
    (3, 5, "bell", 0.34, 0.15),
    (3, 60, "pop", 0.40, -0.15),
    (4, 0, "whoosh", 0.40, 0.0),
    (4, 10, "crowd", 0.22, -0.3),
    (5, 8, "lock_clunk", 0.55, 0.0),
    (5, 48, "stamp_thud", 0.62, 0.0),
    (5, 62, "crowd", 0.30, 0.2),
    (5, 67, "whoosh", 0.40, 0.15),   # arrow sweep Orlando -> Bentonville
    (6, 14, "war_drum", 0.55, 0.0),
    (6, 60, "lock_clunk", 0.60, 0.0),
    (7, 0, "whoosh", 0.34, 0.0),
    (7, 17, "pop", 0.45, 0.0),
    (7, 37, "tick", 0.45, 0.0),
    (8, 12, "stamp_thud", 0.68, 0.0),
    (8, 19, "stamp_thud", 0.62, 0.0),
    (8, 30, "stamp_thud", 0.62, 0.0),
    (8, 33, "crowd", 0.26, 0.0),
    (8, 52, "stamp_thud", 0.66, 0.0),
    (9, 62, "bell", 0.46, 0.0),
]

SFX_FACTORY = {
    "bell": lambda: ae.sfx_bell(),
    "parchment": lambda: ae.sfx_parchment(),
    "coins": lambda: ae.sfx_coins(),
    "pop": lambda: ae.sfx_pop(),
    "stamp_thud": lambda: ae.sfx_stamp_thud(),
    "lock_clunk": lambda: ae.sfx_lock_clunk(),
    "crowd": lambda: ae.sfx_crowd(),
    "war_drum": lambda: ae.sfx_war_drum(),
    "whoosh": lambda: ae.sfx_whoosh(),
    "tick": lambda: ae.sfx_tick(),
}


def main():
    story = json.load(open(os.path.join(HERE, "story.json")))
    beats = story["beats"]
    out_dir = os.path.join(REPO, "build", "audio")
    os.makedirs(out_dir, exist_ok=True)

    # ---- 1. concat narration, recording exact beat boundaries -------------
    full = AudioSegment.silent(duration=int(LEAD * 1000), frame_rate=44100)
    timings, cursor = [], LEAD
    for i, b in enumerate(beats):
        matches = sorted(glob.glob(os.path.join(REPO, "assets", "vo", f"beat-{i:02d}-*.mp3")))
        if not matches:
            raise SystemExit(f"missing narration clip for beat {i} ({b['id']})")
        clip = AudioSegment.from_mp3(matches[0])
        clip = clip.set_frame_rate(44100).set_channels(2)
        timings.append({"id": b["id"], "start": round(cursor, 3),
                        "dur": round(len(clip) / 1000.0, 3),
                        "end": round(cursor + len(clip) / 1000.0, 3)})
        full += clip
        cursor += len(clip) / 1000.0
        if i < len(beats) - 1:
            full += AudioSegment.silent(duration=int(GAP * 1000), frame_rate=44100)
            cursor += GAP
    full += AudioSegment.silent(duration=int(TAIL * 1000), frame_rate=44100)

    vo_mp3 = os.path.join(out_dir, "voiceover.mp3")
    full.export(vo_mp3, format="mp3", bitrate="192k")
    total = len(full) / 1000.0
    print(f"voiceover: {total:.2f}s -> {vo_mp3}")

    # ---- 2. pause analysis (skill Stage 4 step 1) -------------------------
    dur, pauses = ae.detect_speech_pauses(vo_mp3)
    print(f"detected {len(pauses)} speech pauses")

    # ---- 3. resolve SFX cues to absolute times ---------------------------
    events = []
    for bi, widx, name, gain, pan in CUES:
        b = timings[bi]
        words = len(beats[bi]["text"].split())
        t = b["start"] + (widx / max(1, words)) * b["dur"]
        events.append([round(t, 3), name, gain, pan])
    # mechanical clockwork ticks under the 1600 -> 1800 year roll
    roll0, roll1 = timings[1]["start"] + 1.2, timings[1]["start"] + 12.0
    t = roll0
    while t < roll1:
        events.append([round(t, 3), "tick", 0.26, -0.15])
        t += 0.17
    events.sort(key=lambda e: e[0])

    print(f"sfx events: {len(events)}")
    mix_events = [(t, SFX_FACTORY[n](), g, p) for t, n, g, p in events]
    mix_wav = os.path.join(out_dir, "mix.wav")
    total_mix = ae.mix_documentary_audio(vo_mp3, mix_wav, mix_events, tail_sec=TAIL)
    print(f"mixed: {total_mix:.2f}s -> {mix_wav}")

    json.dump({
        "total": round(total, 3),
        "beats": timings,
        "pauses": pauses,
        "sfx": [{"t": t, "name": n, "gain": g, "pan": p} for t, n, g, p in events],
    }, open(os.path.join(out_dir, "timings.json"), "w"), indent=2)
    print("timings ->", os.path.join(out_dir, "timings.json"))


if __name__ == "__main__":
    main()
