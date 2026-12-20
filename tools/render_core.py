"""Reusable compositor stack for the Viral Documentary relief-map style.

This module is the glue the skill's `map_engine.py` leaves to the agent:

  * loads / builds the cached 5400x2700 relief master (ocean, neutral land, hillshade)
  * warps it with a PCHIP spline camera (`map_engine.SplineCamera`)
  * paints animated empire territories + white borders on active territories only
  * composites the gold timeline pill, titles, portrait cards and PiP paintings
  * encodes 1920x1080 @ 30 fps H.264 (CRF 17, yuv420p) with AAC audio

Everything is sized for a 2-core / 3 GB sandbox: layers stay uint8, territory
colour lookups are recomputed only when the active palette actually changes, and
Sobel/erode helpers are cached.
"""
from __future__ import annotations

import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

# pydub shells out to `ffmpeg` / `ffprobe`; make the repo-local shims win.
BIN = os.path.join(REPO, "bin")
if BIN not in os.environ.get("PATH", "").split(os.pathsep):
    os.environ["PATH"] = BIN + os.pathsep + os.environ.get("PATH", "")

sys.path.insert(0, os.path.join(REPO, "skills", "viral-documentary-style-ai-with-shane", "scripts"))

import map_engine as me  # noqa: E402

W, H = me.W, me.H
MW, MH = me.MW, me.MH

CACHE_NPZ = os.path.join(REPO, "build", "cache", "relief_world.npz")


def ffmpeg_bin():
    local = os.path.join(REPO, "bin", "ffmpeg")
    if os.path.exists(local):
        return local
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


# --------------------------------------------------------------------------
# master relief
# --------------------------------------------------------------------------
def naturalearth_path():
    import warnings

    import geopandas as gpd

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return gpd.datasets.get_path("naturalearth_lowres")


def load_relief(build_if_missing=True):
    """Return (country_id, shade, border_mask, names)."""
    if build_if_missing and not os.path.exists(CACHE_NPZ):
        me.build_or_load_relief_map(naturalearth_path(), CACHE_NPZ)
    d = np.load(CACHE_NPZ, allow_pickle=True)
    country_id = d["country_id"]
    shade = d["combined_shade"].astype(np.float32)
    border = d["border_mask"]
    names = [str(n) for n in d["names"]]
    return country_id, shade, border, names


def build_base_layer(country_id, shade):
    """Ocean + clean neutral land with NW hillshade baked in (uint8 BGR)."""
    land = country_id >= 0
    base = np.empty((MH, MW, 3), dtype=np.uint8)
    ocean = np.clip(me.OCEAN_BGR[None, None, :] * shade[:, :, None], 0, 255).astype(np.uint8)
    neutral = np.clip(me.NEUTRAL_BGR[None, None, :] * shade[:, :, None], 0, 255).astype(np.uint8)
    base[land] = neutral[land]
    base[~land] = ocean[~land]
    return base


class MapScene:
    """Per-frame compositor: one base warp, plus a 1080p-space territory blend.

    Blending in *frame* space (2.1 MP) instead of master space (14.6 MP) is ~7x
    cheaper, which matters because a visible territory alpha ramp changes on
    essentially every frame of a fade.
    """

    def __init__(self, base, painter):
        self.base = base
        self.painter = painter
        self._fg = np.empty((H, W, 3), dtype=np.float32)

    def frame(self, M, colors=None, border_px=2, white=(250, 251, 253)):
        colors = colors or {}
        out = cv2.warpAffine(self.base, M, (W, H), flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_REPLICATE)
        slots = self.painter._slots(colors) if colors else {}
        if slots:
            wg = cv2.warpAffine(self.painter.group, M, (W, H), flags=cv2.INTER_NEAREST,
                                borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            mask = np.isin(wg, list(slots.keys())).astype(np.uint8)
            x, y, bw, bh = cv2.boundingRect(mask)
            if bw and bh:
                # blend only where the empire actually is: smooth coastlines, small cost
                fill, alpha = self.painter.master_layers(colors)
                f = cv2.warpAffine(fill, M, (W, H), flags=cv2.INTER_LINEAR,
                                   borderMode=cv2.BORDER_REPLICATE)
                a = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR,
                                   borderMode=cv2.BORDER_CONSTANT, borderValue=0)
                roi = (slice(y, y + bh), slice(x, x + bw))
                ar = a[roi].astype(np.float32)[:, :, None] * (1.0 / 255.0)
                o = out[roi].astype(np.float32)
                o *= (1.0 - ar)
                o += f[roi].astype(np.float32) * ar
                out[roi] = o.astype(np.uint8)
            b = self.painter.screen_border(wg, slots.keys(), thickness_px=border_px)
            out[b > 96] = white
        return apply_vignette(out)


