"""Shared helpers for the WAYNE Documentary Studio engine.

Fonts, colours, easing, themes, scene loading and spoken-word cue resolution.
Every other script imports from here, so keep it dependency-light (numpy + Pillow only).
"""
import json, math, os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- fonts
# Portable font search: macOS, Linux (incl. AI sandboxes), Windows. First hit wins.
FONT_CANDIDATES = {
    "mono": [
        "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/liberation-mono/LiberationMono-Bold.ttf",
        "C:/Windows/Fonts/courbd.ttf",
    ],
    "serif": [
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
        "C:/Windows/Fonts/georgiab.ttf",
    ],
    "sans": [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ],
    "hand": [
        "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf",
        "/System/Library/Fonts/Supplemental/Chalkduster.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
        "C:/Windows/Fonts/segoepr.ttf",
    ],
}
_font_paths, _font_cache = {}, {}

def font_path(kind):
    if kind not in _font_paths:
        env = os.environ.get("WDOC_FONT_" + kind.upper())
        cands = ([env] if env else []) + FONT_CANDIDATES[kind]
        cands += glob.glob(os.path.join(HERE, "..", "fonts", f"{kind}*.tt[fc]"))
        _font_paths[kind] = next((p for p in cands if p and os.path.exists(p)), None)
        if _font_paths[kind] is None and kind != "mono":
            _font_paths[kind] = font_path("mono") if kind == "hand" else font_path("serif" if kind == "sans" else "mono")
    return _font_paths[kind]

def font(kind, size):
    from PIL import ImageFont
    size = max(6, int(size)); key = (kind, size)
    if key not in _font_cache:
        p = font_path(kind)
        _font_cache[key] = ImageFont.truetype(p, size) if p else ImageFont.load_default(size)
    return _font_cache[key]

# ---------------------------------------------------------------- maths
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

def rgb(c):
    """'#d0312d' | [r,g,b] -> (r,g,b)."""
    if isinstance(c, str):
        c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c[:3])

# ---------------------------------------------------------------- themes
# All colours RGB. "accent" is the single meaning colour (circles, strings, stamps, end title).
THEMES = {
    "map_board":    dict(bg="#16282a", grid="#1f3436", accent="#d0312d", paper="#eae3d2", tag_bg="#0e0e0e", tag_fg="#ebebe4",
                         map_dark="#14262a", map_light="#709696", holder="pin", text="#ebebe4", glow=False),
    "paper_press":  dict(bg="#e9e2cf", grid="#c9d3d9", accent="#d0312d", paper="#fbf8ef", tag_bg="#151515", tag_fg="#f3f0e6",
                         map_dark="#8d8a80", map_light="#e9e2cf", holder="tape", text="#1b1b1b", glow=False),
    "dossier":      dict(bg="#1e1e20", grid="#252528", accent="#d0312d", paper="#e6dcc6", tag_bg="#0c0c0c", tag_fg="#e8e4d8",
                         map_dark="#1e1e20", map_light="#77746c", holder="tape", text="#e8e4d8", glow=False),
    "chalk":        dict(bg="#17211b", grid="#1c2a22", accent="#d0312d", paper="#e9e6dc", tag_bg="#f1efe6", tag_fg="#121212",
                         map_dark="#17211b", map_light="#6f8277", holder="pin", text="#f1efe6", glow=False),
    "digital":      dict(bg="#07080b", grid="#0e1a22", accent="#e03a3a", paper="#d9dde3", tag_bg="#0b1218", tag_fg="#8ff0ff",
                         map_dark="#07080b", map_light="#2a5a6a", holder="none", text="#d9f6ff", glow=True),
    # WAYNE signature look: deep violet board, neon purple meaning colour, purple glow.
    "wayne_violet": dict(bg="#0d0718", grid="#1a0f2e", accent="#a855f7", paper="#ece6f5", tag_bg="#120a22", tag_fg="#f4efff",
                         map_dark="#0d0718", map_light="#5b3f86", holder="pin", text="#f4efff", glow=True),
}

def theme(scene):
    t = dict(THEMES[scene.get("theme", "map_board")])
    t.update({k: v for k, v in scene.get("theme_overrides", {}).items()})
    if scene.get("accent"): t["accent"] = scene["accent"]
    return {k: (rgb(v) if isinstance(v, (str, list)) and k not in ("holder",) else v) for k, v in t.items()}

# ---------------------------------------------------------------- formats
FORMATS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}

# ---------------------------------------------------------------- words / cues
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())

