"""Vintage 2D silent-film inserts, driven by an entry in scene.json "inserts".

Structure of one insert (all screen coords are on a 1920x1080 canvas, scaled automatically):
{
  "type": "vintage", "t0": "@stepped", "t1": "@wounded>end",
  "title": "SARAJEVO  ·  28 JUNE 1914",
  "map":   {"until": 0.35,                       # fraction of the insert spent on the map
            "roads": [[[0,640],[1920,640]], [[930,640],[930,120]]],
            "water": [[[-20,760],[1940,760]]],
            "labels": [[1300,670,"APPEL QUAY"], [990,800,"LATIN BRIDGE"]],
            "route": [[1650,640],[960,640],[930,470]], "circle": [960,540,120,95],
            "note": "WRONG TURN - CAR STALLS"},
  "scene": {"kind": "street" | "sky" | "sea", "label": "G. PRINCIP", "flash": 0.62,  # flash as fraction (or "t")
            "vehicle": true, "lights": 5, "ship": true},
  "intertitle": {"from": 0.8, "lines": ["Two shots.", "The Archduke and Sophie", "are fatally wounded."]}
}
Animated on twos (12 fps) with boiling ink lines; 30 fps only around the flash. Non-graphic by design.
"""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw
from common import font, clamp, ease

INK = (52, 38, 26); PAPER = (226, 208, 172); MID = (150, 124, 92); DARK = (88, 66, 46); RED = (178, 40, 32)
BW, BH = 1920, 1080
_cache = {}

def J(t, k, a=2.0):
    q = int(t * 12); r = np.random.default_rng((q * 97 + k) % (2 ** 32)); return r.uniform(-a, a)

def wline(d, pts, t, k, fill=INK, w=5):
    d.line([(x + J(t, k + i), y + J(t, k + i + 50)) for i, (x, y) in enumerate(pts)], fill=fill, width=w, joint="curve")

def wpoly(d, pts, t, k, fill, outline=INK, w=4):
    p = [(x + J(t, k + i, 1.5), y + J(t, k + i + 50, 1.5)) for i, (x, y) in enumerate(pts)]
    d.polygon(p, fill=fill); d.line(p + [p[0]], fill=outline, width=w)

def typed(s, lt, cps=22): return s[:max(0, int(lt * cps))]

