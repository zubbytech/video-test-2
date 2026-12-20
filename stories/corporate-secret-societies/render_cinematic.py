#!/usr/bin/env python3
"""Stage 4c — the CINEMATIC cut.

The map-and-pip cut told the story clearly but read as a slideshow. This build
throws the paintings full-frame and gives every sentence its own shot, with a
camera move inside it:

  dolly push   ·  pull-back reveal  ·  truck left/right  ·  tilt
  accelerating punch-in (dolly into a detail)  ·  slow drift

Shots are cut on the real speech pauses, joined by hard cuts for rhythm and by
dissolves / dips-to-black / whips where the film changes era. Everything then
goes through one photographic finish — teal-shadow / warm-highlight grade,
filmic S-curve, animated grain, vignette — so the relief-map inserts and the
paintings live in the same world instead of looking like different videos.

Usage:
  python3 render_cinematic.py --preview 0 60      # first 60 s
  python3 render_cinematic.py --seg 200 30        # 30 s slice at 3:20
  python3 render_cinematic.py --full              # film + mux + QA sheet
"""
import argparse
import json
import math
import os
import sys
import time
from collections import OrderedDict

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

CRIMSON = (68, 72, 226)
SLATE = (136, 108, 88)
AMBER = (20, 108, 204)
TEAL = (162, 146, 48)
GOLD = (224, 176, 66)          # RGB
WHITE = (250, 251, 253)

# ---------------------------------------------------------------------------
# easing
# ---------------------------------------------------------------------------


def _smooth(u):
    return u * u * (3 - 2 * u)


def _accel(u):
    return u ** 2.3


def _decel(u):
    return 1.0 - (1.0 - u) ** 2.3


def _linear(u):
    return u


EASE = {"smooth": _smooth, "accel": _accel, "decel": _decel, "linear": _linear}


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def c01(v):
    return clamp(v, 0.0, 1.0)