class Cues:
    """Resolves time values. A time can be a number (seconds) or a spoken-word cue string:
       "@princip"            first time the word is spoken (start of the word)
       "@gavrilo princip"    a phrase (start of its first word)
       "@princip#2"          second occurrence
       "@princip+0.4"        offset in seconds (also -0.2)
       "@princip>end"        end of the word/phrase instead of its start
    """
    def __init__(self, words):
        self.ambiguous = []; self.words = words or []; self.n = [norm(w["w"]) for w in self.words]

    def find(self, phrase, nth=1):
        toks = [norm(t) for t in phrase.split() if norm(t)]
        if not toks: return None
        hits = 0
        for i in range(len(self.n) - len(toks) + 1):
            if all(self.n[i + j] == toks[j] or (len(toks[j]) > 3 and self.n[i + j].startswith(toks[j]))
                   for j in range(len(toks))):
                hits += 1
                if hits == nth: return i, i + len(toks) - 1
        return None

    def t(self, v, default=None):
        if v is None: return default
        if isinstance(v, (int, float)): return float(v)
        s = str(v).strip()
        if not s.startswith("@"):
            return float(s)
        m = re.match(r"@(.+?)(?:#(\d+))?(>end)?([+-][\d.]+)?$", s)
        if not m: raise ValueError(f"bad cue {v!r}")
        phrase, nth, use_end, off = m.group(1), int(m.group(2) or 1), bool(m.group(3)), float(m.group(4) or 0)
        if m.group(2) is None and self.find(phrase, 2) is not None:
            k = 2
            while self.find(phrase, k + 1) is not None: k += 1
            self.ambiguous.append(f"cue {v!r} is spoken {k} times; using the 1st at {self.words[self.find(phrase)[0]]['s']:.2f}s. Write '@{phrase}#1' to confirm or '#2'.. to pick another")
        hit = self.find(phrase, nth)
        if hit is None:
            raise KeyError(f"cue {v!r}: '{phrase}' (occurrence {nth}) is not in words.json")
        i, j = hit
        return round((self.words[j]["e"] if use_end else self.words[i]["s"]) + off, 3)

def load_json(p, default=None):
    if not os.path.exists(p): return default
    with open(p) as f: return json.load(f)

def project_paths(proj):
    proj = os.path.abspath(proj)
    vo = next((os.path.join(proj, f) for f in sorted(os.listdir(proj))
               if re.match(r"(vo|voiceover|voice)\.(mp3|wav|m4a|aac|flac|aiff?)$", f, re.I)), None)
    return dict(dir=proj, scene=os.path.join(proj, "scene.json"), words=os.path.join(proj, "words.json"),
                timing=os.path.join(proj, "timing.json"), script=os.path.join(proj, "script.txt"), vo=vo,
                out=os.path.join(proj, "out"), assets=os.path.join(proj, "assets"))

def die(msg):
    print("ERROR:", msg, file=sys.stderr); sys.exit(1)


# ---------- safe parallelism (containers often report the host's cores, not the task's) ----------
def usable_cpus():
    """CPUs this process may really use: affinity mask and cgroup CPU quota, not the host's core count."""
    n = os.cpu_count() or 2
    try: n = min(n, len(os.sched_getaffinity(0)))
    except Exception: pass
    for f in ("/sys/fs/cgroup/cpu.max",):                                   # cgroup v2: "<quota> <period>"
        try:
            q, p = open(f).read().split()[:2]
            if q != "max": n = min(n, max(1, int(int(q) / int(p))))
        except Exception: pass
    try:                                                                     # cgroup v1
        q = int(open("/sys/fs/cgroup/cpu/cpu.cfs_quota_us").read()); p = int(open("/sys/fs/cgroup/cpu/cpu.cfs_period_us").read())
        if q > 0: n = min(n, max(1, q // p))
    except Exception: pass
    return max(1, n)

def mem_available_gb():
    """Memory this process can use (cgroup limit or MemAvailable), or None if unknown."""
    vals = []
    for f in ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"):
        try:
            v = open(f).read().strip()
            if v != "max" and int(v) < 1 << 50:
                used = 0
                for u in ("/sys/fs/cgroup/memory.current", "/sys/fs/cgroup/memory/memory.usage_in_bytes"):
                    try: used = int(open(u).read()); break
                    except Exception: pass
                vals.append((int(v) - used) / 1e9)
        except Exception: pass
    try:
        for line in open("/proc/meminfo"):
            if line.startswith("MemAvailable:"): vals.append(int(line.split()[1]) / 1e6)
    except Exception: pass
    if not vals:
        try:  # macOS
            import subprocess as _sp
            vals.append(int(_sp.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True).stdout) / 1e9 * .5)
        except Exception: pass
    return min(vals) if vals else None

def safe_workers(per_worker_gb=1.6, cap=8):
    """Worker count that fits the real CPU and memory budget. WDOC_WORKERS overrides."""
    env = os.environ.get("WDOC_WORKERS")
    if env: return max(1, int(env))
    n = max(1, usable_cpus() - 1) if usable_cpus() > 2 else usable_cpus()
    m = mem_available_gb()
    if m is not None: n = min(n, max(1, int(m / per_worker_gb)))
    return max(1, min(n, cap))