VIGNETTE = None


def vignette_mask(strength=0.15):
    """Subtle edge darkening, minimum 0.85 brightness at the corners."""
    global VIGNETTE
    if VIGNETTE is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W / 2.0) / (W / 2.0)
        ny = (yy - H / 2.0) / (H / 2.0)
        r = np.sqrt(nx ** 2 + ny ** 2) / np.sqrt(2.0)
        VIGNETTE = (1.0 - strength * (r ** 2.2))[:, :, None].astype(np.float32)
    return VIGNETTE


_VIG8 = None


def apply_vignette(frame_bgr, dst=None):
    """uint8 fixed-point vignette (0.9 ms vs 18 ms for the float path, max diff 1)."""
    global _VIG8
    if _VIG8 is None:
        _VIG8 = np.repeat((vignette_mask() * 255).astype(np.uint8), 3, axis=2)
    out = np.empty_like(frame_bgr) if dst is None else dst
    cv2.multiply(frame_bgr, _VIG8, dst=out, scale=1.0 / 255.0)
    return out


# --------------------------------------------------------------------------
# territories
# --------------------------------------------------------------------------
class TerritoryPainter:
    """Paints empire fills + white borders for the countries this video uses.

    `territories` maps a human key -> list of Natural Earth country names, so the
    story code can say `{"rome": ["Italy", "France", ...]}`.
    """

    def __init__(self, country_id, border_mask, names, territories):
        self.country_id = country_id
        self.names = names
        self.territories = territories
        # group id per pixel: 0 = neutral, 1..n = palette slot
        self.group = np.zeros((MH, MW), dtype=np.uint8)
        self.group_names = list(territories.keys())
        idx_of = {n: i for i, n in enumerate(names)}
        unknown = []
        for gi, (key, countries) in enumerate(territories.items(), start=1):
            for cname in countries:
                if cname not in idx_of:
                    unknown.append(cname)
                    continue
                self.group[country_id == idx_of[cname]] = gi
        if unknown:
            print(f"[warn] unknown country names ignored: {sorted(set(unknown))}", file=sys.stderr)
        self._border_cache = {}
        self._fill_cache_key = None
        self._fill_layer = np.zeros((MH, MW, 3), np.uint8)
        self._fill_alpha = np.zeros((MH, MW), np.uint8)

    def _slots(self, colors):
        return {self.group_names.index(k) + 1: v for k, v in colors.items() if v[1] > 0.003}

    def master_layers(self, colors):
        """Master-space fill colour + alpha (smooth coasts), rebuilt only on palette change."""
        slots = self._slots(colors)
        key = tuple(sorted((s, tuple(c[0]), round(c[1], 2)) for s, c in slots.items()))
        if key != self._fill_cache_key:
            self._fill_cache_key = key
            lut = np.zeros((len(self.group_names) + 1, 3), np.uint8)
            alut = np.zeros(len(self.group_names) + 1, np.uint8)
            for slot, (bgr, alpha) in slots.items():
                lut[slot] = bgr
                alut[slot] = int(max(0.0, min(1.0, alpha)) * 255)
            self._fill_layer = np.take(lut, self.group, axis=0)
            self._fill_alpha = np.take(alut, self.group)
        return self._fill_layer, self._fill_alpha

    @staticmethod
    def screen_border(warped_group, active_slots, thickness_px=2):
        """Crisp fixed-width white outline, computed in screen space (zoom independent)."""
        if not active_slots:
            return np.zeros((H, W), np.uint8)
        mask = np.isin(warped_group, list(active_slots)).astype(np.uint8) * 255
        edge = cv2.subtract(mask, cv2.erode(mask, np.ones((3, 3), np.uint8)))
        if thickness_px > 1:
            k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * thickness_px + 1,) * 2)
            edge = cv2.dilate(edge, k)
        return edge


