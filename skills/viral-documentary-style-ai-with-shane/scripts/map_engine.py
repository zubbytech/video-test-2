"""Reusable 1920x1080 30 FPS 3D Relief-Map Documentary Engine (AI With Shane)."""
import os
import math
import numpy as np
import cv2
import geopandas as gpd
from scipy.interpolate import PchipInterpolator
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 30
MW, MH = 5400, 2700
LON_MIN, LON_MAX = -168.0, 180.0
LAT_MIN, LAT_MAX = -56.0, 76.0

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONT_DIRS = [
    os.environ.get("DOC_FONT_DIR", ""),
    os.path.join(_HERE, "..", "..", "..", "fonts"),   # <repo>/fonts
    "/usr/share/fonts/opentype/inter",
    "/usr/share/fonts/truetype/inter",
]


def font_path(filename):
    """Resolve an Inter font, preferring the repo-local copy, then system paths."""
    for d in _FONT_DIRS:
        if not d:
            continue
        candidate = os.path.abspath(os.path.join(d, filename))
        if os.path.exists(candidate):
            return candidate
    return filename  # let Pillow raise a clear error if nothing matched


FONT_BLACK_ITALIC = font_path("Inter-BlackItalic.otf")
FONT_BOLD = font_path("Inter-Bold.otf")
FONT_EXTRA_BOLD = font_path("Inter-ExtraBold.otf")
FONT_BLACK = font_path("Inter-Black.otf")
FONT_SEMIBOLD = font_path("Inter-SemiBold.otf")


def rgb_to_bgr(r, g, b):
    return np.array([b, g, r], dtype=np.float32)


OCEAN_BGR = rgb_to_bgr(20, 24, 31)
NEUTRAL_BGR = rgb_to_bgr(112, 117, 124)

_FONTS = {}
def get_font(path, size):
    key = (path, int(size))
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, int(size))
    return _FONTS[key]


def clamp01(u):
    return 0.0 if u < 0.0 else (1.0 if u > 1.0 else u)