# ------------------------------------------------------------------ map
def map_scene(ins, t, lt, dur):
    m = ins.get("map", {}); im = Image.new("RGB", (BW, BH), PAPER); d = ImageDraw.Draw(im)
    for y in range(0, BH, 60): d.line([(0, y), (BW, y)], fill=(214, 195, 158), width=1)
    for k, wat in enumerate(m.get("water", [])):
        d.line([tuple(p) for p in wat], fill=MID, width=70)
        wline(d, [(x, y - 36) for x, y in wat], t, 1 + k, DARK, 3); wline(d, [(x, y + 36) for x, y in wat], t, 2 + k, DARK, 3)
    for k, poly in enumerate(m.get("land", [])): wpoly(d, [tuple(p) for p in poly], t, 200 + k * 9, (205, 184, 146), DARK, 3)
    for k, rd in enumerate(m.get("roads", [])):
        wline(d, [tuple(p) for p in rd], t, 10 + k * 7, INK, 34); d.line([tuple(p) for p in rd], fill=PAPER, width=24)
    f = font("mono", 26)
    for x, y, s in m.get("labels", []): d.text((x, y), s, font=f, fill=INK)
    if ins.get("title"): d.text((70, 60), ins["title"], font=font("serif", 54), fill=INK)
    route = [tuple(p) for p in m.get("route", [])]; until = m.get("until", .35) * dur
    if len(route) > 1:
        u = ease((lt - .3) / max(.4, until * .55)); segs = [math.dist(route[i], route[i + 1]) for i in range(len(route) - 1)]
        L = u * sum(segs); trail = [route[0]]; pos = route[0]
        for i, s in enumerate(segs):
            if L <= s: a, b = route[i], route[i + 1]; pos = (a[0] + (b[0] - a[0]) * L / s, a[1] + (b[1] - a[1]) * L / s); trail.append(pos); break
            L -= s; trail.append(route[i + 1]); pos = route[i + 1]
        for i in range(len(trail) - 1):
            a, b = trail[i], trail[i + 1]; n = max(1, int(math.dist(a, b) // 22))
            for k in range(0, n, 2):
                p, q = k / n, (k + 1) / n
                d.line([(a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p), (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], fill=RED, width=7)
        d.rounded_rectangle([pos[0] - 26, pos[1] - 17, pos[0] + 26, pos[1] + 17], 8, fill=INK)
    c = m.get("circle")
    if c and lt > until * .7:
        u2 = clamp((lt - until * .7) / .3); pts = []
        for i in range(int(60 * u2) + 2):
            th = -1.6 + 2 * math.pi * 1.05 * i / 60; pts.append((c[0] + c[2] * math.cos(th) + J(t, i, 2), c[1] + c[3] * math.sin(th) + J(t, i + 9, 2)))
        d.line(pts, fill=RED, width=7)
        if m.get("note"): d.text((c[0] - 400, c[1] - c[3] - 60), typed(m["note"], lt - until * .75, 30), font=font("mono", 30), fill=RED)
    return im

# ------------------------------------------------------------------ actors
def figure(d, x, y, t, k, col=INK, arm=0.0, s=1.0, look_up=False):
    wpoly(d, [(x - 34 * s, y), (x + 34 * s, y), (x + 40 * s, y - 170 * s), (x - 40 * s, y - 170 * s)], t, k, col, INK, 3)
    hy = -12 * s if look_up else 0
    d.ellipse([x - 26 * s, y - 230 * s + hy, x + 26 * s, y - 172 * s + hy], fill=col)
    d.rectangle([x - 30 * s, y - 238 * s + hy, x + 30 * s, y - 222 * s + hy], fill=col)
    for lx in (-18, 18): wline(d, [(x + lx * s, y), (x + lx * s, y + 120 * s)], t, k + 5 + lx, col, int(18 * s))
    sx, sy = x + 30 * s, y - 150 * s
    wline(d, [(sx, sy), (sx + 120 * s * math.sin(arm * math.pi / 2 + (math.pi if look_up and arm == 0 else 0) * 0), sy + 120 * s * math.cos(arm * math.pi / 2))], t, k + 9, col, int(16 * s))

def vehicle(d, x, y, t):
    wpoly(d, [(x - 300, y - 40), (x + 260, y - 40), (x + 300, y - 110), (x + 330, y - 110), (x + 330, y + 20), (x - 310, y + 20)], t, 300, DARK)
    wpoly(d, [(x + 220, y - 40), (x + 330, y - 40), (x + 330, y + 20), (x + 220, y + 20)], t, 310, (70, 52, 36))
    for px, k in ((x - 150, 0), (x - 60, 1), (x + 120, 2)):
        wpoly(d, [(px - 30, y - 40), (px + 30, y - 40), (px + 26, y - 130), (px - 26, y - 130)], t, 340 + k * 10, (60, 46, 34))
        d.ellipse([px - 22, y - 178, px + 22, y - 132], fill=(196, 170, 136), outline=INK, width=3)
    spin = -x / 75
    for wx in (x - 200, x + 200):
        d.ellipse([wx - 75, y - 35, wx + 75, y + 115], fill=(40, 30, 22)); d.ellipse([wx - 55, y - 15, wx + 55, y + 95], fill=(120, 96, 70))
        for s in range(8):
            a = spin + s * math.pi / 4; d.line([(wx, y + 40), (wx + 52 * math.cos(a), y + 40 + 52 * math.sin(a))], fill=INK, width=5)

def smoke(d, x, y, st):
    for k in range(6):
        r = 20 + st * 60 + k * 8; ox, oy = x + k * 25 + st * 40, y - k * 10 - st * 30; a = clamp(1 - st / 1.6)
        if a > 0: d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=(236, 226, 206))

# ------------------------------------------------------------------ action scenes
def action_scene(ins, t, lt, dur, ft):
    sc = ins.get("scene", {}); kind = sc.get("kind", "street"); st = t - ft
    if kind == "sky":
        im = Image.new("RGB", (BW, BH), (58, 48, 38)); d = ImageDraw.Draw(im)
        for i in range(0, 700, 10): d.rectangle([0, i, BW, i + 10], fill=tuple(int(c * (.55 + .45 * i / 700)) for c in (120, 100, 78)))
        r = np.random.default_rng(5)
        for _ in range(140):
            x, y = r.integers(0, BW), r.integers(0, 620)
            if J(t, int(x), 1) > -.6: d.point((int(x), int(y)), fill=(236, 224, 196))
        ridge = [(x, 760 - 140 * abs(math.sin(x / 260)) - 60 * math.sin(x / 90)) for x in range(-40, BW + 80, 40)]
        wpoly(d, ridge + [(BW + 40, BH), (-40, BH)], t, 77, (40, 30, 22), INK, 3)
        n = sc.get("lights", 5); u = lt / dur; cx = 300 + 1300 * u; cy = 260 + 40 * math.sin(u * 3)
        for k in range(n):
            off = (k - (n - 1) / 2); lx, ly = cx + off * 95, cy + abs(off) * 45
            glow = 30 + 6 * math.sin(t * 8 + k)
            d.ellipse([lx - glow, ly - glow, lx + glow, ly + glow], fill=(196, 150, 90)); d.ellipse([lx - 12, ly - 12, lx + 12, ly + 12], fill=(255, 238, 200))
        for i, x in enumerate(range(160, BW, 220)): figure(d, x, 930, t, 700 + i * 11, col=(24, 18, 12), s=.9, look_up=True)
        if sc.get("label"): d.text((cx - 140, cy + 160), typed(sc["label"], lt - .4), font=font("mono", 34), fill=RED)
        return im
    if kind == "sea":
        im = Image.new("RGB", (BW, BH), PAPER); d = ImageDraw.Draw(im)
        d.rectangle([0, 560, BW, BH], fill=(150, 124, 92))
        for row in range(8):
            y = 600 + row * 60; wline(d, [(x, y + 10 * math.sin(x / 70 + t * 3 + row)) for x in range(-40, BW + 80, 40)], t, 900 + row, DARK, 4)
        x = 1700 - 1100 * ease(lt / max(1, dur * .7)); y = 560
        wpoly(d, [(x - 260, y - 40), (x + 260, y - 40), (x + 200, y + 40), (x - 220, y + 40)], t, 950, DARK)
        wpoly(d, [(x - 60, y - 40), (x + 40, y - 40), (x + 30, y - 160), (x - 50, y - 160)], t, 960, (70, 52, 36))
        wline(d, [(x - 10, y - 160), (x - 10, y - 260)], t, 970, INK, 8)
        if st > 0: smoke(d, x, y - 120, st)
        if sc.get("label"): d.text((x - 120, y - 330), typed(sc["label"], lt - .4), font=font("mono", 32), fill=RED)
        return im
    # street (default)
    im = Image.new("RGB", (BW, BH), PAPER); d = ImageDraw.Draw(im)
    for i in range(0, 520, 8): d.rectangle([0, i, BW, i + 8], fill=tuple(int(c * (0.92 + 0.08 * i / 520)) for c in PAPER))
    for i, x0 in enumerate([-40, 380, 760, 1240, 1640]):
        top = 150 + (i % 2) * 70
        wpoly(d, [(x0, top), (x0 + 400, top), (x0 + 400, 760), (x0, 760)], t, 400 + i * 20, (196, 174, 138) if i % 2 else (182, 158, 122), INK, 4)
        for rr in range(3):
            for c in range(3):
                wx, wy = x0 + 50 + c * 120, top + 50 + rr * 150
                if wy + 90 < 640: wpoly(d, [(wx, wy), (wx + 70, wy), (wx + 70, wy + 100), (wx, wy + 100)], t, 500 + i * 30 + rr * 3 + c, (98, 76, 54), INK, 3)
    d.rectangle([0, 760, BW, 820], fill=(170, 146, 110)); d.line([(0, 820), (BW, 820)], fill=INK, width=5); d.rectangle([0, 820, BW, BH], fill=(196, 176, 140))
    for i, cx in enumerate(range(80, BW, 115)):
        if 520 < cx < 780: continue
        figure(d, cx, 790 + math.sin(t * 3 + i) * 3, t, 700 + i * 11, col=(118, 94, 68) if i % 2 else (100, 80, 58), s=.8)
    rel = ft - (t - lt)  # flash time relative to scene start
    if sc.get("vehicle", True):
        cx = 2400 - 1180 * ease(lt / max(.5, rel * .45)) if lt < rel * .45 else 1220 + 30 * ease((lt - rel * .45) / .4)
        vehicle(d, cx, 870, t)
    px = 600 + 170 * ease((lt - rel * .6) / .7); arm = ease((lt - (rel - .5)) / .45)
    figure(d, px, 930, t, 900, col=(24, 18, 12), arm=arm, s=1.25)
    if sc.get("label") and lt > rel * .6:
        d.text((px - 90, 560), typed(sc["label"], lt - rel * .6, 18), font=font("mono", 32), fill=RED); d.line([(px, 600), (px, 660)], fill=RED, width=4)
    if st > 0: smoke(d, px + 200, 700, st)
    return im

def intertitle(ins):
    key = ("it", id(ins))
    if key in _cache: return _cache[key]
    im = Image.new("RGB", (BW, BH), (18, 14, 10)); d = ImageDraw.Draw(im)
    d.rectangle([180, 140, BW - 180, BH - 140], outline=(200, 180, 140), width=4); d.rectangle([200, 160, BW - 200, BH - 160], outline=(200, 180, 140), width=1)
    for x, y in ((200, 160), (BW - 200, 160), (200, BH - 160), (BW - 200, BH - 160)): d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=RED)
    lines = ins.get("intertitle", {}).get("lines", []); y = 540 - len(lines) * 70
    for i, s in enumerate(lines):
        f = font("serif", 96 if i == 0 else 72); w = f.getbbox(s)[2]; d.text(((BW - w) / 2, y), s, font=f, fill=(232, 218, 190))
        if i == 0: d.line([(BW / 2 - 160, y + 128), (BW / 2 + 160, y + 128)], fill=RED, width=4); y += 60
        y += 110
    _cache[key] = im; return im

# ------------------------------------------------------------------ film treatment + compose
_yy, _xx = np.ogrid[:BH, :BW]
VIG = (1 - .62 * np.clip(((_xx - BW / 2) / (BW * .58)) ** 2 + ((_yy - BH / 2) / (BH * .58)) ** 2, 0, 1))[..., None].astype(np.float32)

def film(img, fi):
    a = np.asarray(img).astype(np.float32); g = a.mean(axis=2, keepdims=True)
    sep = np.concatenate([g * 1.07, g * .95, g * .78], 2)
    redmask = ((a[..., 0] > a[..., 1] * 1.6) & (a[..., 0] > 120))[..., None]
    a = np.where(redmask, a, sep * .85 + a * .15); r = np.random.default_rng(fi)
    a *= .93 + .07 * r.random(); a = a * VIG + r.normal(0, 13, (BH, BW, 1))
    out = np.clip(a, 0, 255).astype(np.uint8)
    for _ in range(r.integers(0, 3)):
        x = int(r.integers(0, BW)); cv2.line(out, (x, 0), (x + int(r.integers(-20, 20)), BH), (235, 225, 200) if r.random() < .6 else (40, 30, 20), 1)
    for _ in range(r.integers(2, 8)): cv2.circle(out, (int(r.integers(0, BW)), int(r.integers(0, BH))), int(r.integers(1, 4)), (25, 18, 12), -1)
    M = np.float32([[1, 0, r.normal(0, 1.5)], [0, 1, r.normal(0, 2.0)]])
    return cv2.warpAffine(out, M, (BW, BH), borderMode=cv2.BORDER_REFLECT)

def iris(o, r):
    m = (((_xx - BW / 2) ** 2 + (_yy - BH / 2) ** 2) <= r * r).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]; return (o * m).astype(np.uint8)

