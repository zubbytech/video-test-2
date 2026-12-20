"""WAYNE Documentary Studio - evidence-board renderer.

Data-driven: every video is described by <project>/scene.json (see references/scene-spec.md).
No Python editing per video. Times can be seconds or spoken-word cues ("@princip+0.2").

  python board.py stills  <project> [t1,t2,...]   # QC stills + contact sheet (auto times if omitted)
  python board.py render  <project> [--workers N] [--preview]
  python board.py frame   <project> <t> <out.jpg>
"""
import math, os, sys, subprocess, json, shutil, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

R = 2.0            # card pixels per world unit
PADW = 50.0        # shadow padding around each card (world units)
TIME_KEYS = {"t", "t0", "t1"}


class Scene:
    def __init__(self, proj, scale=1.0, fps=None):
        self.P = project_paths(proj)
        self.sc = load_json(self.P["scene"]) or die(f"no scene.json in {proj}")
        words = load_json(self.P["words"], [])
        timing = load_json(self.P["timing"], {})
        self.cues = Cues(words); self.words = words
        self.th = theme(self.sc)
        bw, bh = FORMATS[self.sc.get("format", "16:9")]
        self.W, self.H = int(bw * scale) // 2 * 2, int(bh * scale) // 2 * 2
        self.zs = min(self.W, self.H) / 1080.0          # screen scale (fonts, offsets, base zoom)
        self.fps = fps or self.sc.get("fps", 30)
        self.DUR = float(self.sc.get("duration") or timing.get("duration") or 60)
        self.warn = []
        self._resolve_times(self.sc)
        if self.sc.get("network_reveal") is not None:
            try: self.sc["network_reveal"] = self.cues.t(self.sc["network_reveal"])
            except (KeyError, ValueError) as e: self.warn.append(str(e)); self.sc["network_reveal"] = None
        self.warn += list(dict.fromkeys(self.cues.ambiguous))
        self.WW, self.WH = self.sc.get("world", {}).get("w", 5000), self.sc.get("world", {}).get("h", 4100)
        self.rng = np.random.default_rng(1)
        self.cards = {}; self.order = []
        self._build_bg(); self._build_cards(); self._build_stamps(); self._build_camera()
        self.inserts = [i for i in self.sc.get("inserts", [])]
        cap = self.sc.get("captions", {})
        self.captions_on = cap.get("on", self.sc.get("format", "16:9") == "9:16") and bool(words)
        self._prep_screen()

    # ------------------------------------------------------------ resolution
    def _resolve_times(self, o, path=""):
        if isinstance(o, dict):
            for k, v in list(o.items()):
                if k in TIME_KEYS and isinstance(v, (str, int, float)):
                    try: o[k] = self.cues.t(v)
                    except (KeyError, ValueError) as e:
                        self.warn.append(str(e)); o[k] = None
                else: self._resolve_times(v, path + "." + k)
        elif isinstance(o, list):
            for v in o: self._resolve_times(v, path)

    def mapxy(self, x, y):
        m = self.sc.get("map") or {}
        s = m.get("scale", 3.0); return (m.get("x", 0) + x * s, m.get("y", 0) + y * s)

    def P_(self, ref):
        """Resolve any point reference to world (x, y)."""
        if ref is None: return (self.WW / 2, self.WH / 2)
        if isinstance(ref, str): ref = {"card": ref}
        if isinstance(ref, (list, tuple)): return (float(ref[0]), float(ref[1]))
        if "map" in ref: p = self.mapxy(*ref["map"])
        elif "card" in ref:
            cd = self.cards.get(ref["card"])
            if cd is None: self.warn.append(f"unknown card {ref['card']!r}"); return (self.WW / 2, self.WH / 2)
            if "line" in ref:
                x0, y0, x1, y1 = self.line_box(cd, ref["line"])
                p = self.local(cd, (x0 + x1) / 2, (y0 + y1) / 2)
            else:
                p = self.local(cd, ref.get("u", 0) * cd["bw"], ref.get("v", 0) * cd["bh"])
        else: p = (ref.get("x", 0), ref.get("y", 0))
        return (p[0] + ref.get("dx", 0), p[1] + ref.get("dy", 0))

    def local(self, cd, lx, ly):
        r = math.radians(cd["rot"]); c, s = math.cos(r), math.sin(r)
        return (cd["c"][0] + c * lx - s * ly, cd["c"][1] + s * lx + c * ly)

    def line_box(self, cd, i):
        """Line bbox in card-local world units (relative to card centre)."""
        if not cd["lines"] or i >= len(cd["lines"]):
            self.warn.append(f"card {cd['id']!r} has no text line {i}"); return (-50, -10, 50, 10)
        x0, y0, x1, y1 = cd["lines"][i]; bwp, bhp = cd["bw"] * R, cd["bh"] * R
        return ((x0 - bwp / 2) / R, (y0 - bhp / 2) / R, (x1 - bwp / 2) / R, (y1 - bhp / 2) / R)

    # ------------------------------------------------------------ background
    def _build_bg(self):
        th, WW, WH = self.th, self.WW, self.WH
        bg = np.zeros((WH, WW, 3), np.float32) + np.array(th["bg"], np.float32)
        n = cv2.resize(self.rng.random((WH // 40, WW // 40)).astype(np.float32), (WW, WH), interpolation=cv2.INTER_CUBIC)
        bg += (n[..., None] - .5) * 14
        m = self.sc.get("map")
        if m and m.get("image"):
            src = os.path.join(self.P["dir"], m["image"])
            im = cv2.imread(src)
            if im is None: self.warn.append(f"map image missing: {m['image']}")
            else:
                s = m.get("scale", 3.0)
                im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)), interpolation=cv2.INTER_CUBIC)
                x0, y0 = int(m.get("x", 0)), int(m.get("y", 0))
                im = im[:max(0, WH - y0), :max(0, WW - x0)]
                if m.get("tint", True):
                    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 1.2)
                    d, l = np.array(th["map_dark"], np.float32), np.array(th["map_light"], np.float32)
                    layer = d + (l - d) * g[..., None]
                else: layer = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
                fe = m.get("feather", 320)
                hh, ww = layer.shape[:2]
                fy = np.minimum(np.arange(hh), np.arange(hh)[::-1]) / fe
                fx = np.minimum(np.arange(ww), np.arange(ww)[::-1]) / fe
                f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * m.get("opacity", .85)
                reg = bg[y0:y0 + hh, x0:x0 + ww]; bg[y0:y0 + hh, x0:x0 + ww] = reg * (1 - f) + layer * f
                self.map_rect = (x0, y0, x0 + ww, y0 + hh)
        gs = self.sc.get("grid", 250)
        if gs:
            gc = np.array(th["grid"], np.float32)
            for g in range(0, WW, gs): bg[:, g:g + 2] = bg[:, g:g + 2] * .5 + gc * .5
            for g in range(0, WH, gs): bg[g:g + 2, :] = bg[g:g + 2, :] * .5 + gc * .5
        self.bg = np.clip(bg, 0, 255).astype(np.uint8)

    # ------------------------------------------------------------ cards
    def _frame_card(self, body, holder=None):
        """body: RGBA PIL image (paper incl. border). Adds drop shadow + holder. Returns RGBA ndarray."""
        th = self.th; pad = int(PADW * R); cw, ch = body.size
        c = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("L", c.size, 0)
        ImageDraw.Draw(sh).rectangle([pad, pad + 16 * R, pad + cw, pad + ch + 16 * R], fill=130)
        c.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14 * R)))
        c.alpha_composite(body, (pad, pad))
        holder = holder or th["holder"]; d = ImageDraw.Draw(c, "RGBA")
        if holder == "pin":
            x, y = pad + cw / 2, pad + 14 * R
            d.ellipse([x - 9 * R + 3, y - 9 * R + 6, x + 9 * R + 3, y + 9 * R + 6], fill=(0, 0, 0, 90))
            d.ellipse([x - 9 * R, y - 9 * R, x + 9 * R, y + 9 * R], fill=th["accent"] + (255,))
            d.ellipse([x - 3 * R, y - 5 * R, x + 1 * R, y - 1 * R], fill=(255, 255, 255, 150))
        elif holder == "tape":
            tw, tt = min(cw * .38, 150 * R), 30 * R; x, y = pad + cw / 2, pad
            tape = Image.new("RGBA", (int(tw), int(tt)), (226, 214, 170, 175))
            tape = tape.rotate(self.rng.uniform(-6, 6), expand=True, resample=Image.BICUBIC)
            c.alpha_composite(tape, (int(x - tape.width / 2), int(y - tape.height / 2)))
        return np.array(c)

    def _grade(self, im, grade):
        if grade in (None, "none", "color"): return im
        a = np.asarray(im.convert("RGB")).astype(np.float32)
        g = a.mean(axis=2, keepdims=True)
        g = 255 * (1 / (1 + np.exp(-(g / 255 - .5) * 5.5)) - .06) / .88          # contrast S-curve
        if grade == "sepia": a = np.concatenate([g * 1.07, g * .93, g * .74], 2)
        elif grade == "violet": a = np.concatenate([g * 1.0, g * .9, g * 1.12], 2)
        else: a = np.concatenate([g * 1.03, g * 1.0, g * .94], 2)                 # archival silver-gelatin
        a += self.rng.normal(0, 6, a.shape[:2])[..., None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def card_photo(self, spec):
        wv = spec.get("w", 500); b = spec.get("border", 14) * R
        src = os.path.join(self.P["dir"], spec.get("src", ""))
        if not spec.get("src") or not os.path.exists(src):
            self.warn.append(f"photo missing for card {spec.get('id')!r}: {spec.get('src')} (using silhouette)")
            return self.card_silhouette(dict(spec, label=spec.get("label", spec.get("caption", "NO PHOTO"))))
        im = Image.open(src).convert("RGB")
        if spec.get("crop"): im = im.crop(tuple(spec["crop"]))
        im = self._grade(im, spec.get("grade", self.sc.get("photo_grade", "archival")))
        pw = int(wv * R); ph = int(im.height * pw / im.width); im = im.resize((pw, ph), Image.LANCZOS)
        cap = spec.get("caption"); capH = int(70 * R) if cap else 0
        body = Image.new("RGBA", (pw + int(2 * b), ph + int(2 * b) + capH), self.th["paper"] + (255,))
        body.paste(im, (int(b), int(b)))
        lines = []
        if cap:
            f = font("hand", 34 * R); bb = f.getbbox(cap); x = (body.width - bb[2]) / 2; y = ph + b + 14 * R
            ImageDraw.Draw(body).text((x, y), cap, font=f, fill=(40, 36, 32)); lines.append((x + bb[0], y + bb[1], x + bb[2], y + bb[3]))
        return body, lines

    def card_silhouette(self, spec):
        wv = spec.get("w", 420); pw = int(wv * R); ph = int(pw * 1.25); b = int(14 * R); capH = int(70 * R)
        body = Image.new("RGBA", (pw + 2 * b, ph + 2 * b + capH), self.th["paper"] + (255,))
        g = np.linspace(70, 30, ph)[:, None].repeat(pw, 1)
        body.paste(Image.fromarray(g.astype(np.uint8)).convert("RGBA"), (b, b))
        d = ImageDraw.Draw(body)
        cx, top = b + pw / 2, b + ph * .22
        d.ellipse([cx - pw * .17, top, cx + pw * .17, top + pw * .4], fill=(16, 16, 16))
        d.chord([cx - pw * .42, top + pw * .45, cx + pw * .42, top + pw * 1.25], 180, 360, fill=(16, 16, 16))
        d.text((b + 16 * R, b + 12 * R), "NO PHOTOGRAPH", font=font("mono", 20 * R), fill=(150, 150, 150))
        lab = spec.get("label", ""); f = font("mono", 30 * R); bb = f.getbbox(lab or " ")
        x, y = (body.width - bb[2]) / 2, ph + b + 18 * R; d.text((x, y), lab, font=f, fill=(40, 36, 32))
        return body, [(x + bb[0], y + bb[1], x + bb[2], y + bb[3])]

    def card_doc(self, spec):
        """Typed paper documents with exact per-line bounding boxes.
        kind: note | classified | telegram | clipping | terminal"""
        kind = spec.get("kind", spec.get("type") if spec.get("type") != "doc" else "note")
        if kind == "paper": kind = "note"
        wv = spec.get("w", 560); pw = int(wv * R); base = spec.get("size", 26)
        paper = {"note": (228, 218, 196), "classified": (232, 226, 210), "telegram": (236, 222, 168),
                 "clipping": (230, 226, 214), "terminal": (12, 18, 22)}[kind]
        ink = (120, 240, 255) if kind == "terminal" else (40, 36, 32)
        items = []
        for ln in spec.get("lines", []):
            if isinstance(ln, str): ln = {"text": ln}
            elif isinstance(ln, list): ln = {"text": ln[0], "size": ln[1]}
            items.append(ln)
        # measure height
        top = {"classified": 120, "telegram": 120, "clipping": 150, "note": 40, "terminal": 60}[kind] * R
        hh = top + sum((it.get("size", base) * R) * 1.7 for it in items) + 50 * R
        ph = int(max(spec.get("h", 0) * R, hh))
        body = Image.new("RGBA", (pw, ph), paper + (255,)); d = ImageDraw.Draw(body)
        acc = self.th["accent"]
        if kind == "note":
            for i in range(0, ph, int(26 * R)): d.line([(0, i), (pw, i)], fill=(205, 196, 176), width=2)
        elif kind == "classified":
            hdr = spec.get("title", "CLASSIFIED"); f = font("mono", 44 * R); w = f.getbbox(hdr)[2]
            d.rectangle([(pw - w) / 2 - 20 * R, 28 * R, (pw + w) / 2 + 20 * R, 92 * R], outline=acc, width=int(5 * R))
            d.text(((pw - w) / 2, 34 * R), hdr, font=f, fill=acc)
        elif kind == "telegram":
            f = font("serif", 50 * R); hdr = spec.get("title", "TELEGRAM"); w = f.getbbox(hdr)[2]
            d.text(((pw - w) / 2, 26 * R), hdr, font=f, fill=(60, 44, 30))
            d.line([(30 * R, 98 * R), (pw - 30 * R, 98 * R)], fill=(60, 44, 30), width=int(3 * R))
        elif kind == "clipping":
            f = font("serif", 64 * R); hdr = spec.get("title", "THE DAILY RECORD"); w = f.getbbox(hdr)[2]
            d.text(((pw - w) / 2, 22 * R), hdr, font=f, fill=(20, 20, 20))
            d.line([(24 * R, 112 * R), (pw - 24 * R, 112 * R)], fill=(20, 20, 20), width=int(4 * R))
            d.line([(24 * R, 122 * R), (pw - 24 * R, 122 * R)], fill=(20, 20, 20), width=int(1.5 * R))
        elif kind == "terminal":
            d.rectangle([0, 0, pw, 40 * R], fill=(28, 40, 48))
            for k, col in enumerate([(230, 80, 80), (230, 190, 70), (90, 200, 110)]):
                d.ellipse([16 * R + k * 30 * R, 12 * R, 32 * R + k * 30 * R, 28 * R], fill=col)
        y = top; lines = []
        for it in items:
            sz = it.get("size", base) * R; txt = it.get("text", ""); st = it.get("style")
            if st is None: st = "serif" if kind == "clipping" and not lines else "mono"
            f = font({"serif": "serif", "hand": "hand"}.get(st, "mono"), sz * (1.45 if kind == "clipping" and not lines else 1))
            x = 36 * R
            if st == "redact" or txt.startswith("~~"):
                L = f.getbbox(txt.strip("~") or "XXXXXXXXXXXX")[2]
                d.rectangle([x, y + sz * .1, x + L, y + sz * 1.05], fill=(12, 12, 12)); bb = (0, int(sz * .1), L, int(sz * 1.05))
            else:
                d.text((x, y), txt, font=f, fill=(acc if it.get("accent") else ink)); bb = f.getbbox(txt) if txt else (0, 0, 0, int(sz))
            lines.append((x + bb[0], y + bb[1], x + bb[2], y + bb[3]))
            y += sz * (1.7 if not (kind == "clipping" and len(lines) == 1) else 2.1)
        if kind == "clipping":       # filler body text columns
            yy = y; colw = (pw - 72 * R) / 2
            while yy < ph - 40 * R:
                for k in range(2):
                    x0 = 36 * R + k * (colw + 12 * R); d.line([(x0, yy), (x0 + colw * self.rng.uniform(.8, 1), yy)], fill=(150, 146, 136), width=int(5 * R))
                yy += 16 * R
        return body, lines

    def _build_cards(self):
        for spec in self.sc.get("cards", []):
            typ = spec.get("type", "photo")
            if typ == "photo": body, lines = self.card_photo(spec)
            elif typ == "silhouette": body, lines = self.card_silhouette(spec)
            else: body, lines = self.card_doc(spec)
            img = self._frame_card(body, spec.get("holder"))
            cid = spec.get("id") or f"card{len(self.order)}"
            if spec.get("t") is None: spec["t"] = 0.0
            cd = dict(id=cid, img=img, c=(spec.get("x", 0), spec.get("y", 0)), rot=spec.get("rot", 0), t0=spec["t"],
                      bw=body.size[0] / R, bh=body.size[1] / R, lines=lines, spec=spec)
            if cid in self.cards: self.warn.append(f"duplicate card id {cid!r}")
            self.cards[cid] = cd; self.order.append(cid)

    def _build_stamps(self):
        self.stamps = []
        for st in self.sc.get("stamps", []):
            txt = st.get("text", "CLASSIFIED"); f = font("serif", st.get("size", 120) * R)
            tw = f.getbbox(txt)[2] + 60 * R; th_ = st.get("size", 120) * R * 1.42
            c = Image.new("RGBA", (int(tw), int(th_)), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
            col = rgb(st["color"]) if st.get("color") else self.th["accent"]
            d.rectangle([6 * R, 6 * R, tw - 6 * R, th_ - 6 * R], outline=col + (235,), width=int(9 * R))
            d.text((30 * R, 12 * R), txt, font=f, fill=col + (235,))
            a = np.array(c); a[..., 3] = a[..., 3] * (self.rng.random(a.shape[:2]) > .22)
            self.stamps.append(dict(img=a, c=self.P_(st.get("at")), rot=st.get("rot", -12), t0=st.get("t") or 0))

    # ------------------------------------------------------------ camera
    def _fit(self, pts, fill):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        bw, bh = max(60, max(xs) - min(xs)), max(60, max(ys) - min(ys))
        z = min(fill * self.H / bh, (fill + .2) * self.W / bw) / self.zs
        return ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, z)

    def card_corners(self, cd):
        return [self.local(cd, u * cd["bw"] / 2, v * cd["bh"] / 2) for u in (-1, 1) for v in (-1, 1)]

    def _target(self, b):
        rot = b.get("rot", 0); fill = b.get("fill", .62)
        if b.get("overview"):
            pts = [p for cid in self.order if self.cards[cid]["t0"] <= b["t"] + 1 for p in self.card_corners(self.cards[cid])]
            if hasattr(self, "map_rect") and b.get("include_map", True):
                x0, y0, x1, y1 = self.map_rect; pts += [(x0 + 300, y0 + 300), (x1 - 300, y1 - 300)]
            cx, cy, z = self._fit(pts or [(0, 0), (self.WW, self.WH)], b.get("fill", .82))
        elif b.get("focus"):
            ids = b["focus"] if isinstance(b["focus"], list) else [b["focus"]]
            pts = [p for i in ids if i in self.cards for p in self.card_corners(self.cards[i])]
            if not pts: self.warn.append(f"camera focus unknown: {ids}"); pts = [(self.WW / 2, self.WH / 2)]
            cx, cy, z = self._fit(pts, fill)
        else:
            cx, cy = self.P_(b.get("at")); z = 1.0
        if b.get("zoom"): z = b["zoom"]
        cx += b.get("dx", 0); cy += b.get("dy", 0)
        return (cx, cy, z, rot)

    def _build_camera(self):
        beats = [b for b in self.sc.get("camera", []) if b.get("t") is not None]
        if not beats:   # auto: follow every card, overview at the end
            beats = [dict(t=self.cards[c]["t0"], focus=c, rot=(-1.5 if i % 2 else 1.5)) for i, c in enumerate(self.order)]
            beats.append(dict(t=max(0, self.DUR - 6), overview=True))
        beats.sort(key=lambda b: b["t"])
        K = []; prev = None
        for i, b in enumerate(beats):
            tgt = self._target(b); nxt = beats[i + 1]["t"] if i + 1 < len(beats) else self.DUR
            span = max(.2, nxt - b["t"]); md = b.get("move", min(.9, span * .35))
            dr = b.get("drift", .1); end = (tgt[0] + b.get("pan", [0, 0])[0], tgt[1] + b.get("pan", [0, 0])[1], tgt[2] * (1 + dr), tgt[3])
            if prev is None: K.append((b["t"], *tgt)); K.append((max(b["t"] + .01, nxt), *end))
            else:
                K.append((b["t"], *prev)); K.append((b["t"] + md, *tgt)); K.append((max(b["t"] + md + .01, nxt), *end))
            prev = end
        if K[0][0] > 0: K.insert(0, (0.0, *K[0][1:]))
        self.K = K

    def cam(self, t):
        K = self.K
        if t <= K[0][0]: return list(K[0][1:])
        for a, b in zip(K, K[1:]):
            if a[0] <= t <= b[0]:
                u = ease((t - a[0]) / max(1e-6, b[0] - a[0]))
                z = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u)
                return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, z, a[4] + (b[4] - a[4]) * u]
        return list(K[-1][1:])

    # ------------------------------------------------------------ transforms
    def world_M(self, C):
        cx, cy, z, r = C; z *= self.zs; a = math.radians(-r); c, s = math.cos(a) * z, math.sin(a) * z
        return np.array([[c, -s, self.W / 2 - c * cx + s * cy], [s, c, self.H / 2 - s * cx - c * cy]], np.float32)

    def to_screen(self, p, C):
        cx, cy, z, r = C; z *= self.zs; a = math.radians(-r)
        x, y = (p[0] - cx) * z, (p[1] - cy) * z
        return (x * math.cos(a) - y * math.sin(a) + self.W / 2, x * math.sin(a) + y * math.cos(a) + self.H / 2)

    def card_M(self, cd, C, k=1.0, dy=0):
        h, w = cd["img"].shape[:2]; rr = math.radians(cd["rot"]); k = k / R
        c, s = math.cos(rr) * k, math.sin(rr) * k
        L = np.array([[c, -s, cd["c"][0] - (c * w / 2 - s * h / 2)], [s, c, cd["c"][1] + dy - (s * w / 2 + c * h / 2)], [0, 0, 1]])
        return (np.vstack([self.world_M(C), [0, 0, 1]]) @ L)[:2].astype(np.float32)

    def blend(self, frame, rgba, M):
        w = cv2.warpAffine(rgba, M, (self.W, self.H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        a = w[..., 3:4].astype(np.float32) / 255
        frame *= (1 - a); frame += w[..., :3] * a

    # ------------------------------------------------------------ vector marks
    def draw_marks(self, t, C):
        th = self.th; acc = th["accent"]; z = C[2] * self.zs
        L = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for e in self.sc.get("circles", []):
            t0 = e.get("t")
            if t0 is None or t < t0: continue
            ref = e.get("on") or e.get("at"); c = self.P_(ref); rx, ry = e.get("rx"), e.get("ry")
            if isinstance(ref, dict) and "card" in ref and rx is None:
                cd = self.cards.get(ref["card"])
                if cd and "line" in ref:
                    x0, y0, x1, y1 = self.line_box(cd, ref["line"]); rx, ry = (x1 - x0) / 2 + e.get("pad_x", 22), (y1 - y0) / 2 + e.get("pad_y", 16)
                elif cd: rx, ry = cd["bw"] / 2 + 30, cd["bh"] / 2 + 30
            rx, ry = rx or 120, ry or 80
            rot = self.cards[ref["card"]]["rot"] if isinstance(ref, dict) and ref.get("card") in self.cards else 0
            frac = clamp((t - t0) / e.get("dur", .45)); n = int(90 * frac) + 2; pts = []
            ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            for i in range(n):
                a = -2.3 + 2 * math.pi * 1.08 * i / 89; j = 1 + .04 * math.sin(i * .7 + t0)
                lx, ly = rx * j * math.cos(a), ry * j * math.sin(a)
                pts.append(self.to_screen((c[0] + ca * lx - sa * ly, c[1] + sa * lx + ca * ly), C))
            d.line(pts, fill=acc + (240,), width=max(3, int(5 * z)), joint="curve")
        for s in self.sc.get("strings", []):
            t0 = s.get("t")
            if t0 is None or t < t0: continue
            u = ease((t - t0) / s.get("dur", .8)); a = self.to_screen(self.P_(s["from"]), C); b0 = self.to_screen(self.P_(s["to"]), C)
            sag = s.get("sag", 25) * z; pts = []
            for k in range(25):
                f = u * k / 24; pts.append((a[0] + (b0[0] - a[0]) * f, a[1] + (b0[1] - a[1]) * f + math.sin(f / max(u, 1e-3) * math.pi) * sag * u))
            d.line(pts, fill=acc + (230,), width=max(2, int(4 * z)))
            for p in (pts[0], pts[-1]): d.ellipse([p[0] - 7 * self.zs, p[1] - 7 * self.zs, p[0] + 7 * self.zs, p[1] + 7 * self.zs], fill=acc + (255,))
        for r in self.sc.get("routes", []):
            t0 = r.get("t")
            if t0 is None or t < t0: continue
            pts = [self.to_screen(self.P_(p), C) for p in r["points"]]; segs = len(pts) - 1
            Lr = clamp((t - t0) / r.get("dur", 1.2)) * segs; head = pts[0]
            for i in range(segs):
                if Lr <= i: break
                f = min(1, Lr - i); a, b = pts[i], pts[i + 1]; b = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); head = b
                if r.get("dashed", True):
                    n = max(1, int(math.dist(a, b) // (14 * self.zs)))
                    for k in range(0, n, 2):
                        p, q = k / n, min(1, (k + 1) / n)
                        d.line([(a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p), (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], fill=acc + (240,), width=max(3, int(5 * z)))
                else: d.line([a, b], fill=acc + (240,), width=max(3, int(5 * z)))
            d.ellipse([head[0] - 9 * self.zs, head[1] - 9 * self.zs, head[0] + 9 * self.zs, head[1] + 9 * self.zs], fill=acc + (255,))
        for kind in ("underlines", "highlights"):
            for u_ in self.sc.get(kind, []):
                t0 = u_.get("t"); cd = self.cards.get(u_.get("card"))
                if t0 is None or t < t0 or cd is None: continue
                x0, y0, x1, y1 = self.line_box(cd, u_.get("line", 0)); f = ease((t - t0) / u_.get("dur", .45))
                if kind == "underlines":
                    yy = y1 + u_.get("y_pad", 6)
                    A = self.to_screen(self.local(cd, x0 - 4, yy), C); B = self.to_screen(self.local(cd, x0 - 4 + (x1 - x0 + 8) * f, yy), C)
                    d.line([A, B], fill=acc + (240,), width=max(3, int(5 * z)))
                else:
                    col = rgb(u_.get("color", "#ffd84a")) if u_.get("color") != "accent" else acc
                    xe = x0 - 6 + (x1 - x0 + 12) * f
                    poly = [self.to_screen(self.local(cd, x, y), C) for x, y in ((x0 - 6, y0 - 4), (xe, y0 - 4), (xe, y1 + 4), (x0 - 6, y1 + 4))]
                    d.polygon(poly, fill=col + (110,))
        glow_layer = L.copy() if th.get("glow") else None
        # tags (screen-space, constant size)
        fm = font("mono", 30 * self.zs); net = self.sc.get("network_reveal")
        for tg in self.sc.get("tags", []):
            t0 = tg.get("t")
            if t0 is None or t < t0: continue
            life = 1 - ss((t - t0 - tg.get("hold", 7)) / .5)
            if net is not None and t > net: life = max(life, ss((t - net) / .6))
            if life <= 0: continue
            LA = int(235 * life); txt = tg["text"].upper() if tg.get("upper", True) else tg["text"]
            n = min(len(txt), int((t - t0) * 22)); s = txt[:n]
            if n < len(txt) or (int(t * 2.5) % 2 == 0 and t - t0 < 3): s += "_"
            p = self.to_screen(self.P_(tg.get("at")), C); off = tg.get("off", [40, -70])
            q = (p[0] + off[0] * self.zs, p[1] + off[1] * self.zs)
            if not (-600 < q[0] < self.W + 100 and -100 < q[1] < self.H + 100): continue
            tw = fm.getbbox(txt + "_")[2]; hgt = 48 * self.zs
            q = (min(max(q[0], 24 * self.zs), self.W - tw - 24 * self.zs), min(max(q[1], 24 * self.zs), self.H - hgt - 24 * self.zs))
            d.line([p, (q[0], q[1] + hgt / 2)], fill=acc + (LA,), width=max(2, int(2 * self.zs)))
            d.ellipse([p[0] - 6 * self.zs, p[1] - 6 * self.zs, p[0] + 6 * self.zs, p[1] + 6 * self.zs], fill=acc + (LA,))
            d.rectangle([q[0] - 10 * self.zs, q[1] - 4 * self.zs, q[0] + tw + 10 * self.zs, q[1] + hgt], fill=th["tag_bg"] + (LA,))
            d.text((q[0], q[1] + 2 * self.zs), s, font=fm, fill=th["tag_fg"] + (LA,))
        return L, glow_layer

    # ------------------------------------------------------------ screen overlays
    def _prep_screen(self):
        yy, xx = np.ogrid[:self.H, :self.W]
        self.vig = (1 - .45 * np.clip(((xx - self.W / 2) / (self.W * .62)) ** 2 + ((yy - self.H / 2) / (self.H * .62)) ** 2, 0, 1))[..., None].astype(np.float32)
        self.grains = [self.rng.normal(0, 7, (self.H, self.W, 1)).astype(np.float32) for _ in range(6)]
        self.glowg = np.exp(-(((xx - self.W / 2) / (self.W * .36)) ** 2 + ((yy - self.H / 2) / (self.H * .37)) ** 2)).astype(np.float32)

    def center_text(self, d, y, s, f, fill):
        w = f.getbbox(s)[2]; d.text(((self.W - w) / 2, y), s, font=f, fill=fill); return (self.W - w) / 2, w

    def wrap(self, s, f, maxw):
        out, cur = [], ""
        for w in s.split():
            trial = (cur + " " + w).strip()
            if f.getbbox(trial)[2] > maxw and cur: out.append(cur); cur = w
            else: cur = trial
        return out + ([cur] if cur else [])

    def screen_overlays(self, f, t):
        """f: float RGB frame. Returns float RGB frame."""
        z = self.zs; acc = self.th["accent"]; W, H = self.W, self.H; cy = H / 2
        for o in self.sc.get("overlays", []):
            t0, t1 = o.get("t0"), o.get("t1")
            if t0 is None: continue
            if t1 is None: t1 = t0 + 4 if o["type"] != "end" else self.DUR + 1
            if not (t0 <= t <= t1): continue
            fade_out = 1 - ss((t - (t1 - .4)) / .4) if o["type"] != "end" else 1
            a = ss((t - t0) / .35) * fade_out; f *= 1 - o.get("dim", .7 if o["type"] != "end" else .85) * a
            if o["type"] == "year":
                fl = math.exp(-(t - t0) * 5) * a; f += (self.glowg * fl * 120)[..., None] * np.array([230, 120, 40]) / 230
            pil = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(pil, "RGBA"); al = int(255 * a)
            lt = t - t0; ty = o["type"]; fg = (240, 236, 225, al)
            if ty == "year":
                big = str(o.get("big", "")); roll = clamp((lt - .15) / .7)
                if roll < 1 and big[-1:].isdigit():
                    big = big[:-1] + str(int(roll * 23) % 10) if roll < .95 else big
                if o.get("small"): self.center_text(d, cy - 200 * z, o["small"], font("mono", 44 * z), (220, 220, 210, al))
                self.center_text(d, cy - 130 * z, big, font("serif", 190 * z), fg)
                for x0, x1 in ((W / 2 - 400 * z, W / 2 - 100 * z), (W / 2 + 100 * z, W / 2 + 400 * z)):
                    d.line([(x0, cy + 100 * z), (x1, cy + 100 * z)], fill=(200, 200, 190, al), width=max(1, int(2 * z)))
            elif ty == "thesis":
                s1 = o.get("old", ""); fs1 = 50 * z
                while fs1 > 18 and font("mono", fs1).getbbox(s1)[2] > W * .9: fs1 -= 2
                f1 = font("mono", fs1); n = min(len(s1), int(max(0, lt - .3) * 16))
                w1 = f1.getbbox(s1)[2]; x1 = (W - w1) / 2; d.text((x1, cy - 140 * z), s1[:n], font=f1, fill=(220, 220, 212, al))
                ts = .3 + len(s1) / 16 + .4
                if lt > ts: u = ease((lt - ts) / .5); d.line([(x1 - 10, cy - 108 * z), (x1 - 10 + (w1 + 20) * u, cy - 108 * z)], fill=acc + (al,), width=max(3, int(6 * z)))
                if lt > ts + .9:
                    f2 = font("serif", o.get("size", 150) * z); s2 = o.get("new", ""); n2 = min(len(s2), int((lt - ts - .9) * 12))
                    lines = self.wrap(s2, f2, W * .86); yy = cy - 40 * z; shown = 0
                    for ln in lines:
                        k = max(0, min(len(ln), n2 - shown)); shown += len(ln) + 1
                        x, w = self.center_text(d, yy, ln[:k] if k < len(ln) else ln, f2, fg) if k else (0, 0)
                        if k == len(ln) and ln is lines[-1] and n2 >= len(s2): d.text((x + f2.getbbox(ln)[2], yy), ".", font=f2, fill=acc + (al,))
                        yy += f2.size * 1.05
            elif ty in ("quote", "text"):
                fq = font("serif", o.get("size", 78 if ty == "quote" else 96) * z)
                s = (f"“{o['text']}”" if ty == "quote" else o["text"])
                lines = self.wrap(s, fq, W * .8); yy = cy - len(lines) * fq.size * .6
                for ln in lines: self.center_text(d, yy, ln, fq, fg); yy += fq.size * 1.2
                if o.get("who"):
                    d.line([(W / 2 - 60 * z, yy + 20 * z), (W / 2 + 60 * z, yy + 20 * z)], fill=acc + (al,), width=max(2, int(4 * z)))
                    self.center_text(d, yy + 44 * z, "— " + o["who"].upper(), font("mono", 36 * z), (220, 220, 212, al))
            elif ty == "counter":
                v0, v1 = float(o.get("from", 0)), float(o.get("to", 100)); u = ease((lt - .2) / o.get("dur", 1.6))
                v = v0 + (v1 - v0) * u; dec = int(o.get("decimals", 0 if float(v1).is_integer() else 1))
                s = f"{o.get('prefix', '')}{v:,.{dec}f}{o.get('suffix', '')}"
                self.center_text(d, cy - 150 * z, s, font("serif", 200 * z), acc + (al,) if o.get("accent", True) else fg)
                if o.get("label"): self.center_text(d, cy + 90 * z, o["label"].upper(), font("mono", 42 * z), (220, 220, 212, al))
            elif ty == "chapter":
                self.center_text(d, cy - 120 * z, (o.get("kicker") or "CHAPTER").upper(), font("mono", 40 * z), acc + (al,))
                fs = font("serif", 120 * z); yy = cy - 50 * z
                for ln in self.wrap(o.get("title", ""), fs, W * .84): self.center_text(d, yy, ln, fs, fg); yy += fs.size * 1.08
            elif ty == "end":
                a2 = ss(lt / .6); al2 = int(255 * a2); fe = font("serif", o.get("size", 140) * z); yy = cy - 120 * z
                for ln in self.wrap(o.get("title", ""), fe, W * .86): self.center_text(d, yy, ln, fe, acc + (al2,)); yy += fe.size * 1.05
                if o.get("sub"): self.center_text(d, yy + 30 * z, o["sub"].upper(), font("mono", 40 * z), (220, 220, 212, al2))
                if o.get("brand"): self.center_text(d, H - 120 * z, o["brand"], font("mono", 28 * z), (170, 170, 165, int(al2 * .8)))
            elif ty == "lower":
                fn, fr = font("serif", 56 * z), font("mono", 30 * z); x, y = 90 * z, H - 250 * z
                w = max(fn.getbbox(o.get("name", ""))[2], fr.getbbox(o.get("role", ""))[2]) + 60 * z
                d.rectangle([x - 30 * z, y - 20 * z, x - 30 * z + w * ss(lt / .4), y + 120 * z], fill=(12, 12, 12, int(al * .85)))
                d.rectangle([x - 30 * z, y - 20 * z, x - 22 * z, y + 120 * z], fill=acc + (al,))
                d.text((x, y), o.get("name", ""), font=fn, fill=fg); d.text((x, y + 70 * z), o.get("role", "").upper(), font=fr, fill=(210, 210, 200, al))
            out = np.asarray(pil).astype(np.float32)
            if ty == "end" and 0 < lt < .5:  # glitch slices
                r = np.random.default_rng(int(t * 100))
                for _ in range(6):
                    y = int(r.integers(int(cy - 140 * z), int(cy + 120 * z))); hh = int(r.integers(8, 30)); s_ = int(r.integers(-60, 60))
                    out[y:y + hh] = np.roll(out[y:y + hh], s_, axis=1)
            if ty == "end" and o.get("fade", True): out *= 1 - ss((t - (self.DUR - .7)) / .6)
            f = out
        if self.captions_on: f = self.captions(f, t)
        return f

    def captions(self, f, t):
        cap = self.sc.get("captions", {}); mw = cap.get("max_words", 3); words = self.words
        if not hasattr(self, "_groups"):
            self._groups, cur = [], []
            for i, w in enumerate(words):
                cur.append(i)
                if len(cur) == mw or w["w"][-1:] in ".,!?;:" or (i + 1 < len(words) and words[i + 1]["s"] - w["e"] > .45):
                    self._groups.append(cur); cur = []
            if cur: self._groups.append(cur)
        idx = next((i for i, w in enumerate(words) if w["s"] <= t < max(w["e"], w["s"] + .05) + .25), None)
        if idx is None: return f
        grp = [words[i] for g in self._groups if idx in g for i in g]
        if any(o.get("t0") is not None and o["t0"] <= t <= (o.get("t1") or o["t0"] + 4) for o in self.sc.get("overlays", [])): return f
        emph = {norm(e) for e in cap.get("emphasis", [])}
        pil = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(pil, "RGBA"); z = self.zs
        txts = [w["w"].upper().strip(",.;:!?\"") for w in grp]; fs = cap.get("size", 76) * z
        while fs > 24 * z and font("sans", fs).getbbox(" ".join(txts))[2] > self.W * .88: fs -= 3 * z
        fc = font("sans", fs); widths = [fc.getbbox(s + " ")[2] for s in txts]; x = (self.W - sum(widths)) / 2; y = self.H * cap.get("y", .74)
        for s, w_, wd in zip(txts, grp, widths):
            col = self.th["accent"] if norm(w_["w"]) in emph or w_ is words[idx] and cap.get("karaoke", True) else (255, 255, 255)
            d.text((x, y), s, font=fc, fill=col + (255,), stroke_width=int(7 * z), stroke_fill=(0, 0, 0, 255)); x += wd
        return np.asarray(pil).astype(np.float32)

    # ------------------------------------------------------------ frame
    def frame(self, t, fi=0):
        for ins in self.inserts:
            if ins.get("t0") is not None and ins["t0"] <= t < ins["t1"]:
                import vintage
                return vintage.frame(self, ins, t, fi)
        C = self.cam(t)
        hits = list(self.sc.get("hits", [])) + [dict(t=s["t0"], type="shake", strength=14) for s in self.stamps]
        for h in hits:
            st = h.get("t")
            if st is not None and h.get("type", "shake") in ("shake", "flash") and st < t < st + .35:
                k = (1 - (t - st) / .35) * h.get("strength", 14); C[0] += k * math.sin(t * 90) / C[2]; C[1] += k * math.cos(t * 77) / C[2]
        f = cv2.warpAffine(self.bg, self.world_M(C), (self.W, self.H), flags=cv2.INTER_LINEAR, borderValue=tuple(int(v) for v in self.th["bg"])).astype(np.float32)
        for cid in self.order:
            cd = self.cards[cid]
            if t < cd["t0"]: continue
            u = (t - cd["t0"]) / .45; sc = 1.12 - .12 * backout(u); dy = -60 * (1 - ease(u))
            p = self.to_screen(cd["c"], C); r = max(cd["img"].shape[:2]) / R * C[2] * self.zs
            if p[0] + r < 0 or p[0] - r > self.W or p[1] + r < 0 or p[1] - r > self.H: continue
            im = cd["img"]
            if u < 1: im = im.copy(); im[..., 3] = (im[..., 3] * ss(u * 1.6)).astype(np.uint8)
            self.blend(f, im, self.card_M(dict(cd, img=im), C, sc, dy))
        for s in self.stamps:
            if t > s["t0"]:
                u = (t - s["t0"]) / .2; self.blend(f, s["img"], self.card_M(s, C, 1.6 - .6 * backout(u, 2.2)))
        L, G = self.draw_marks(t, C)
        if G is not None:
            g = np.asarray(G.filter(ImageFilter.GaussianBlur(9 * self.zs))).astype(np.float32)
            f += g[..., :3] * (g[..., 3:4] / 255) * 1.1
        La = np.asarray(L).astype(np.float32); a = La[..., 3:4] / 255; f = f * (1 - a) + La[..., :3] * a
        f = self.screen_overlays(f, t)
        for h in hits:
            st = h.get("t")
            if st is None: continue
            if h.get("type") == "flash" and st < t < st + .3:
                k = 1 - (t - st) / .3; f = f + 160 * k
                f[..., 0] = np.roll(f[..., 0], int(12 * k), axis=1); f[..., 2] = np.roll(f[..., 2], -int(12 * k), axis=1)
            if h.get("type", "shake") in ("shake", "split") and st < t < st + .2:
                f[..., 0] = np.roll(f[..., 0], 10, axis=1); f[..., 2] = np.roll(f[..., 2], -10, axis=1)
        f = f * self.vig + self.grains[fi % 6]
        if t < .5: f *= t / .5
        return np.clip(f, 0, 255).astype(np.uint8)

    # ------------------------------------------------------------ QC helpers
    def event_times(self):
        ts = set()
        for b in self.sc.get("camera", []):
            if b.get("t") is not None: ts.add(round(b["t"] + 1.3, 2))
        for k in ("circles", "strings", "underlines", "highlights", "routes", "tags"):
            for e in self.sc.get(k, []):
                if e.get("t") is not None: ts.add(round(e["t"] + e.get("dur", .8) + .6, 2))
        for s in self.stamps: ts.add(round(s["t0"] + .5, 2))
        for o in self.sc.get("overlays", []):
            if o.get("t0") is not None: ts.add(round(o["t0"] + 1.6, 2))
        for i in self.inserts:
            if i.get("t0") is not None:
                for fr in (.15, .45, .8): ts.add(round(i["t0"] + (i["t1"] - i["t0"]) * fr, 2))
        if not ts: ts = {round(x, 2) for x in np.linspace(1, self.DUR - 1, 12)}
        return sorted(t for t in ts if 0 <= t < self.DUR)


# ---------------------------------------------------------------- outputs
def ffmpeg_writer(out, W, H, fps, crf=18):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)

def render_chunk(proj, a, b, out, scale, fps):
    S = Scene(proj, scale, fps); w = ffmpeg_writer(out, S.W, S.H, S.fps)
    for fi in range(a, b):
        w.stdin.write(S.frame(fi / S.fps, fi).tobytes())
        if fi % (S.fps * 10) == 0: print(f"  chunk {a}-{b}: frame {fi} ({100 * (fi - a) // max(1, b - a)}%)", flush=True)
    w.stdin.close(); w.wait()

def render(proj, workers=None, preview=False):
    scale, fps = (.5, 15) if preview else (1.0, None)
    S = Scene(proj, scale, fps)
    for w in S.warn: print("WARN:", w)
    N = int(S.DUR * S.fps); workers = workers or safe_workers()
    os.makedirs(S.P["out"], exist_ok=True); out = os.path.join(S.P["out"], "preview.mp4" if preview else "board.mp4")
    tmp = tempfile.mkdtemp(prefix="wdoc_"); bounds = np.linspace(0, N, workers + 1).astype(int); procs = []
    print(f"rendering {N} frames @ {S.W}x{S.H} {S.fps}fps on {workers} workers -> {out}")
    for i in range(workers):
        part = os.path.join(tmp, f"p{i:03d}.mp4")
        procs.append((part, subprocess.Popen([sys.executable, os.path.abspath(__file__), "_chunk", proj, str(bounds[i]), str(bounds[i + 1]), part, str(scale), str(S.fps)])))
    limit = float(os.environ.get("WDOC_RENDER_TIMEOUT", max(1800, S.DUR * 60)))   # seconds; generous, never infinite
    import time as _t; t0 = _t.time(); bad = []
    for part, p in procs:
        try: rc = p.wait(timeout=max(1, limit - (_t.time() - t0)))
        except subprocess.TimeoutExpired:
            for _, q in procs: q.kill()
            die(f"render timed out after {limit:.0f}s on {workers} workers - re-run with fewer: render <proj> --workers 2")
        if rc != 0: bad.append(rc)
    if bad:
        die(f"a render worker failed (exit {bad[0]}; -9 usually means out of memory) - re-run with fewer: render <proj> --workers 2")
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p, _ in procs))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("done:", out); return out

def stills(proj, times=None, scale=.5):
    S = Scene(proj, scale)
    for w in S.warn: print("WARN:", w)
    times = times or S.event_times(); d = os.path.join(S.P["out"], "stills"); os.makedirs(d, exist_ok=True)
    for f_ in os.listdir(d): os.remove(os.path.join(d, f_))
    tiles = []
    for t in times:
        im = S.frame(t, int(t * S.fps)); p = os.path.join(d, f"t{t:07.2f}.jpg")
        cv2.imwrite(p, cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88]); tiles.append((t, im))
    # contact sheet: 4 columns, time labels
    cols = 4 if S.W > S.H else 6; tw = 480 if S.W > S.H else 240; th_ = int(tw * S.H / S.W)
    rows = math.ceil(len(tiles) / cols); sheet = Image.new("RGB", (cols * tw, rows * (th_ + 26)), (20, 20, 20)); dd = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(tiles):
        x, y = (i % cols) * tw, (i // cols) * (th_ + 26)
        sheet.paste(Image.fromarray(im).resize((tw, th_)), (x, y + 26)); dd.text((x + 6, y + 4), f"{t:.2f}s", font=font("mono", 18), fill=(255, 220, 80))
    sp = os.path.join(S.P["out"], "contact_sheet.jpg"); sheet.save(sp, quality=88)
    print(f"{len(tiles)} stills -> {d}\ncontact sheet -> {sp}"); return sp

if __name__ == "__main__":
    a = sys.argv
    if len(a) < 3: print(__doc__); sys.exit(1)
    if a[1] == "_chunk": render_chunk(a[2], int(a[3]), int(a[4]), a[5], float(a[6]), int(a[7]))
    elif a[1] == "render":
        wk = int(a[a.index("--workers") + 1]) if "--workers" in a else None
        render(a[2], wk, "--preview" in a)
    elif a[1] == "stills":
        ts = [float(x) for x in a[3].split(",")] if len(a) > 3 and not a[3].startswith("-") else None
        stills(a[2], ts, 1.0 if "--full" in a else .5)
    elif a[1] == "frame":
        S = Scene(a[2]); cv2.imwrite(a[4], cv2.cvtColor(S.frame(float(a[3])), cv2.COLOR_RGB2BGR))
    else: print(__doc__)