# ---------------------------------------------------------------------------
# the shot list — one shot per sentence, cut on the resolved speech pauses
# ---------------------------------------------------------------------------
# kind   paint
# move   push | pull | pan_l | pan_r | tilt_u | tilt_d | diag
# z      (zoom at cut-in, zoom at cut-out)   1.0 = whole plate
# f0/f1  focus point inside the plate at cut-in / cut-out (0..1)
# tin    transition INTO this shot: (kind, frames)
#
# Boundaries are snapped to the nearest detected speech pause at load time, so
# every cut lands on a sentence edge. Long scenes are covered by a reframe:
# two shots on the same painting at different crops, cut on a pause.
SHOTS = [
    # ---- hook -------------------------------------------------------------
    dict(kind="paint", t0=0.00, t1=12.40, img="scene-army.jpg", move="push",
         z=(1.00, 1.09), f0=(0.50, 0.56), f1=(0.50, 0.50), ease="smooth",
         cap=("THE COMPANY'S OWN ARMY", "c. 1800"), grade="hist", tin=("fade", 20)),
    dict(kind="paint", t0=12.40, t1=24.30, img="scene-towers.jpg", move="tilt_u",
         z=(1.08, 1.11), f0=(0.52, 0.66), f1=(0.52, 0.42), ease="smooth",
         cap=("THE WORKPLACE", "TODAY"), grade="cool", tin=("cut", 0)),
    # ---- 1600 -------------------------------------------------------------
    dict(kind="paint", t0=24.30, t1=36.00, img="scene-charter.jpg", move="pan_r",
         z=(1.07, 1.08), f0=(0.38, 0.52), f1=(0.62, 0.50), ease="smooth",
         cap=("LONDON", "31 DECEMBER 1600"), grade="hist", tin=("dip", 16)),
    dict(kind="paint", t0=36.00, t1=47.15, img="scene-committee.jpg", move="push",
         z=(1.03, 1.16), f0=(0.50, 0.52), f1=(0.45, 0.48), ease="smooth",
         cap=("THE SECRET COMMITTEE", "orders hidden from its own shareholders"),
         grade="hist", tin=("cut", 0)),
    dict(kind="paint", t0=47.15, t1=56.20, img="scene-fleet.jpg", move="pan_r",
         z=(1.05, 1.07), f0=(0.40, 0.55), f1=(0.58, 0.51), ease="smooth",
         cap=("THE COMPANY AT SEA", "a private navy"), grade="hist", tin=("cut", 0)),
    dict(kind="paint", t0=56.20, t1=65.25, img="scene-fleet.jpg", move="push",
         z=(1.14, 1.22), f0=(0.52, 0.56), f1=(0.50, 0.50), ease="smooth",
         cap=("THE COMPANY AT SEA", "a private navy"), grade="hist", tin=("cut", 0)),
    # ---- 1914 -------------------------------------------------------------
    dict(kind="paint", t0=65.25, t1=75.15, img="scene-assembly.jpg", move="pan_l",
         z=(1.08, 1.09), f0=(0.64, 0.52), f1=(0.36, 0.52), ease="smooth",
         cap=("HIGHLAND PARK PLANT", "1914 · five dollars a day"), grade="warm",
         tin=("dip", 14)),
    dict(kind="paint", t0=75.15, t1=95.40, img="scene-ford-inspector.jpg", move="push",
         z=(1.02, 1.13), f0=(0.50, 0.52), f1=(0.54, 0.47), ease="smooth",
         cap=("THE SOCIOLOGICAL DEPARTMENT", "200 investigators · the knock"),
         grade="warm", tin=("cut", 0)),
    # ---- 1927 -------------------------------------------------------------
    dict(kind="paint", t0=95.40, t1=110.94, img="scene-rally.jpg", move="pull",
         z=(1.14, 1.03), f0=(0.50, 0.48), f1=(0.50, 0.50), ease="decel",
         cap=("SONGS OF THE IBM", "1930s · dawn rallies"), grade="warm",
         tin=("dissolve", 20)),
    dict(kind="paint", t0=110.94, t1=124.95, img="scene-camp.jpg", move="pan_r",
         z=(1.06, 1.07), f0=(0.36, 0.54), f1=(0.64, 0.50), ease="smooth",
         cap=("CHOIRS · CLUBS · SUMMER CAMPS", "a dress code on your own time"),
         grade="warm", tin=("dissolve", 20)),
    # ---- 1945-1990 --------------------------------------------------------
    dict(kind="paint", t0=124.95, t1=134.25, img="scene-calisthenics.jpg", move="tilt_d",
         z=(1.12, 1.07), f0=(0.50, 0.38), f1=(0.50, 0.62), ease="smooth",
         cap=("MORNING CALISTHENICS", "Japan · on the radio"), grade="cool",
         tin=("cut", 0)),
    dict(kind="paint", t0=134.25, t1=145.65, img="scene-dormitory.jpg", move="push",
         z=(1.03, 1.12), f0=(0.50, 0.50), f1=(0.47, 0.55), ease="smooth",
         cap=("THE COMPANY DORMITORY", "the salaryman as household member"),
         grade="cool", tin=("cut", 0)),
    # ---- 1971 / 1975 ------------------------------------------------------
    dict(kind="paint", t0=145.65, t1=157.00, img="scene-utilidor.jpg", move="push",
         z=(1.00, 1.09), f0=(0.50, 0.54), f1=(0.50, 0.50), ease="smooth",
         cap=("UTILIDORS", "Walt Disney World · 1971"), grade="teal",
         tin=("dip", 16)),
    dict(kind="paint", t0=157.00, t1=168.60, img="scene-utilidor.jpg", move="push",
         z=(1.12, 1.20), f0=(0.46, 0.56), f1=(0.50, 0.50), ease="smooth",
         cap=("UTILIDORS", "Walt Disney World · 1971"), grade="teal", tin=("cut", 0)),
    dict(kind="paint", t0=168.60, t1=183.40, img="scene-cheer.jpg", move="pan_l",
         z=(1.08, 1.09), f0=(0.62, 0.52), f1=(0.38, 0.52), ease="smooth",
         cap=("THE SATURDAY MORNING CHEER", "Walmart · 1975"), grade="warm",
         tin=("cut", 0)),
    # ---- 1987 -------------------------------------------------------------
    dict(kind="paint", t0=183.40, t1=196.90, img="scene-bootcamp.jpg", move="push",
         z=(1.02, 1.13), f0=(0.50, 0.50), f1=(0.51, 0.45), ease="smooth",
         cap=("BOOT CAMP", "Shenzhen · 1987"), grade="cool", tin=("dissolve", 20)),
    dict(kind="paint", t0=196.90, t1=206.50, img="scene-campus.jpg", move="diag",
         z=(1.05, 1.10), f0=(0.58, 0.55), f1=(0.44, 0.45), ease="smooth",
         cap=("THE WALLED CAMPUS", "a town of copied European streets"),
         grade="warm", tin=("cut", 0)),
    dict(kind="paint", t0=206.50, t1=217.25, img="scene-campus.jpg", move="push",
         z=(1.14, 1.22), f0=(0.48, 0.48), f1=(0.44, 0.44), ease="smooth",
         cap=("THE WALLED CAMPUS", "a town of copied European streets"),
         grade="warm", tin=("cut", 0)),
    # ---- 2020 -------------------------------------------------------------
    dict(kind="paint", t0=217.25, t1=236.45, img="scene-towers.jpg", move="pull",
         z=(1.16, 1.02), f0=(0.50, 0.46), f1=(0.50, 0.50), ease="decel",
         cap=("PEAK CONGREGATION", "2020 · five trillion dollars"), grade="cool",
         tin=("cut", 0)),
    # ---- the card fails ---------------------------------------------------
    dict(kind="paint", t0=236.45, t1=252.35, img="scene-union.jpg", move="push",
         z=(1.04, 1.13), f0=(0.50, 0.52), f1=(0.51, 0.47), ease="smooth",
         cap=("THE UNION VOTE", "Buffalo · 2021"), grade="warm", tin=("dissolve", 18)),
    dict(kind="paint", t0=252.35, t1=263.50, img="scene-emptyoffice.jpg", move="pan_l",
         z=(1.07, 1.08), f0=(0.60, 0.52), f1=(0.40, 0.52), ease="smooth",
         cap=("HALF THE COMPANY, GONE", "the pledge nobody signed"), grade="cool",
         tin=("cut", 0)),
    dict(kind="paint", t0=263.50, t1=275.60, img="scene-emptyoffice.jpg", move="push",
         z=(1.10, 1.16), f0=(0.48, 0.54), f1=(0.46, 0.50), ease="smooth",
         cap=("HALF THE COMPANY, GONE", "the pledge nobody signed"), grade="cool",
         tin=("cut", 0)),
    # ---- legacy -----------------------------------------------------------
    dict(kind="paint", t0=275.60, t1=288.50, img="scene-emptybuilding.jpg", move="push",
         z=(1.00, 1.08), f0=(0.50, 0.57), f1=(0.50, 0.52), ease="smooth",
         cap=("THE BUILDING OUTLIVES THE OATH", "four centuries on"), grade="cool",
         tin=("dissolve", 24)),
    dict(kind="paint", t0=288.50, t1=306.30, img="scene-emptybuilding.jpg", move="push",
         z=(1.10, 1.15), f0=(0.50, 0.56), f1=(0.52, 0.48), ease="smooth",
         cap=("THE BUILDING OUTLIVES THE OATH", "four centuries on"), grade="cool",
         tin=("cut", 0)),
]