def ease_in_out(u):
    u = clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def ease_out_back(u):
    u = clamp01(u)
    c1, c3 = 1.70158, 2.70158
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def lonlat_to_map(lon, lat):
    return float((lon - LON_MIN) / (LON_MAX - LON_MIN) * MW), float((LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * MH)


def chaikin_smooth(pts, iterations=2):
    p = pts
    for _ in range(iterations):
        if len(p) < 4:
            break
        q = 0.75 * p[:-1] + 0.25 * p[1:]
        r = 0.25 * p[:-1] + 0.75 * p[1:]
        out = np.empty((len(q) * 2 + 1, 2), dtype=np.float32)
        out[0::2][:-1] = q
        out[1::2] = r
        out[-1] = out[0]
        p = out
    return p


def build_or_load_relief_map(shapefile_path, cache_npz_path):
    """Build and cache 5400x2700 Chaikin-smoothed 3D embossed relief world map."""
    if os.path.exists(cache_npz_path):
        return cache_npz_path
    gdf = gpd.read_file(shapefile_path)
    gdf = gdf[gdf["name"] != "Antarctica"].reset_index(drop=True)
    names = gdf["name"].tolist()
    country_id = np.full((MH, MW), -1, dtype=np.int16)
    border_mask = np.zeros((MH, MW), dtype=np.uint8)
    for idx, geom in enumerate(gdf.geometry):
        if geom is None:
            continue
        polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
        for poly in polys:
            coords = np.array(poly.exterior.coords, dtype=np.float32)
            xs = (coords[:, 0] - LON_MIN) / (LON_MAX - LON_MIN) * MW
            ys = (LAT_MAX - coords[:, 1]) / (LAT_MAX - LAT_MIN) * MH
            pts = chaikin_smooth(np.stack([xs, ys], axis=1), iterations=2)
            ipts = pts.astype(np.int32).reshape((-1, 1, 2))
            cv2.fillPoly(country_id, [ipts], idx)
            cv2.polylines(border_mask, [ipts], True, 255, 2, cv2.LINE_AA)

    land_mask = (country_id >= 0).astype(np.uint8)
    sh = np.zeros_like(land_mask)
    sh[7:, 7:] = land_mask[:-7, :-7]
    ocean_shadow = cv2.GaussianBlur(sh.astype(np.float32), (23, 23), 6.5) * (1.0 - land_mask.astype(np.float32))

    rng = np.random.default_rng(77)
    ridged = np.zeros((MH, MW), dtype=np.float32)
    for scale, weight in [(90, 0.25), (220, 0.30), (480, 0.27), (960, 0.18)]:
        up = cv2.resize(rng.random((scale, scale * 2), dtype=np.float32), (MW, MH), interpolation=cv2.INTER_CUBIC)
        ridged += (1.0 - 2.0 * np.abs(up - 0.5)) * weight

    yy, xx = np.mgrid[0:MH:4, 0:MW:4].astype(np.float32)
    mtn = np.zeros_like(xx)
    belts = [(85, 31, 220, 68, 1.35), (10, 46, 95, 34, 1.05), (-112, 46, 110, 190, 1.05),
             (-70, -22, 55, 250, 1.10), (39, 9, 68, 82, 0.90), (45, 42, 85, 36, 1.00),
             (60, 60, 38, 165, 0.80), (148, -32, 48, 115, 0.75), (-4, 57, 45, 42, 0.80),
             (-4, 40, 65, 42, 0.85), (36, 39, 90, 38, 0.95), (52, 32, 95, 55, 0.95)]
    for blon, blat, sx, sy, amp in belts:
        bx, by = lonlat_to_map(blon, blat)
        mtn += amp * np.exp(-(((xx - bx / 4.0) / (sx / 4.0)) ** 2 + ((yy - by / 4.0) / (sy / 4.0)) ** 2))
    elev = ridged * (0.18 + 1.15 * cv2.resize(mtn, (MW, MH), interpolation=cv2.INTER_CUBIC)) * land_mask.astype(np.float32)
    gx, gy = cv2.Sobel(elev, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(elev, cv2.CV_32F, 0, 1, ksize=3)
    shade = (1.0 + np.clip((-gx * 0.72 - gy * 0.72) * 0.65, -0.22, 0.24)) * (0.93 + 0.07 * cv2.GaussianBlur(land_mask.astype(np.float32), (9, 9), 2.5))
    combined_shade = np.where(land_mask > 0, shade, 1.0 - 0.58 * ocean_shadow).astype(np.float32)
    os.makedirs(os.path.dirname(cache_npz_path), exist_ok=True)
    np.savez(cache_npz_path, country_id=country_id, combined_shade=combined_shade, border_mask=border_mask, names=np.array(names))
    return cache_npz_path


class SplineCamera:
    def __init__(self, times, lons, lats, spans):
        self.t_min, self.t_max = float(times[0]), float(times[-1])
        self.spl_lon = PchipInterpolator(times, lons)
        self.spl_lat = PchipInterpolator(times, lats)
        self.spl_lspan = PchipInterpolator(times, np.log(spans))

    def at(self, t):
        tc = max(self.t_min, min(self.t_max, t))
        lon_c, lat_c, lon_span = float(self.spl_lon(tc)), float(self.spl_lat(tc)), float(math.exp(self.spl_lspan(tc)))
        cx, cy = lonlat_to_map(lon_c, lat_c)
        scale = W / (lon_span / (LON_MAX - LON_MIN) * MW)
        cy = max((H / 2.0) / scale, min(MH - (H / 2.0) / scale, cy))
        cx = max((W / 2.0) / scale, min(MW - (W / 2.0) / scale, cx))
        M = np.array([[scale, 0.0, W / 2.0 - cx * scale], [0.0, scale, H / 2.0 - cy * scale]], dtype=np.float32)

        def proj(lon, lat):
            mx, my = lonlat_to_map(lon, lat)
            return float(mx * scale + M[0, 2]), float(my * scale + M[1, 2])

        return M, proj


def composite_rgba_onto_bgr(frame_bgr, pil_rgba):
    ov = np.asarray(pil_rgba)
    alpha = ov[:, :, 3]
    mask = alpha > 0
    if not np.any(mask):
        return frame_bgr
    a = (alpha[mask].astype(np.float32) / 255.0)[:, None]
    frame_bgr[mask] = (frame_bgr[mask].astype(np.float32) * (1.0 - a) + ov[mask][:, [2, 1, 0]].astype(np.float32) * a).astype(np.uint8)
    return frame_bgr


def make_rounded_card(img_bgr, target_w, target_h, radius=22, crop_margin=0.0):
    ih, iw = img_bgr.shape[:2]
    if crop_margin > 0:
        mx, my = int(iw * crop_margin), int(ih * crop_margin)
        img_bgr = img_bgr[my:ih - my, mx:iw - mx]
    pil = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
    pw, ph = pil.size
    ta = target_w / float(target_h)
    if pw / float(ph) > ta:
        nw = int(ph * ta)
        pil = pil.crop(((pw - nw) // 2, 0, (pw + nw) // 2, ph))
    else:
        nh = int(pw / ta)
        pil = pil.crop((0, (ph - nh) // 2, pw, (ph + nh) // 2))
    pil = pil.resize((target_w, target_h), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (target_w, target_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, target_w - 1, target_h - 1], radius=radius, fill=255)
    pil.putalpha(mask)
    return pil


def draw_timeline_pill(draw, text):
    font = get_font(FONT_EXTRA_BOLD, 38)
    bb = draw.textbbox((0, 0), text, font=font)
    pw, ph = (bb[2] - bb[0]) + 68, 62
    x0, y0 = (W - pw) // 2, H - 86
    draw.rounded_rectangle([x0 + 3, y0 + 5, x0 + pw + 3, y0 + ph + 5], radius=31, fill=(8, 10, 14, 185))
    draw.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=31, fill=(26, 29, 36, 242), outline=(224, 176, 66, 255), width=3)
    draw.text((x0 + 34, y0 + (ph - (bb[3] - bb[1])) // 2 - 4), text, font=font, fill=(244, 198, 78, 255))


def draw_portrait_card(ov, card_pil, name, years, alpha=1.0, slide_u=1.0):
    if alpha <= 0.01:
        return
    cw, ch = card_pil.size
    x0, y0 = int(52 - (1.0 - ease_in_out(slide_u)) * 60), 152
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([x0 + 6, y0 + 10, x0 + cw + 6, y0 + ch + 10], radius=24, fill=(0, 0, 0, int(155 * alpha)))
    card = card_pil.copy()
    if alpha < 0.99:
        card.putalpha(card.split()[3].point(lambda p: int(p * alpha)))
    ov.alpha_composite(card, (x0, y0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([x0, y0 + ch - 135, x0 + cw, y0 + ch], radius=22, fill=(14, 16, 20, int(165 * alpha)))
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=22, outline=(235, 224, 198, int(210 * alpha)), width=3)
    d.text((x0 + 24, y0 + ch - 102), name, font=get_font(FONT_BLACK_ITALIC, 36), fill=(255, 255, 255, int(255 * alpha)))
    d.text((x0 + 24, y0 + ch - 52), years, font=get_font(FONT_BOLD, 24), fill=(242, 196, 82, int(255 * alpha)))


def draw_pip_card(ov, img_bgr, local_t, dur, caption, alpha=1.0):
    if alpha <= 0.01:
        return
    pw, ph = 590, 332
    x0, y0 = W - pw - 48, H - ph - 98
    u = clamp01(local_t / max(0.01, dur))
    nw, nh = int(pw * (1.0 + 0.08 * u)), int(ph * (1.0 + 0.08 * u))
    res = cv2.resize(img_bgr, (nw, nh), interpolation=cv2.INTER_LINEAR)
    cx, cy = int((nw - pw) * (0.3 + 0.4 * u)), int((nh - ph) * 0.45)
    card = make_rounded_card(res[cy:cy + ph, cx:cx + pw], pw, ph, radius=20)
    if alpha < 0.99:
        card.putalpha(card.split()[3].point(lambda p: int(p * alpha)))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([x0 + 6, y0 + 8, x0 + pw + 6, y0 + ph + 8], radius=22, fill=(0, 0, 0, int(165 * alpha)))
    ov.alpha_composite(card, (x0, y0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=20, outline=(225, 228, 232, int(175 * alpha)), width=2)
    d.text((x0 + 16, y0 + ph - 26), caption, font=get_font(FONT_BOLD, 14), fill=(224, 228, 232, int(215 * alpha)))
