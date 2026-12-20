#!/usr/bin/env python3
"""Stage 4b — render the 5-minute film.

Consumes build/audio/timings.json (exact beat in/out points from the narration)
and story.json (script beats), then draws 1920x1080 @ 30 fps:

  relief map with PCHIP spline camera  ·  company footprint fills + screen-space
  white borders  ·  rolling gold year pill  ·  chapter titles  ·  left portrait
  cards  ·  bottom-right PiP paintings  ·  city tags  ·  dashed maritime route  ·
  strategic arrow  ·  stat pills  ·  red-and-white X stamps

Usage:
  python3 render_video.py --preview 30 12      # 12 s slice starting at 0:30
  python3 render_video.py --full               # full film + mux + QA sheet
"""
import argparse
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools"))

import cv2
import numpy as np
from PIL import Image, ImageDraw

import render_core as rc
import map_engine as me

W, H, FPS = me.W, me.H, me.FPS
BUILD = os.path.join(REPO, "build")
AUDIO = os.path.join(BUILD, "audio")
ASSETS = os.path.join(REPO, "assets", "generated")

# style-bible palette (BGR)
CRIMSON = (68, 72, 226)     # #E24844
SLATE = (136, 108, 88)      # #586C88
AMBER = (20, 108, 204)      # #CC6C14
TEAL = (162, 146, 48)       # #3092A2
GOLD = (66, 176, 224)       # #E0B042
WHITE = (250, 251, 253)
INK = (18, 20, 24)

TERRITORIES = {
    "eic": ["India", "Bangladesh", "Pakistan", "Sri Lanka", "Myanmar"],
    "us": ["United States of America"],
    "china": ["China"],
    "japan": ["Japan"],
}

# ---------------------------------------------------------------------------
# camera
# ---------------------------------------------------------------------------
SHOTS = {
    # beat index -> list of (u_start, u_end, [(key t=0..1, lon, lat, span), ...])
    0: [(0.0, 1.0, [(0, 25, 18, 262), (1, 62, 8, 200)])],
    1: [(0.0, 1.0, [(0, 8, 42, 150), (0.45, 42, 12, 105), (1, 75, 17, 62)])],
    2: [(0.0, 1.0, [(0, -76, 33, 62), (1, -83.05, 42.33, 29)])],
    3: [(0.0, 1.0, [(0, -79, 36, 56), (1, -73.7, 41.1, 33)])],
    4: [(0.0, 1.0, [(0, 112, 32, 46), (1, 139.7, 35.7, 30)])],
    5: [(0.0, 0.72, [(0, -95, 30, 42), (1, -81.56, 28.39, 30)]),
        (0.72, 1.0, [(0, -86, 33, 33), (1, -94.2, 36.37, 28)])],
    6: [(0.0, 1.0, [(0, 100, 22, 48), (0.45, 114.06, 22.54, 25), (1, 25, 25, 80)])],
    7: [(0.0, 1.0, [(0, -35, 32, 85), (1, -18, 33, 195)])],
    8: [(0.0, 0.26, [(0, -74, 44, 34), (1, -78.88, 42.89, 26)]),
        (0.26, 0.5, [(0, -75.2, 41.4, 27), (1, -73.4, 40.0, 23)]),
        (0.5, 0.76, [(0, -82.4, 29.2, 30), (1, -80.8, 27.7, 26)]),
        (0.76, 1.0, [(0, -122.9, 38.3, 31), (1, -121.9, 37.2, 26)])],
    9: [(0.0, 1.0, [(0, 8, 28, 248), (1, 17, 21, 196)])],
}

PORTRAITS = {
    2: ("portrait-ford.jpg", "HENRY FORD", "1863 – 1947"),
    3: ("portrait-watson.jpg", "THOMAS J. WATSON", "1874 – 1956"),
    4: ("portrait-matsushita.jpg", "KONOSUKE MATSUSHITA", "1894 – 1989"),
}