CHAPTERS = [
    (24.11, "1600", "THE EAST INDIA COMPANY"),
    (65.12, "1914", "THE KNOCK"),
    (95.25, "1927", "THE SONGBOOK"),
    (124.80, "1945—1990", "THE COMPANY HOUSEHOLD"),
    (145.51, "1971 · 1975", "TUNNELS AND CHEERS"),
    (182.51, "1987", "WOLF CULTURE"),
    (215.94, "2020", "PEAK CONGREGATION"),
    (236.29, "2021—2023", "THE CARD FAILS"),
    (275.68, "AFTER", "THE EMPTY BUILDING"),
]

FACTS = [
    (3.4, 6.8, "≈ 260,000 MEN"),
    (8.4, 11.8, "⅕ OF HUMANITY"),
    (219.2, 223.0, "$5,000,000,000,000"),
    (237.8, 241.6, "47,000,000 QUITS · 2021"),
]

TITLE = ("BIZARRE CORPORATE WORKPLACES", "THAT OPERATE LIKE SECRET SOCIETIES")
TITLE_IN, TITLE_OUT = 0.55, 5.10
END_TEXT = ("EVERY SECRET SOCIETY SURVIVES ON ONE PROMISE",
            "that the inside is worth the initiation.")
END_IN, END_BLACK = 300.6, 302.4

