"""Synthesized sound bed with AUTO cues from scene.json (no downloads, no manual cue sheet).

  python sound.py <project>            -> out/bed.wav (+ out/cues.json for inspection)

Auto cues: card reveals -> whoosh, tags -> typewriter clicks, circles/underlines -> marker scratch,
strings/routes -> soft zip, stamps -> riser + thud, flashes -> impact, year/chapter/end overlays ->
swell + low hit, vintage inserts -> projector clatter + hiss (board SFX ducked), sky inserts -> hum.
Extra manual cues: scene.json "sfx": {"whoosh":[t..], "thud":[t..], "impact":[t..], "riser":[t..]}.
Music: scene.json "music": {"mood": "dark" | "tense" | "mystery" | "wonder", "level": 1.0}.
"""
import json, os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import project_paths
import vintage

SR = 48000
MOODS = {  # drone partials (Hz, amp) + pulse
    "dark":    ([(55, 1), (65.4, .6), (82.4, .5), (110, .35), (130.8, .2)], 48, 1.25),
    "tense":   ([(49, 1), (51.9, .5), (98, .4), (146.8, .25), (196, .12)], 44, .9),
    "mystery": ([(58.3, 1), (69.3, .55), (87.3, .45), (116.5, .3), (174.6, .18)], 52, 1.6),
    "wonder":  ([(65.4, 1), (98, .6), (130.8, .45), (164.8, .3), (196, .2)], 0, 0),
}

def auto_cues(S):
    sc = S.sc; c = dict(whoosh=[], type=[], thud=[], impact=[], scratch=[], zip=[], riser=[], swell=[], film=[], hum=[])
    first = min((cd["t0"] for cd in S.cards.values()), default=0)
    for cd in S.cards.values():
        if cd["t0"] > first + .05: c["whoosh"].append(cd["t0"] - .08)
    for b in sc.get("camera", []):
        if b.get("t") is not None and b.get("overview"): c["whoosh"].append(b["t"])
    for tg in sc.get("tags", []):
        if tg.get("t") is not None: c["type"].append([tg["t"], len(tg["text"])])
    for k in ("circles", "underlines", "highlights"):
        for e in sc.get(k, []):
            if e.get("t") is not None: c["scratch"].append([e["t"], e.get("dur", .45)])
    for k in ("strings", "routes"):
        for e in sc.get(k, []):
            if e.get("t") is not None: c["zip"].append(e["t"])
    for s in S.stamps: c["riser"].append(s["t0"]); c["thud"].append(s["t0"])
    for h in sc.get("hits", []):
        if h.get("t") is not None: c["impact" if h.get("type") == "flash" else "thud"].append(h["t"])
    for o in sc.get("overlays", []):
        if o.get("t0") is not None and o["type"] in ("year", "chapter", "end", "thesis", "counter"):
            c["swell"].append(o["t0"]); c["thud"].append(o["t0"] + (.0 if o["type"] != "thesis" else 2.5))
    for i in S.inserts:
        if i.get("t0") is not None:
            c["film"].append([i["t0"], i["t1"]])
            if i.get("scene", {}).get("kind") == "sky": c["hum"].append([i["t0"], i["t1"]])
            ft = vintage.flash_time(i)
            if ft < i["t1"]: c["impact"].append(ft)
    for k, v in sc.get("sfx", {}).items(): c.setdefault(k, []).extend(v)
    return c