# One painting per sentence: (u_start, u_end, file, caption).
# Start times are snapped to the nearest speech pause at load time, so cuts land
# on sentence boundaries in the actual narration rather than on arithmetic.
PIP_CUES = {
    0: [(0.02, 0.50, "scene-army.jpg", "THE COMPANY'S OWN ARMY · c. 1800"),
        (0.52, 0.96, "scene-towers.jpg", "THE WORKPLACE · TODAY")],
    1: [(0.02, 0.28, "scene-charter.jpg", "LONDON · 31 DECEMBER 1600"),
        (0.30, 0.52, "scene-committee.jpg", "THE SECRET COMMITTEE"),
        (0.54, 0.96, "scene-fleet.jpg", "THE COMPANY AT SEA")],
    2: [(0.02, 0.30, "scene-assembly.jpg", "HIGHLAND PARK PLANT · 1914"),
        (0.32, 0.96, "scene-ford-inspector.jpg", "THE SOCIOLOGICAL DEPARTMENT")],
    3: [(0.02, 0.52, "scene-rally.jpg", "SONGS OF THE IBM · 1930s"),
        (0.54, 0.96, "scene-camp.jpg", "CHOIRS · CLUBS · SUMMER CAMPS")],
    4: [(0.02, 0.50, "scene-calisthenics.jpg", "MORNING CALISTHENICS"),
        (0.52, 0.96, "scene-dormitory.jpg", "THE COMPANY DORMITORY")],
    5: [(0.02, 0.60, "scene-utilidor.jpg", "UTILIDORS · WALT DISNEY WORLD, 1971"),
        (0.62, 0.96, "scene-cheer.jpg", "THE SATURDAY MORNING CHEER · 1975")],
    6: [(0.02, 0.42, "scene-bootcamp.jpg", "BOOT CAMP · SHENZHEN, 1987"),
        (0.44, 0.92, "scene-campus.jpg", "THE WALLED CAMPUS · SHENZHEN")],
    7: [(0.06, 0.80, "scene-towers.jpg", "PEAK CONGREGATION · 2020")],
    8: [(0.02, 0.40, "scene-union.jpg", "THE UNION VOTE · 2021-22"),
        (0.42, 0.96, "scene-emptyoffice.jpg", "HALF THE COMPANY, GONE")],
    9: [(0.05, 0.96, "scene-emptybuilding.jpg", "THE BUILDING OUTLIVES THE OATH")],
}

CHAPTERS = {
    1: "1600 · THE EAST INDIA COMPANY",
    2: "1914 · THE KNOCK",
    3: "1927 · THE SONGBOOK",
    4: "1945 – 1990 · THE COMPANY HOUSEHOLD",
    5: "1971 · 1975 · TUNNELS AND CHEERS",
    6: "1987 · WOLF CULTURE",
    7: "2020 · PEAK CONGREGATION",
    8: "2021 – 2023 · THE CARD FAILS",
}

CITIES = {
    "calcutta": (88.36, 22.57, "CALCUTTA", "1690"),
    "london": (-0.12, 51.50, "LONDON", "1600"),
    "detroit": (-83.05, 42.33, "DETROIT", "1914"),
    "armonk": (-73.70, 41.10, "ARMONK, N.Y.", "1924"),
    "tokyo": (139.70, 35.70, "TOKYO", ""),
    "orlando": (-81.56, 28.39, "ORLANDO", "1971"),
    "bentonville": (-94.20, 36.37, "BENTONVILLE", "1975"),
    "shenzhen": (114.06, 22.54, "SHENZHEN", "1987"),
    "buffalo": (-78.88, 42.89, "BUFFALO", "2021"),
    "staten": (-74.15, 40.58, "STATEN ISLAND", "2022"),
    "sf": (-122.42, 37.77, "SAN FRANCISCO", "2022"),
}


def ease(u):
    u = 0.0 if u < 0 else (1.0 if u > 1 else u)
    return u * u * (3 - 2 * u)