# --------------------------------------------------------------------------
# frame compositing
# --------------------------------------------------------------------------
def warp(layer, M, interp=cv2.INTER_LINEAR, border=cv2.BORDER_REPLICATE):
    return cv2.warpAffine(layer, M, (W, H), flags=interp, borderMode=border)


def warp_color(layer, M):
    return cv2.warpAffine(layer, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def render_map_frame(base, M, painter=None, colors=None, border_px=2, white=(250, 251, 253)):
    """Warp base + (optionally) composite territory fills and screen-space borders."""
    frame = warp_color(base, M)
    if painter is not None and colors:
        slots = painter._slots(colors)
        if slots:
            fill_master, alpha_master = painter.master_layers(colors)
            f = warp_color(fill_master, M)
            a = warp(alpha_master, M).astype(np.float32)[:, :, None] / 255.0
            frame = (frame.astype(np.float32) * (1.0 - a) + f.astype(np.float32) * a).astype(np.uint8)
            wg = cv2.warpAffine(painter.group, M, (W, H), flags=cv2.INTER_NEAREST,
                                borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            b = painter.screen_border(wg, slots.keys(), thickness_px=border_px)
            frame[b > 96] = white
    return apply_vignette(frame)


def overlay_frame():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def flatten(frame_bgr, ov):
    return me.composite_rgba_onto_bgr(frame_bgr, ov)


def draw_title(ov, text, subtitle=None, x=96, y=96, alpha=1.0, scale=1.0):
    """Diamond emblem + bold italic uppercase title (top-left, style bible rule)."""
    d = ImageDraw.Draw(ov)
    a = int(255 * max(0.0, min(1.0, alpha)))
    if a <= 2:
        return
    size = int(64 * scale)
    font = me.get_font(me.FONT_BLACK_ITALIC, size)
    label = text.upper()
    # diamond emblem
    cx, cy, r = x + 18, y + size * 0.55, int(15 * scale)
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
              fill=(224, 176, 66, a), outline=(255, 255, 255, a))
    tx = cx + r + 22
    d.text((tx + 3, y + 4), label, font=font, fill=(0, 0, 0, int(a * 0.55)))
    d.text((tx, y), label, font=font, fill=(255, 255, 255, a))
    if subtitle:
        sf = me.get_font(me.FONT_BOLD, int(26 * scale))
        d.text((tx + 2, y + size + 10), subtitle, font=sf, fill=(242, 196, 82, a))


def draw_timeline(ov, year_text):
    d = ImageDraw.Draw(ov)
    me.draw_timeline_pill(d, year_text)


def draw_pip(ov, img_bgr, local_t, dur, caption, alpha=1.0):
    me.draw_pip_card(ov, img_bgr, local_t, dur, caption, alpha=alpha)


def draw_portrait(ov, card_pil, name, years, alpha=1.0, slide_u=1.0):
    me.draw_portrait_card(ov, card_pil, name, years, alpha=alpha, slide_u=slide_u)


def card_from_file(path, w, h, radius=22):
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(path)
    return me.make_rounded_card(img, w, h, radius=radius)


# --------------------------------------------------------------------------
# encoding
# --------------------------------------------------------------------------
class VideoWriter:
    """Pipes raw BGR frames into libx264; audio is muxed in `finish`."""

    def __init__(self, out_path, fps=me.FPS, crf=17):
        self.out_path = out_path
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        cmd = [
            ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
            "-i", "-",
            "-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            out_path,
        ]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        self.frames = 0

    def write(self, frame_bgr):
        self.proc.stdin.write(np.ascontiguousarray(frame_bgr, dtype=np.uint8).tobytes())
        self.frames += 1

    def finish(self):
        self.proc.stdin.close()
        if self.proc.wait() != 0:
            raise RuntimeError("ffmpeg encode failed")
        return self.out_path


def mux(video_path, audio_path, out_path):
    cmd = [
        ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y",
        "-i", video_path, "-i", audio_path,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", out_path,
    ]
    subprocess.run(cmd, check=True)
    return out_path


def probe_duration(path):
    out = subprocess.run([ffmpeg_bin(), "-hide_banner", "-i", path],
                         capture_output=True, text=True, errors="ignore").stderr
    import re
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", out)
    if not m:
        return 0.0
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)