# ---------------------------------------------------------------------------
# grade + grain
# ---------------------------------------------------------------------------
GRADES = {
    #            lift  gain   gamma  sat   shadow-tint (B,G,R mul)
    "warm":  (2, 1.01, 0.99, 0.98, (0.995, 1.0, 1.01)),
    "cool":  (2, 1.00, 1.00, 0.97, (1.015, 1.005, 0.99)),
    "hist":  (3, 1.00, 0.98, 0.92, (0.995, 1.0, 1.005)),
    "teal":  (2, 1.00, 1.00, 0.96, (1.02, 1.005, 0.99)),
    "map":   (2, 1.01, 1.00, 0.95, (1.005, 1.0, 1.0)),
}

_LUT_CACHE = {}


def lut_for(kind):
    if kind in _LUT_CACHE:
        return _LUT_CACHE[kind]
    lift, gain, gamma, _sat, tint = GRADES[kind]
    x = np.arange(256, dtype=np.float32) / 255.0
    v = np.power(np.clip(x, 0, 1), gamma)
    # filmic S-curve: deepen the toe, roll the shoulder
    v = v + 0.07 * (v - 0.5) * (1.0 - np.abs(2.0 * v - 1.0))
    v = np.clip(v * gain + lift / 255.0, 0.0, 1.0) * 255.0
    lut = np.zeros((1, 256, 3), np.uint8)
    for c in range(3):                      # BGR tint
        lut[0, :, c] = np.clip(v * tint[c], 0, 255).astype(np.uint8)
    _LUT_CACHE[kind] = lut
    return lut


_GRAIN = []


def grains():
    if not _GRAIN:
        for i in range(6):
            rng = np.random.default_rng(1234 + i)
            g = np.clip(rng.normal(128, 27, (H, W)), 0, 255).astype(np.uint8)
            _GRAIN.append(cv2.cvtColor(g, cv2.COLOR_GRAY2BGR))
    return _GRAIN


_SCRIM0 = None


def scrim(frame, k):
    """Soft centred darkening so centred type reads over busy footage."""
    global _SCRIM0
    if k <= 0.01:
        return frame
    if _SCRIM0 is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W / 2.0) / (W / 2.0)
        ny = (yy - H / 2.0) / (H / 2.0)
        r = np.sqrt((nx * 0.8) ** 2 + (ny * 0.8) ** 2)
        _SCRIM0 = np.clip(0.40 + 0.60 * (r ** 1.6), 0.0, 1.0)
    m = ((1.0 - k) + k * _SCRIM0) * 255.0
    m8 = np.repeat(m.astype(np.uint8)[:, :, None], 3, axis=2)
    cv2.multiply(frame, m8, dst=frame, scale=1.0 / 255.0)
    return frame


_VIG = None


def vignette():
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W / 2.0) / (W / 2.0)
        ny = (yy - H / 2.0) / (H / 2.0)
        r = np.sqrt(nx ** 2 + ny ** 2) / math.sqrt(2.0)
        m = (1.0 - 0.20 * (r ** 2.0)).astype(np.float32)[:, :, None]
        _VIG = np.repeat((m * 255).astype(np.uint8), 3, axis=2)
    return _VIG


def finish(frame, kind, fr, grain=1.0):
    """One photographic finish for every shot in the film."""
    lut = lut_for(kind)
    sat = GRADES[kind][3]
    graded = cv2.LUT(frame, lut)
    if sat < 0.999:
        luma = cv2.cvtColor(graded, cv2.COLOR_BGR2GRAY)
        cv2.addWeighted(graded, sat, cv2.cvtColor(luma, cv2.COLOR_GRAY2BGR),
                        1.0 - sat, 0.0, dst=graded)
    if grain > 0:
        g = grains()[fr % 6]
        cv2.addWeighted(graded, 1.0, g, 0.026 * grain, -3.3, dst=graded)
    cv2.multiply(graded, vignette(), dst=graded, scale=1.0 / 255.0)
    return graded