def clamp01(u):
    return 0.0 if u < 0 else (1.0 if u > 1 else u)


class Film:
    def __init__(self):
        self.story = json.load(open(os.path.join(HERE, "story.json")))
        self.timings = json.load(open(os.path.join(AUDIO, "timings.json")))
        self.beats = self.timings["beats"]
        self.total = self.timings["total"]
        country_id, shade, border, names = rc.load_relief()
        base = rc.build_base_layer(country_id, shade)
        painter = rc.TerritoryPainter(country_id, border, names, TERRITORIES)
        self.scene = rc.MapScene(base, painter)
        self._cards = {}
        self._pips = {}
        # resolve painting windows to absolute seconds, snapped to real pauses
        self.pip_times = {}
        pauses = self.timings.get("pauses", [])
        for bi, cues in PIP_CUES.items():
            b = self.beats[bi]
            out = []
            for u0, u1, name, cap in cues:
                t0 = b["start"] + u0 * b["dur"]
                t1 = b["start"] + u1 * b["dur"]
                if pauses:                      # cut on the sentence, not the maths
                    best = min(pauses, key=lambda p: abs(p[1] - t0))
                    if abs(best[1] - t0) < 1.5:
                        t0 = best[1]
                    best = min(pauses, key=lambda p: abs(p[1] - t1))
                    if abs(best[1] - t1) < 1.5:
                        t1 = best[1]
                out.append((t0, max(t0 + 1.5, t1), name, cap))
            self.pip_times[bi] = out
        # camera splines per shot
        self._cams = {}
        for bi, shots in SHOTS.items():
            b = self.beats[bi]
            out = []
            for u0, u1, keys in shots:
                if len(keys) == 1:                      # static shot: duplicate the key
                    keys = [(0, *keys[0][1:]), (1, *keys[0][1:])]
                t0, t1 = b["start"] + u0 * b["dur"], b["start"] + u1 * b["dur"]
                ts = [t0 + k[0] * (t1 - t0) for k in keys]
                cam = me.SplineCamera(ts, [k[1] for k in keys], [k[2] for k in keys],
                                      [k[3] for k in keys])
                out.append((t0, t1, cam))
            self._cams[bi] = out

    # -- helpers -----------------------------------------------------------
    def beat_at(self, t):
        for i, b in enumerate(self.beats):
            if t < b["end"]:
                return i, b, t - b["start"], (t - b["start"]) / max(1e-6, b["dur"])
        return len(self.beats) - 1, self.beats[-1], 1e9, 1.0

    def cam_at(self, bi, t):
        shots = self._cams[bi]
        for t0, t1, cam in shots:
            if t < t1 or (t0, t1, cam) is shots[-1]:
                return cam.at(t)[0]
        return shots[-1][2].at(t)[0]

    def card(self, name, w, h, radius=22):
        key = (name, w, h, radius)
        if key not in self._cards:
            self._cards[key] = rc.card_from_file(os.path.join(ASSETS, name), w, h, radius)
        return self._cards[key]

    # -- palette -----------------------------------------------------------
    def palette(self, bi, u):
        def ramp(v, up=0.06, down=0.94):
            return v * min(1.0, u / up) * min(1.0, max(0.0, (1.0 - u) / (1 - down))) if u > 1 - down else v * min(1.0, u / up)

        target = {}
        if bi == 1:
            target = {"eic": (CRIMSON, 0.92 * ease(min(1.0, u / 0.35)))}
        elif bi in (2, 3):
            target = {"us": (SLATE, 0.55)}
        elif bi == 4:
            target = {"japan": (TEAL, 0.55)}
        elif bi == 5:
            target = {"us": (SLATE, 0.45)}
        elif bi == 6:
            target = {"china": (AMBER, 0.85 * ease(min(1.0, u / 0.25)))}
        elif bi == 7:
            target = {"eic": (CRIMSON, 0.30), "us": (SLATE, 0.26), "japan": (TEAL, 0.22),
                      "china": (AMBER, 0.34)}
        elif bi == 8:
            target = {"us": (SLATE, 0.26), "china": (AMBER, 0.24), "eic": (CRIMSON, 0.22)}
        return {k: (c, a) for k, (c, a) in target.items() if a > 0.004}