def flash_time(ins):
    """Absolute flash time. scene.flash: fraction of the insert (0-1), absolute seconds, or false.
    Default: 0.62 for street/sea, no flash for sky."""
    sc = ins.get("scene")
    if not sc: return ins["t1"] + 99
    fl = sc.get("flash", None if sc.get("kind") == "sky" else .62)
    if fl is None or fl is False: return ins["t1"] + 99
    return float(fl) if fl > 1.5 else ins["t0"] + float(fl) * (ins["t1"] - ins["t0"])

def frame(S, ins, t, fi):
    T0, T1 = ins["t0"], ins["t1"]; dur = T1 - T0; lt = t - T0
    S2 = T0 + ins.get("map", {}).get("until", .35) * dur if ins.get("map") else T0
    IT = T0 + ins.get("intertitle", {}).get("from", .8) * dur if ins.get("intertitle") else T1 + 1
    ft = flash_time(ins)
    tq = math.floor(t * 12) / 12 if not (ft - .05 < t < ft + .35) else t          # twos, except the impact
    if t < S2: img = map_scene(ins, tq, tq - T0, dur)
    elif t < IT: img = action_scene(ins, tq, tq - S2, IT - S2, ft) if ins.get("scene") else intertitle(ins)
    else: img = intertitle(ins)
    out = film(img, fi); st = t - ft
    if 0 <= st < .25:
        k = 1 - st / .25; out = np.roll(np.clip(out.astype(np.float32) + 230 * k, 0, 255).astype(np.uint8), int(16 * k), axis=0)
    full = math.hypot(BW / 2, BH / 2)
    if lt < .6: out = iris(out, full * ease(lt / .6))
    for b in (S2, IT):
        if T0 + .6 < b < T1 - .5:
            if b - .25 < t < b: out = iris(out, full * (1 - ease((t - (b - .25)) / .25)))
            if b <= t < b + .3: out = iris(out, full * ease((t - b) / .3))
    if t > T1 - .45: out = iris(out, full * (1 - ease((t - (T1 - .45)) / .45)))
    if (S.W, S.H) != (BW, BH):
        orig = out
        s = max(S.W / BW, S.H / BH); r = cv2.resize(orig, (int(BW * s + .5), int(BH * s + .5)), interpolation=cv2.INTER_AREA)
        x0, y0 = (r.shape[1] - S.W) // 2, (r.shape[0] - S.H) // 2; out = r[y0:y0 + S.H, x0:x0 + S.W]
        if S.H > S.W * 1.2:  # 9:16: show the whole 16:9 film frame centred on a blurred, darkened fill
            fit = cv2.resize(orig, (S.W, int(BH * S.W / BW)), interpolation=cv2.INTER_AREA)
            bgf = (cv2.GaussianBlur(out, (0, 0), 25) * .45).astype(np.uint8); y = (S.H - fit.shape[0]) // 2
            bgf[y:y + fit.shape[0]] = fit; out = bgf
    return np.ascontiguousarray(out)