# ---------------------------------------------------------------------------
# shots
# ---------------------------------------------------------------------------
class PaintShot:
    def __init__(self, spec, cache):
        self.s = spec
        self.cache = cache
        self.t0, self.t1 = spec["t0"], spec["t1"]

    def plate(self):
        name = self.s["img"]
        if name not in self.cache:
            if len(self.cache) > 3:
                self.cache.popitem(last=False)
            self.cache[name] = cv2.imread(os.path.join(ASSETS, name), cv2.IMREAD_COLOR)
            if self.cache[name] is None:
                raise FileNotFoundError(name)
        self.cache.move_to_end(name)
        return self.cache[name]

    def frame(self, t):
        s = self.s
        u = c01((t - self.t0) / max(1e-6, self.t1 - self.t0))
        e = EASE[s["ease"]](u)
        img = self.plate()
        ph, pw = img.shape[:2]
        z = s["z"][0] + (s["z"][1] - s["z"][0]) * e
        fx = s["f0"][0] + (s["f1"][0] - s["f0"][0]) * e
        fy = s["f0"][1] + (s["f1"][1] - s["f0"][1]) * e
        cw = pw / z
        ch = ph / z
        x0 = clamp(fx * pw - cw / 2.0, 0.0, pw - cw)
        y0 = clamp(fy * ph - ch / 2.0, 0.0, ph - ch)
        M = np.array([[W / cw, 0.0, -x0 * W / cw],
                      [0.0, H / ch, -y0 * H / ch]], np.float32)
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_REPLICATE)


class MapShot:
    """Relief map insert, same finish as the paintings."""

    def __init__(self, spec, scene):
        self.s = spec
        self.scene = scene
        self.t0, self.t1 = spec["t0"], spec["t1"]
        keys = spec["cam"]
        ts = [self.t0 + k[0] * (self.t1 - self.t0) for k in keys]
        self.cam = me.SplineCamera(ts, [k[1] for k in keys], [k[2] for k in keys],
                                   [k[3] for k in keys])

    def frame(self, t):
        M = self.cam.at(clamp(t, self.t0, self.t1))[0]
        return self.scene.frame(M, self.s["fills"])