# ---------------------------------------------------------------------------
# drawing primitives
# ---------------------------------------------------------------------------
def pill(d, cx, cy, text, font, fg, bg, outline=None, padx=26, pady=12, radius=18):
    bb = d.textbbox((0, 0), text, font=font)
    w, h = bb[2] - bb[0] + padx * 2, bb[3] - bb[1] + pady * 2
    box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    d.rounded_rectangle(box, radius=radius, fill=bg, outline=outline, width=2 if outline else 0)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), text,
           font=font, fill=fg)
    return w, h


def stat_pill(ov, text, cx, cy, alpha=1.0):
    a = int(240 * clamp01(alpha))
    if a < 4:
        return
    d = ImageDraw.Draw(ov)
    font = me.get_font(me.FONT_EXTRA_BOLD, 30)
    pill(d, cx, cy, text, font, (16, 18, 22, a), (250, 251, 253, a), radius=16)


def city_tag(ov, x, y, name, year="", alpha=1.0):
    a = clamp01(alpha)
    if a < 0.02:
        return
    d = ImageDraw.Draw(ov)
    x = min(max(x, 130), W - 300)
    y = min(max(y, 120), H - 130)
    if y < 200 and x < 780:          # don't sit under the chapter title
        y = 215
    f = me.get_font(me.FONT_EXTRA_BOLD, 21)
    bb = d.textbbox((0, 0), name, font=f)
    w, h = bb[2] - bb[0] + 34, 34
    x0, y0 = x - 17, y - h - 16
    d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(242, 196, 82, int(255 * a)))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=10,
                        fill=(250, 251, 253, int(240 * a)))
    d.text((x0 + 17, y0 + 6), name, font=f, fill=(18, 20, 24, int(255 * a)))
    if year:
        fy = me.get_font(me.FONT_BOLD, 17)
        bb2 = d.textbbox((0, 0), year, font=fy)
        d.rounded_rectangle([x0 + w + 6, y0 + 4, x0 + w + 6 + (bb2[2] - bb2[0]) + 20, y0 + h - 4],
                            radius=8, fill=(26, 29, 36, int(225 * a)))
        d.text((x0 + w + 16, y0 + 8), year, font=fy, fill=(242, 196, 82, int(255 * a)))


def stamp(ov, cx, cy, r=46, alpha=1.0):
    a = clamp01(alpha)
    if a < 0.03:
        return
    d = ImageDraw.Draw(ov)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 236, 215, int(230 * a)),
              outline=(226, 72, 68, int(255 * a)), width=5)
    w = int(9 * (r / 46) * (0.6 + 0.4 * a))
    d.line([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45],
           fill=(226, 72, 68, int(255 * a)), width=w)
    d.line([cx + r * 0.45, cy - r * 0.45, cx - r * 0.45, cy + r * 0.45],
           fill=(226, 72, 68, int(255 * a)), width=w)


def chapter_title(ov, text, alpha=1.0):
    a = clamp01(alpha)
    if a < 0.02:
        return
    d = ImageDraw.Draw(ov)
    f = me.get_font(me.FONT_BLACK_ITALIC, 44)
    d.text((99, 101), text, font=f, fill=(0, 0, 0, int(120 * a)))
    d.text((96, 98), text, font=f, fill=(255, 255, 255, int(255 * a)))
    bb = d.textbbox((96, 98), text, font=f)
    d.rectangle([96, bb[3] + 12, 96 + 92, bb[3] + 17], fill=(224, 176, 66, int(240 * a)))


