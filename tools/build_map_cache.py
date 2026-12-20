#!/usr/bin/env python3
"""Build (or verify) the cached 5400x2700 relief master canvas.

Run once after setup; every later render reuses build/cache/relief_world.npz.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import render_core as rc  # noqa: E402


def main():
    t0 = time.time()
    if os.path.exists(rc.CACHE_NPZ):
        size = os.path.getsize(rc.CACHE_NPZ) / 1e6
        print(f"cache already built: {rc.CACHE_NPZ} ({size:.1f} MB)")
    else:
        print("building 5400x2700 relief master (Chaikin smoothing + ridged hillshade)...")
        rc.me.build_or_load_relief_map(rc.naturalearth_path(), rc.CACHE_NPZ)
        print(f"built in {time.time() - t0:.1f}s -> {rc.CACHE_NPZ}")
    country_id, shade, border, names = rc.load_relief(build_if_missing=False)
    print(f"countries: {len(names)}  land px: {(country_id >= 0).sum() / 1e6:.1f}M")
    base = rc.build_base_layer(country_id, shade)
    print("base layer:", base.shape, base.dtype)
    t1 = time.time()
    painter = rc.TerritoryPainter(country_id, border, names, {"test": ["Italy", "France", "Spain"]})
    cam = rc.me.SplineCamera([0, 10], [10, 20], [42, 45], [40, 55])
    M, _ = cam.at(3.0)
    frame = rc.render_map_frame(base, M, painter, {"test": ((68, 72, 226), 0.9)})
    print(f"test frame in {time.time() - t1:.2f}s ->", frame.shape)
    import cv2
    out = os.path.join(rc.REPO, "build", "cache", "relief_preview.jpg")
    cv2.imwrite(out, cv2.resize(frame, (960, 540)))
    print("preview:", out)


if __name__ == "__main__":
    main()