# ---------------------------------------------------------------------------
# typography
# ---------------------------------------------------------------------------
def tracked(d, xy, text, font, fill, tracking=0.0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += font.getlength(ch) + tracking
    return x


def tracked_w(text, font, tracking=0.0):
    return sum(font.getlength(c) for c in text) + tracking * max(0, len(text) - 1)


class Typo:
    def __init__(self):
        self.f_cap = me.get_font(me.FONT_BOLD, 31)
        self.f_sub = me.get_font(me.FONT_SEMIBOLD, 22)
        self.f_chap_year = me.get_font(me.FONT_BLACK_ITALIC, 30)
        self.f_chap = me.get_font(me.FONT_BOLD, 25)
        self.f_fact = me.get_font(me.FONT_BLACK, 58)
        self.f_title = me.get_font(me.FONT_BLACK_ITALIC, 74)
        self.f_title2 = me.get_font(me.FONT_BOLD, 31)
        self.f_end = me.get_font(me.FONT_BOLD, 34)
        self.f_end2 = me.get_font(me.FONT_SEMIBOLD, 24)

    # -- lower-left caption -------------------------------------------------
    def caption(self, d, cap, alpha):
        if alpha <= 0.01:
            return None
        a = int(255 * c01(alpha))
        main, sub = cap
        x, y = 96, H - 132
        d.rectangle([x, y - 22, x + 56, y - 18], fill=GOLD + (a,))
        sh = (0, 0, 0, int(a * 0.55))
        tracked(d, (x + 2, y + 2), main, self.f_cap, sh, 2.2)
        tracked(d, (x, y), main, self.f_cap, WHITE + (a,), 2.2)
        tracked(d, (x + 2, y + 44), sub, self.f_sub, sh, 1.6)
        tracked(d, (x, y + 42), sub, self.f_sub, GOLD + (int(a * 0.95),), 1.6)
        return (x - 4, y - 26, x + 980, y + 78)

    # -- top-left chapter label --------------------------------------------
    def chapter(self, d, year, label, alpha):
        if alpha <= 0.01:
            return None
        a = int(255 * c01(alpha))
        x, y = 96, 84
        d.rectangle([x, y + 44, x + 44, y + 47], fill=GOLD + (a,))
        tracked(d, (x, y + 6), year, self.f_chap_year, GOLD + (a,), 1.5)
        tracked(d, (x, y + 56), label, self.f_chap, WHITE + (int(a * 0.92),), 3.4)
        return (x - 4, y, x + 760, y + 100)

    # -- bottom-centre fact card -------------------------------------------
    def fact(self, d, text, alpha):
        if alpha <= 0.01:
            return None
        a = int(255 * c01(alpha))
        w = tracked_w(text, self.f_fact, 1.0)
        x = (W - w) / 2.0
        y = H - 268
        tracked(d, (x + 3, y + 3), text, self.f_fact, (0, 0, 0, int(a * 0.6)), 1.0)
        tracked(d, (x, y), text, self.f_fact, WHITE + (a,), 1.0)
        return (int(x) - 6, y - 36, int(x + w) + 8, y + 78)

    # -- opening title / closing card --------------------------------------
    def title(self, d, a1, a2):
        if a1 <= 0.01 and a2 <= 0.01:
            return None
        w = tracked_w(TITLE[0], self.f_title, 1.5)
        x = (W - w) / 2.0
        y = H / 2 - 92
        if a1 > 0.01:
            a = int(255 * a1)
            tracked(d, (x + 4, y + 4), TITLE[0], self.f_title, (0, 0, 0, int(a * 0.55)), 1.5)
            tracked(d, (x, y), TITLE[0], self.f_title, WHITE + (a,), 1.5)
        if a2 > 0.01:
            a = int(255 * a2)
            d.rectangle([W / 2 - 84, y - 46, W / 2 + 84, y - 42], fill=GOLD + (a,))
            w2 = tracked_w(TITLE[1], self.f_title2, 5.0)
            tracked(d, ((W - w2) / 2.0 + 3, y + 123), TITLE[1], self.f_title2,
                    (0, 0, 0, int(a * 0.5)), 5.0)
            tracked(d, ((W - w2) / 2.0, y + 120), TITLE[1], self.f_title2,
                    (238, 240, 244, int(a * 0.96)), 5.0)
        return (int((W - w) / 2.0) - 10, int(y) - 10, int((W + w) / 2.0) + 10, int(y) + 200)

    def endcard(self, d, a):
        if a <= 0.01:
            return None
        al = int(255 * a)
        w = tracked_w(END_TEXT[0], self.f_end, 2.6)
        tracked(d, ((W - w) / 2.0, H / 2 - 46), END_TEXT[0], self.f_end, WHITE + (al,), 2.6)
        w2 = tracked_w(END_TEXT[1], self.f_end2, 1.4)
        tracked(d, ((W - w2) / 2.0, H / 2 + 14), END_TEXT[1], self.f_end2,
                (GOLD[0], GOLD[1], GOLD[2], int(al * 0.9)), 1.4)
        d.rectangle([W / 2 - 54, H / 2 - 86, W / 2 + 54, H / 2 - 83], fill=GOLD + (al,))
        return (int((W - w) / 2.0) - 10, int(H / 2) - 100, int((W + w) / 2.0) + 10, int(H / 2) + 60)


# ---------------------------------------------------------------------------
# film
# ---------------------------------------------------------------------------
class Film:
    def __init__(self):
        self.timings = json.load(open(os.path.join(AUDIO, "timings.json")))
        self.total = self.timings["total"]
        self.cache = OrderedDict()
        self.typo = Typo()
        self.overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.overlay)
        self.scene = None
        self.shots = []
        for spec in SHOTS:
            if spec["kind"] == "map":
                self.shots.append(MapShot(spec, self.map_scene()))
            else:
                self.shots.append(PaintShot(spec, self.cache))
        # every cut lands on a detected speech pause, not on arithmetic
        pauses = [p[1] for p in self.timings.get("pauses", [])]
        if pauses:
            for i in range(1, len(self.shots)):
                t = self.shots[i].t0
                near = [p for p in pauses if abs(p - t) < 1.3]
                if near:
                    t2 = min(near, key=lambda p: abs(p - t))
                    if self.shots[i - 1].t0 + 1.2 < t2 < self.shots[i].t1 - 1.2:
                        self.shots[i].t0 = t2
                        self.shots[i - 1].t1 = t2
        self.shots[-1].t1 = self.total

    def map_scene(self):
        if self.scene is None:
            cid, shade, border, names = rc.load_relief()
            base = rc.build_base_layer(cid, shade)
            painter = rc.TerritoryPainter(cid, border, names, {
                "eic": ["India", "Bangladesh", "Pakistan", "Sri Lanka", "Myanmar"],
                "us": ["United States of America"],
                "china": ["China"],
                "japan": ["Japan"],
            })
            self.scene = rc.MapScene(base, painter)
        return self.scene

    def index_at(self, t):
        for i, s in enumerate(self.shots):
            if t < s.t1:
                return i
        return len(self.shots) - 1

    # -- image ------------------------------------------------------------
    def image(self, t, fi):
        i = self.index_at(t)
        shot = self.shots[i]
        frame = shot.frame(t)
        kind = shot.s.get("tin", ("cut", 0))
        tkind, nf = kind
        if tkind in ("dissolve", "whip", "dip", "flash") and nf and i > 0:
            dur = nf / float(FPS)
            if t < shot.t0 + dur:
                w = c01((t - shot.t0) / dur)
                prev = self.shots[i - 1]
                pb = prev.frame(min(t, prev.t1))
                if tkind == "dissolve":
                    m = _smooth(w)
                    frame = cv2.addWeighted(pb, 1.0 - m, frame, m, 0.0)
                elif tkind == "whip":
                    m = _smooth(w)
                    frame = cv2.addWeighted(pb, 1.0 - m, frame, m, 0.0)
                    k = int(26 * math.sin(math.pi * w))
                    if k > 1:
                        frame = cv2.blur(frame, (k | 1, 1))
                elif tkind == "dip":
                    if w < 0.5:                        # outgoing shot falls to black
                        frame = cv2.addWeighted(pb, 1.0 - 2.0 * w, pb, 0.0, 0.0)
                    else:                              # incoming shot rises from black
                        frame = cv2.addWeighted(frame, 2.0 * w - 1.0, frame, 0.0, 0.0)
                else:                                  # flash
                    m = _smooth(w)
                    frame = cv2.addWeighted(pb, 1.0 - m, frame, m, 0.0)
                    f = math.sin(math.pi * w) ** 2
                    if f > 0.01:
                        frame = cv2.addWeighted(frame, 1.0, frame, 0.0, 40.0 * f)
        return frame, i

    # -- text -------------------------------------------------------------
    def blit(self, frame, boxes):
        """Composite only the union box of what was drawn (2 M px -> ~90 k px)."""
        x0 = max(0, min(W - 1, min(b[0] for b in boxes)))
        y0 = max(0, min(H - 1, min(b[1] for b in boxes)))
        x1 = max(x0 + 1, min(W, max(b[2] for b in boxes)))
        y1 = max(y0 + 1, min(H, max(b[3] for b in boxes)))
        sub = np.asarray(self.overlay.crop((x0, y0, x1, y1)))
        alpha = sub[:, :, 3]
        if int(alpha.max()) == 0:
            return frame
        a = (alpha.astype(np.float32) / 255.0)[:, :, None]
        roi = frame[y0:y1, x0:x1]
        rgb = sub[:, :, [2, 1, 0]].astype(np.float32)
        roi[:] = roi.astype(np.float32) * (1.0 - a) + rgb * a
        return frame

    def overlays(self, t, i):
        d = self.draw
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, 0))
        boxes = []
        shot = self.shots[i]
        cap = shot.s.get("cap")
        if cap:
            prev = self.shots[i - 1].s.get("cap") if i > 0 else None
            nxt = self.shots[i + 1].s.get("cap") if i + 1 < len(self.shots) else None
            a = 1.0
            if cap != prev:
                a *= c01((t - shot.t0 - 0.28) / 0.45)
            if cap != nxt:
                a *= c01((shot.t1 - t - 0.10) / 0.30)
            if t >= END_IN:
                a *= c01((END_IN + 0.8 - t) / 0.8)
            b = self.typo.caption(d, cap, a)
            if b:
                boxes.append(b)
        for ct, year, label in CHAPTERS:
            if ct <= t < ct + 4.2:
                a = c01((t - ct) / 0.55) * c01((ct + 4.2 - t) / 0.7)
                b = self.typo.chapter(d, year, label, a)
                if b:
                    boxes.append(b)
        for f0, f1, text in FACTS:
            if f0 <= t <= f1:
                a = c01((t - f0) / 0.4) * c01((f1 - t) / 0.4)
                b = self.typo.fact(d, text, a)
                if b:
                    boxes.append(b)
        if TITLE_IN <= t <= TITLE_OUT:
            a1 = c01((t - TITLE_IN) / 0.9) * c01((TITLE_OUT - t) / 0.9)
            a2 = c01((t - TITLE_IN - 0.5) / 0.8) * c01((TITLE_OUT - t) / 0.9)
            b = self.typo.title(d, a1, a2)
            if b:
                boxes.append(b)
        if t >= END_IN:
            b = self.typo.endcard(d, c01((t - END_IN) / 1.0))
            if b:
                boxes.append(b)
        return boxes

    def frame(self, t, fi):
        img, i = self.image(t, fi)
        kind = self.shots[i].s.get("grade", "warm")
        frame = finish(img, kind, fi)

        # darken under the title / end card so the type reads
        if TITLE_IN <= t <= TITLE_OUT:
            frame = scrim(frame, c01(min((t - TITLE_IN) / 0.8,
                                        (TITLE_OUT - t) / 0.8)) * 0.86)
        if t >= END_IN:
            frame = scrim(frame, 0.80 * c01((t - END_IN) / 0.9))

        # fade up from black, down at the very end
        fade = c01(t / 0.8) * c01((self.total - t) / 1.2)
        if fade < 0.999:
            frame = cv2.addWeighted(frame, fade, frame, 0.0, 0.0)

        boxes = self.overlays(t, i)
        if boxes:
            frame = self.blit(frame, boxes)
        return frame


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", nargs=2, type=float, metavar=("START", "SECONDS"))
    ap.add_argument("--seg", nargs=2, type=float, metavar=("START", "SECONDS"))
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    film = Film()
    total = film.total
    os.makedirs(BUILD, exist_ok=True)

    if args.preview or args.seg:
        t0, secs = args.preview or args.seg
        out = args.out or os.path.join(BUILD, "cine_preview.mp4")
        n = int(secs * FPS)
    else:
        t0, secs = 0.0, total
        out = args.out or os.path.join(BUILD, "video_noaudio.mp4")
        n = int(round(total * FPS))

    writer = rc.VideoWriter(out)
    qa = {}
    qa_at = {int(i * (n - 1) / 8) for i in range(9)} if args.full else set()
    started = time.time()
    for i in range(n):
        t = t0 + i / FPS
        frame = film.frame(t, i + int(t0 * FPS))
        if i in qa_at:
            qa[i] = cv2.resize(frame, (640, 360))
        writer.write(frame)
        if i % 300 == 0:
            el = time.time() - started
            print(f"  frame {i}/{n}  {el/(i+1)*1000:.0f} ms/f  "
                  f"eta {el/(i+1)*(n-i-1)/60:.1f} min", flush=True)
    writer.finish()
    el = time.time() - started
    print(f"rendered {n} frames in {el/60:.1f} min ({el/n*1000:.0f} ms/frame)")

    if args.full:
        final = rc.mux(out, os.path.join(AUDIO, "mix.wav"),
                       os.path.join(BUILD, "corporate-secret-societies-cine.mp4"))
        print("final:", final, f"{os.path.getsize(final)/1e6:.1f} MB",
              f"{rc.probe_duration(final):.2f}s")
        sheet = Image.new("RGB", (640 * 3, 360 * 3), (8, 10, 13))
        for j, idx in enumerate(sorted(qa)[:9]):
            sheet.paste(Image.fromarray(cv2.cvtColor(qa[idx], cv2.COLOR_BGR2RGB)),
                        ((j % 3) * 640, (j // 3) * 360))
        sp = os.path.join(BUILD, "qa_cine.jpg")
        sheet.save(sp, quality=92)
        print("QA:", sp)
    else:
        print("preview:", out)


if __name__ == "__main__":
    main()