def double_finger_line(d, pts, color, width=4, dash=16, gap=11, phase=0.0):
    """Dashed polyline in screen space, dash phase animates for motion."""
    dist = phase
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 1:
            continue
        ux, uy = (x1 - x0) / seg, (y1 - y0) / seg
        t = -(dist % (dash + gap))
        while t < seg:
            s, e = max(0.0, t), min(seg, t + dash)
            if e > s:
                d.line([x0 + ux * s, y0 + uy * s, x0 + ux * e, y0 + uy * e],
                       fill=color, width=width)
            t += dash + gap
        dist += seg


def tapered_arrow(d, p0, p1, color, width=13, alpha=255):
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - math.hypot(x1 - x0, y1 - y0) * 0.16
    pts = []
    for i in range(26):
        u = i / 25.0
        x = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1
        y = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1
        pts.append((x, y))
    for i in range(len(pts) - 1):
        w = max(2, int(width * (0.18 + 0.82 * (i / (len(pts) - 1)))))
        c = color[:3] + (alpha,)
        d.line([pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]], fill=c, width=w)
    # arrowhead
    ux, uy = pts[-1][0] - pts[-3][0], pts[-1][1] - pts[-3][1]
    n = math.hypot(ux, uy) or 1
    ux, uy = ux / n, uy / n
    hx, hy = -uy, ux
    size = width * 2.3
    d.polygon([(pts[-1][0] + ux * size * 0.5, pts[-1][1] + uy * size * 0.5),
               (pts[-1][0] - ux * size * 0.6 + hx * size * 0.6,
                pts[-1][1] - uy * size * 0.6 + hy * size * 0.6),
               (pts[-1][0] - ux * size * 0.6 - hx * size * 0.6,
                pts[-1][1] - uy * size * 0.6 - hy * size * 0.6)],
              fill=color[:3] + (alpha,))


