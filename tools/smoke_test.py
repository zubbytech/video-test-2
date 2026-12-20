#!/usr/bin/env python3
"""End-to-end pipeline check: audio analysis -> SFX mix -> 1080p30 render -> MP4.

Uses a synthetic 6-second "voiceover" so we can prove the whole chain works
before the real MP3 arrives.

    python3 tools/smoke_test.py
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cv2
import numpy as np
from PIL import Image, ImageDraw

import render_core as rc
import audio_engine as ae
import map_engine as me

OUT = os.path.join(rc.REPO, "build", "smoke")
DUR = 6.0


def make_fake_voiceover(path):
    """Speech-ish bursts with real gaps, so pause detection has something to find."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pattern = [
        (0.0, 1.5), (1.9, 3.2), (3.6, 4.4), (4.9, 6.0),
    ]
    expr = "+".join(
        f"between(t,{a},{b})*sin(2*PI*(140+45*sin(2*PI*3.1*t))*t)*(0.55+0.45*sin(2*PI*7*t))"
        for a, b in pattern
    )
    cmd = [
        rc.ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=44100:d={DUR}",
        "-af", "volume=0.8", "-c:a", "libmp3lame", "-b:a", "192k", path,
    ]
    subprocess.run(cmd, check=True)
    return path


def build_sfx_events(duration):
    return [
        (0.10, ae.sfx_whoosh(), 0.55, -0.2),
        (2.00, ae.sfx_stamp_thud(), 0.75, 0.0),
        (3.65, ae.sfx_tick(), 0.35, 0.3),
        (4.92, ae.sfx_pop(), 0.45, 0.0),
    ]


def main():
    os.makedirs(OUT, exist_ok=True)
    t_start = time.time()

    print("[1/5] synthetic voiceover + pause detection")
    vo = make_fake_voiceover(os.path.join(OUT, "vo_test.mp3"))
    dur, pauses = ae.detect_speech_pauses(vo)
    print(f"      duration={dur:.2f}s  pauses={pauses}")

    print("[2/5] orchestral bed + event-matched SFX mix")
    mix_path = os.path.join(OUT, "mix.wav")
    total = ae.mix_documentary_audio(vo, mix_path, build_sfx_events(dur))
    print(f"      mixed {total:.2f}s -> {mix_path} ({os.path.getsize(mix_path)/1e6:.1f} MB)")

    print("[3/5] relief master + territory painter")
    country_id, shade, border, names = rc.load_relief()
    base = rc.build_base_layer(country_id, shade)
    painter = rc.TerritoryPainter(country_id, border, names, {
        "rome": ["Italy", "France", "Spain", "Portugal", "Greece", "Turkey", "Egypt",
                 "Libya", "Tunisia", "Algeria", "Morocco", "Syria"],
        "rival": ["Germany", "Poland"],
    })

    print("[4/5] rendering frames (1920x1080 @ 30 fps)")
    cam = me.SplineCamera([0.0, DUR], [8.0, 18.0], [30.0, 43.0], [200.0, 52.0])
    writer = rc.VideoWriter(os.path.join(OUT, "video_noaudio.mp4"))
    qa_frames = {}
    qa_at = {int(i * (DUR * me.FPS) / 9) for i in range(9)}
    n_frames = int(DUR * me.FPS)
    t0 = time.time()
    for f in range(n_frames):
        t = f / me.FPS
        M, _ = cam.at(t)
        colors = {}
        if t > 1.6:
            a = min(1.0, (t - 1.6) / 0.8)
            colors["rome"] = ((68, 72, 226), a)          # Imperial Crimson #E24844
        if t > 3.4:
            colors["rival"] = ((136, 108, 88), min(1.0, (t - 3.4) / 0.7))
        frame = rc.render_map_frame(base, M, painter, colors)
        ov = rc.overlay_frame()
        rc.draw_title(ov, "The Roman Empire on the Map", "117 AD · GREATEST EXTENT",
                      alpha=min(1.0, t / 0.6))
        year = int(117 - max(0.0, (2.0 - t)) * 300)
        rc.draw_timeline(ov, f"{max(year, 509)} AD")
        # simple medallion row to exercise PIL compositing
        d = ImageDraw.Draw(ov)
        d.ellipse([96, 300, 96 + 74, 300 + 74], fill=(245, 236, 215, 235))
        d.ellipse([190, 300, 190 + 74, 300 + 74], fill=(245, 236, 215, 200))
        frame = rc.flatten(frame, ov)
        if f in qa_at:
            qa_frames[f] = cv2.resize(frame, (640, 360))
        writer.write(frame)
    render_secs = time.time() - t0
    writer.finish()
    print(f"      {n_frames} frames in {render_secs:.1f}s "
          f"({render_secs / n_frames * 1000:.0f} ms/frame)")

    print("[5/5] mux audio + QA contact sheet")
    final = rc.mux(os.path.join(OUT, "video_noaudio.mp4"), mix_path, os.path.join(OUT, "smoke.mp4"))
    print(f"      final: {final}  ({os.path.getsize(final)/1e6:.1f} MB, "
          f"{rc.probe_duration(final):.2f}s)")

    sheet = Image.new("RGB", (640 * 3, 360 * 3), (10, 12, 16))
    for i, f in enumerate(sorted(qa_frames)[:9]):
        img = Image.fromarray(cv2.cvtColor(qa_frames[f], cv2.COLOR_BGR2RGB))
        sheet.paste(img, ((i % 3) * 640, (i // 3) * 360))
    sheet_path = os.path.join(OUT, "qa_contact_sheet.jpg")
    sheet.save(sheet_path, quality=92)
    print(f"      QA sheet: {sheet_path}")
    print(f"\nTOTAL {time.time() - t_start:.1f}s -- smoke test complete.")


if __name__ == "__main__":
    main()