def synth(D, c, mood="dark", level=1.0, seed=3):
    rng = np.random.default_rng(seed); n = int(SR * D); t = np.arange(n) / SR
    parts, pf, pp = MOODS.get(mood, MOODS["dark"])
    pad = sum(a * np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * .07 * t) * 2) for f, a in parts)
    pad *= (.5 + .5 * np.sin(2 * np.pi * t / 23) ** 2) * np.clip(t / 3, 0, 1) * np.clip((D - t) / 2.5, 0, 1)
    for p in c["swell"] + c["riser"] + c["impact"]: pad *= 1 + .5 * np.exp(-((t - p) / 4) ** 2)
    x = pad / (np.abs(pad).max() + 1e-9) * .16 * level
    if pf:
        for b in np.arange(min(15, D * .2), D - 2, pp):
            i = int(b * SR); L = min(int(.25 * SR), n - i); x[i:i + L] += .07 * level * np.sin(2 * np.pi * pf * np.arange(L) / SR) * np.exp(-np.arange(L) / SR * 18)
    def add(s, at, g):
        i = int(max(0, at) * SR); e = min(n, i + len(s))
        if e > i: x[i:e] += g * s[:e - i]
    def noise_sweep(d, lo=.02, hi=.25):
        L = int(d * SR); r = rng.normal(0, 1, L); env = np.sin(np.linspace(0, np.pi, L)) ** 2; y = np.zeros(L); a = 0
        k = lo + hi * env
        for i in range(L): a += k[i] * (r[i] - a); y[i] = a
        return y * env / (np.abs(y).max() + 1e-9)
    tt = np.arange(int(1.2 * SR)) / SR
    W = noise_sweep(.6); Z = noise_sweep(.35, .05, .5)
    thud = np.sin(2 * np.pi * (70 * np.exp(-tt * 6) + 40) * tt) * np.exp(-tt * 7) + .3 * rng.normal(0, 1, len(tt)) * np.exp(-tt * 40)
    impact = rng.normal(0, 1, len(tt)) * np.exp(-tt * 9) + .8 * np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 4)
    rt = np.arange(int(1.2 * SR)) / SR; riser = rng.normal(0, 1, len(rt)) * (rt / 1.2) ** 3 * .6 + np.sin(2 * np.pi * (200 + 900 * (rt / 1.2) ** 2) * rt) * (rt / 1.2) ** 2 * .25
    st = np.arange(int(3 * SR)) / SR; swell = np.sin(2 * np.pi * 41.2 * st) * np.sin(np.pi * st / 3) ** 2 * .9
    click = lambda: rng.normal(0, 1, int(.03 * SR)) * np.exp(-np.arange(int(.03 * SR)) / SR * 250)
    for a in c["whoosh"]: add(W, a, .22)
    for a in c["zip"]: add(Z, a, .12)
    for s, k in c["type"]:
        for j in range(min(k, 60)): add(click(), s + j / 22, .1)
    for a in c["riser"]: add(riser, a - 1.2, .18)
    for a in c["thud"]: add(thud, a, .5)
    for a in c["impact"]: add(impact, a, .55)
    for a in c["swell"]: add(swell, a - .3, .25)
    for a, d in c["scratch"]:
        L = int(d * SR); add(rng.normal(0, 1, L) * .5 * (1 + np.sin(np.arange(L) / SR * 90)), a, .05)
    for a, b in c["film"]:
        i, j = int(a * SR), min(n, int(b * SR)); x[i:j] *= .5; L = j - i; seg = np.zeros(L)
        for k in range(int(L / SR * 24)):
            p = int(k * SR / 24); m = int(.012 * SR)
            if p + m < L: seg[p:p + m] += rng.normal(0, 1, m) * np.exp(-np.arange(m) / SR * 400)
        x[i:j] += seg * .06 + rng.normal(0, 1, L) * .02
    for a, b in c["hum"]:
        i, j = int(a * SR), min(n, int(b * SR)); u = np.arange(j - i) / SR
        x[i:j] += (np.sin(2 * np.pi * 61 * u) + .5 * np.sin(2 * np.pi * 122.4 * u)) * np.sin(np.pi * u / max(.1, u[-1])) * .06
    return np.clip(x, -1, 1)

def main():
    proj = sys.argv[1]; from board import Scene
    S = Scene(proj, .25); P = project_paths(proj); os.makedirs(P["out"], exist_ok=True)
    c = auto_cues(S); m = S.sc.get("music", {})
    x = synth(S.DUR, c, m.get("mood", "dark"), m.get("level", 1.0))
    json.dump(c, open(os.path.join(P["out"], "cues.json"), "w"), indent=0)
    out = os.path.join(P["out"], "bed.wav"); w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
    print(f"sound bed {S.DUR:.1f}s, {sum(len(v) for v in c.values())} cues -> {out}")

if __name__ == "__main__": main()