# ---------------------------------------------------------------------------
# frame
# ---------------------------------------------------------------------------
def draw_frame(film, t):
    bi, beat, tr, u = film.beat_at(t)
    M = film.cam_at(bi, t)
    frame = film.scene.frame(M, film.palette(bi, u))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    def proj(lon, lat):
        x, y = me.lonlat_to_map(lon, lat)
        return float(x * M[0, 0] + M[0, 2]), float(y * M[1, 1] + M[1, 2])

    # --- chapter title / main title
    if bi in CHAPTERS:
        a = ease(min(1.0, max(0.0, (t - beat["start"]) / 0.7))) * \
            ease(min(1.0, max(0.0, (beat["end"] - t) / 0.9)))
        chapter_title(ov, CHAPTERS[bi], a)
    title_alpha = 0.0
    if bi == 0:
        title_alpha = ease(min(1.0, max(0.0, (t - 0.3) / 1.0))) * \
            ease(min(1.0, max(0.0, (beat["end"] - t) / 1.2)))
    if bi == 9 and u > 0.72:
        title_alpha = ease(min(1.0, (u - 0.72) / 0.18))

    # --- year pill
    years = {0: "1800", 2: "1914", 3: "1927", 4: "1950", 7: "2020", 9: "2026"}
    if bi == 1:
        yr = int(1600 + 200 * ease(min(1.0, u / 0.36)))
        year_text = f"{yr}"
    elif bi == 5:
        year_text = "1971" if u < 0.55 else "1975"
    elif bi == 6:
        year_text = f"{1987 + int(32 * ease(min(1.0, max(0.0, (u - 0.55) / 0.3))))}"
    elif bi == 8:
        year_text = "2021" if u < 0.5 else "2022"
    else:
        year_text = years.get(bi, "")
    if year_text:
        d = ImageDraw.Draw(ov)
        rc.draw_timeline(ov, year_text)

    # --- portrait card
    if bi in PORTRAITS and os.path.exists(os.path.join(ASSETS, PORTRAITS[bi][0])):
        name, label, yrs = PORTRAITS[bi]
        card = film.card(name, 370, 520)
        a = ease(min(1.0, max(0.0, (t - beat["start"] - 0.35) / 0.8))) * \
            ease(min(1.0, max(0.0, (beat["end"] - t - 0.5) / 0.7)))
        rc.draw_portrait(ov, card, label, yrs, alpha=a,
                         slide_u=clamp01((t - beat["start"]) / 1.1))

    # --- PiP painting: one per sentence, cross-faded
    for t0, t1, name, caption in film.pip_times.get(bi, ()):
        if t0 - 0.35 <= t <= t1 + 0.35:
            if name not in film._pips:
                img = cv2.imread(os.path.join(ASSETS, name), cv2.IMREAD_COLOR)
                film._pips[name] = img
            img = film._pips[name]
            if img is None:
                continue
            local = max(0.0, t - t0)
            a = ease(min(1.0, max(0.0, (t - t0) / 0.35))) * \
                ease(min(1.0, max(0.0, (t1 - t) / 0.35)))
            if a > 0.01:
                rc.draw_pip(ov, img, local, max(1.0, t1 - t0), caption, alpha=a)

    # --- beat-specific graphics
    if bi == 0:
        if 0.13 < u < 0.46:
            stat_pill(ov, "≈ 260,000 MEN", W / 2, 316, ease(min(1.0, (u - 0.13) / 0.08)))
        if 0.52 < u < 0.80:
            stat_pill(ov, "⅕ OF HUMANITY", W / 2, 316, ease(min(1.0, (u - 0.52) / 0.08)))

    if bi == 1:
        # dashed maritime route: London -> Cape -> Bombay
        if u < 0.62:
            route = [(-0.12, 51.50), (-9.5, 43.5), (-13.0, 36.0), (-18.0, 28.0),
                     (-17.5, 14.7), (-8.0, 4.5), (5.0, -2.0), (11.5, -22.0),
                     (18.5, -34.5), (35.0, -24.0), (45.0, -8.0), (55.0, 8.0),
                     (68.0, 18.0), (72.83, 18.95)]
            pts = [proj(lon, lat) for lon, lat in route]
            double_finger_line(d, pts, (82, 204, 246, int(235 * ease(min(1.0, u / 0.12)))), 4,
                               phase=u * 240)
        for key, u_on in (("london", 0.02), ("calcutta", 0.55)):
            if u > u_on:
                x, y, nm, yr = CITIES[key]
                px, py = proj(x, y)
                if 0 < px < W and 0 < py < H:
                    city_tag(ov, px, py, nm, yr, min(1.0, (u - u_on) / 0.15))

    if bi in (2, 3, 4):
        key = {2: "detroit", 3: "armonk", 4: "tokyo"}[bi]
        x, y, nm, yr = CITIES[key]
        px, py = proj(x, y)
        if 0 < px < W and 0 < py < H:
            city_tag(ov, px, py, nm, yr, ease(min(1.0, u / 0.2)))

    if bi == 2 and u > 0.72:
        stamp(ov, 237, 412, 52, ease(min(1.0, (u - 0.72) / 0.12)))

    if bi == 5:
        key = "orlando" if u < 0.72 else "bentonville"
        x, y, nm, yr = CITIES[key]
        px, py = proj(x, y)
        if 0 < px < W and 0 < py < H:
            city_tag(ov, px, py, nm, yr, ease(min(1.0, (u - (0.0 if u < 0.72 else 0.72)) / 0.15)))

    if bi == 5 and u > 0.73:
        a = ease(min(1.0, (u - 0.73) / 0.10))
        ox, oy = proj(-81.56, 28.39)
        bx, by = proj(-94.20, 36.37)
        if -150 < ox < W + 150 and -150 < oy < H + 150:
            tapered_arrow(d, (ox, oy), (bx, by), (242, 196, 82), 11, int(225 * a))

    if bi == 6:
        x, y, nm, yr = CITIES["shenzhen"]
        px, py = proj(x, y)
        if 0 < px < W and 0 < py < H:
            city_tag(ov, px, py, nm, yr, ease(min(1.0, u / 0.2)))
        if u > 0.70:
            a = ease(min(1.0, (u - 0.70) / 0.12))
            wx, wy = proj(-77.03, 38.90)
            sx, sy = proj(114.06, 22.54)
            if -200 < wx < W + 200 and -200 < wy < H + 200:
                tapered_arrow(d, (sx, sy), (wx, wy), (242, 196, 82), 12, int(235 * a))

    if bi == 7:
        if 0.12 < u < 0.62:
            stat_pill(ov, "≈ $5,000,000,000,000", W / 2, 178,
                      ease(min(1.0, (u - 0.12) / 0.08)))

    if bi == 8:
        if u > 0.02:
            stat_pill(ov, "47,000,000 QUITS · 2021", W - 330, 128,
                      ease(min(1.0, (u - 0.02) / 0.1)))
        shots = ((0.00, 0.26, "buffalo"), (0.26, 0.50, "staten"),
                 (0.50, 0.76, "orlando"), (0.76, 1.01, "sf"))
        for u0, u1, key in shots:
            if u0 <= u < u1:
                x, y, nm, yr = CITIES[key]
                px, py = proj(x, y)
                # slam in just after the cut, so the cut itself reads clean
                if 0 < px < W and 40 < py < H:
                    stamp(ov, px, py - 26, 40, ease(min(1.0, (u - u0) / 0.07)))
                break

    if title_alpha > 0.01:
        rc.draw_title(ov, "Bizarre Corporate Workplaces", "THAT OPERATE LIKE SECRET SOCIETIES",
                      y=150, alpha=title_alpha, scale=0.78)

    frame = rc.flatten(frame, ov)
    return frame


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", nargs=2, type=float, metavar=("START", "SECONDS"))
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--fps-cap", type=int, default=0, help="render every Nth frame only (debug)")
    args = ap.parse_args()

    film = Film()
    total = film.timings["total"]
    os.makedirs(BUILD, exist_ok=True)

    if args.preview:
        t0, secs = args.preview
        out = os.path.join(BUILD, "preview.mp4")
        n = int(secs * FPS)
    else:
        t0, secs = 0.0, total
        out = os.path.join(BUILD, "video_noaudio.mp4")
        n = int(round(total * FPS))

    writer = rc.VideoWriter(out)
    qa = {}
    qa_at = {int(t0 * FPS + i * (secs * FPS) / 9) for i in range(9)} if args.full else set()
    started = time.time()

    for i in range(n):
        t = t0 + i / FPS
        frame = draw_frame(film, t)
        if i in qa_at:
            qa[i] = cv2.resize(frame, (640, 360))
        writer.write(frame)
        if i % 300 == 0:
            el = time.time() - started
            rate = el / (i + 1)
            print(f"  frame {i}/{n}  {rate*1000:.0f} ms/f  eta {rate*(n-i-1)/60:.1f} min",
                  flush=True)
    writer.finish()
    elapsed = time.time() - started
    print(f"rendered {n} frames in {elapsed/60:.1f} min ({elapsed/n*1000:.0f} ms/frame)")

    if args.full:
        final = rc.mux(out, os.path.join(AUDIO, "mix.wav"),
                       os.path.join(BUILD, "corporate-secret-societies.mp4"))
        print("final:", final, f"{os.path.getsize(final)/1e6:.1f} MB",
              f"{rc.probe_duration(final):.1f}s")
        sheet = Image.new("RGB", (640 * 3, 360 * 3), (10, 12, 16))
        for j, idx in enumerate(sorted(qa)[:9]):
            sheet.paste(Image.fromarray(cv2.cvtColor(qa[idx], cv2.COLOR_BGR2RGB)),
                        ((j % 3) * 640, (j // 3) * 360))
        sheet_path = os.path.join(BUILD, "qa.jpg")
        sheet.save(sheet_path, quality=92)
        print("QA:", sheet_path)
    else:
        print("preview:", out)


if __name__ == "__main__":
    main()
