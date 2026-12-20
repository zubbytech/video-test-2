"""WAYNE Documentary Studio - one command line for the whole pipeline.

  python wdoc.py doctor                         check Python, ffmpeg, fonts, Whisper
  python wdoc.py new <project> [--theme map_board] [--format 16:9]
  python wdoc.py timing <project>               words.json from vo.mp3 (+ script.txt)
  python wdoc.py cue <project> "phrase"         when is a phrase spoken?  (every occurrence)
  python wdoc.py grid <image>                   numbered coordinate grid for reading map pixels
  python wdoc.py lint <project>                 validate scene.json before rendering
  python wdoc.py stills <project> [t1,t2,..]    QC stills + out/contact_sheet.jpg
  python wdoc.py preview <project>              half-res 15 fps draft  -> out/preview.mp4
  python wdoc.py render <project> [--workers N]  full render (safe worker count) -> out/board.mp4
  python wdoc.py sound <project>                synth bed with auto cues -> out/bed.wav
  python wdoc.py finish <project> [--music m.mp3] [--music-db -22]   mix, -14 LUFS -> out/final.mp4
  python wdoc.py qc <project>                   loudness / black / freeze / duration report
  python wdoc.py thumb <project> <t> "HEADLINE" [--accent-word WORD]   1280x720 JPG under 2 MB
  python wdoc.py all <project> [--workers N]    lint -> render -> sound -> finish -> qc
  python wdoc.py small <project> [--max-mb 25]  720p copy for chat downloads -> out/final_small.mp4
"""
import json, math, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import project_paths, die, load_json, THEMES, FORMATS, font_path, Cues

def sh(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, **kw)

def doctor():
    ok = True; print("WAYNE Documentary Studio - doctor")
    print(f"  python      {sys.version.split()[0]} ({sys.executable})")
    for mod in ("numpy", "cv2", "PIL"):
        try: __import__(mod); print(f"  {mod:<11} ok")
        except ImportError: ok = False; print(f"  {mod:<11} MISSING  -> pip install numpy opencv-python-headless pillow")
    for b in ("ffmpeg", "ffprobe"):
        p = shutil.which(b); print(f"  {b:<11} {p or 'MISSING'}"); ok &= bool(p)
    for k in ("mono", "serif", "sans", "hand"): print(f"  font {k:<6} {font_path(k) or 'default bitmap (install DejaVu/Liberation fonts)'}")
    try:
        import types
        try: import av  # noqa
        except ImportError: sys.modules["av"] = types.ModuleType("av")
        import faster_whisper  # noqa
        print("  whisper     faster-whisper ok (word timestamps)")
    except Exception:
        print("  whisper     not installed -> silence-based fallback timing (pip install faster-whisper --no-deps ctranslate2 tokenizers huggingface_hub)")
    from common import usable_cpus, mem_available_gb, safe_workers
    m = mem_available_gb()
    print(f"  cpu cores   {usable_cpus()} usable (system reports {os.cpu_count()})")
    print(f"  memory      {'%.1f GB available' % m if m else 'unknown'}")
    print(f"  render      {safe_workers()} workers (override: --workers N or WDOC_WORKERS)")
    print("READY" if ok else "NOT READY - fix the MISSING lines above"); return ok

def new(proj, theme="map_board", fmt="16:9"):
    if theme not in THEMES: die(f"theme must be one of {', '.join(THEMES)}")
    if fmt not in FORMATS: die(f"format must be one of {', '.join(FORMATS)}")
    os.makedirs(os.path.join(proj, "assets"), exist_ok=True); os.makedirs(os.path.join(proj, "out"), exist_ok=True)
    sp = os.path.join(proj, "scene.json")
    if not os.path.exists(sp):
        tpl = json.load(open(os.path.join(HERE, "..", "examples", "scene_template.json")))
        tpl["theme"], tpl["format"] = theme, fmt
        json.dump(tpl, open(sp, "w"), indent=2)
    print(f"project ready: {os.path.abspath(proj)}\n  put vo.mp3 + script.txt + assets/ images here, then edit scene.json")

def cue(proj, phrase):
    words = load_json(project_paths(proj)["words"], []) or die("run timing first")
    C = Cues(words); k = 1; found = False
    while True:
        h = C.find(phrase, k)
        if not h: break
        i, j = h; found = True
        ctx = " ".join(w["w"] for w in words[max(0, i - 4):j + 5])
        print(f"  #{k}  {words[i]['s']:7.2f}s - {words[j]['e']:7.2f}s   ...{ctx}...   -> \"@{phrase}{'#'+str(k) if k > 1 else ''}\""); k += 1
    if not found: print("  not found")

def grid(img):
    import cv2
    im = cv2.imread(img)
    if im is None: die(f"cannot read {img}")
    h, w = im.shape[:2]; step = 50 if max(w, h) <= 2000 else 100
    for x in range(0, w, step):
        cv2.line(im, (x, 0), (x, h), (0, 0, 255) if x % (step * 2) == 0 else (0, 160, 255), 1)
        if x % (step * 2) == 0: cv2.putText(im, str(x), (x + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, .4, (0, 0, 255), 1)
    for y in range(0, h, step):
        cv2.line(im, (0, y), (w, y), (0, 0, 255) if y % (step * 2) == 0 else (0, 160, 255), 1)
        if y % (step * 2) == 0: cv2.putText(im, str(y), (2, y - 2), cv2.FONT_HERSHEY_SIMPLEX, .4, (0, 0, 255), 1)
    out = os.path.splitext(img)[0] + "_grid.jpg"; cv2.imwrite(out, im); print("grid ->", out, f"({w}x{h} px; map coords are these pixel values)")

def lint(proj):
    from board import Scene
    S = Scene(proj, .25); issues = list(S.warn); sc = S.sc
    for cd in S.cards.values():
        if cd["t0"] > S.DUR: issues.append(f"card {cd['id']} appears after the end ({cd['t0']:.1f}s > {S.DUR:.1f}s)")
        x, y = cd["c"]
        if not (0 <= x <= S.WW and 0 <= y <= S.WH): issues.append(f"card {cd['id']} centre {cd['c']} is outside the world {S.WW}x{S.WH}")
    ids = list(S.cards.values())
    for i, a in enumerate(ids):           # heavy overlap between cards visible at the same time
        for b in ids[i + 1:]:
            ox = min(a["c"][0] + a["bw"] / 2, b["c"][0] + b["bw"] / 2) - max(a["c"][0] - a["bw"] / 2, b["c"][0] - b["bw"] / 2)
            oy = min(a["c"][1] + a["bh"] / 2, b["c"][1] + b["bh"] / 2) - max(a["c"][1] - a["bh"] / 2, b["c"][1] - b["bh"] / 2)
            if ox > 0 and oy > 0 and ox * oy > .35 * min(a["bw"] * a["bh"], b["bw"] * b["bh"]):
                issues.append(f"cards {a['id']} and {b['id']} overlap by {100 * ox * oy / min(a['bw'] * a['bh'], b['bw'] * b['bh']):.0f}% (intended collage?)")
    for k in ("tags", "circles", "strings", "underlines", "highlights", "routes", "stamps", "hits"):
        for e in sc.get(k, []):
            if e.get("t") is None: issues.append(f"{k}: entry has no resolvable time: {json.dumps(e)[:90]}")
            elif e["t"] > S.DUR: issues.append(f"{k}: time {e['t']:.1f}s is after the end")
    ins = sorted([i for i in S.inserts if i.get("t0") is not None], key=lambda i: i["t0"])
    for i in ins:
        if i.get("t1") is None or i["t1"] <= i["t0"]: issues.append(f"insert at {i['t0']}s needs t1 > t0")
        elif i["t1"] - i["t0"] < 4: issues.append(f"insert at {i['t0']:.1f}s is only {i['t1'] - i['t0']:.1f}s (aim for 6-12s)")
    beats = sorted(b["t"] for b in sc.get("camera", []) if b.get("t") is not None)
    for a, b in zip(beats, beats[1:]):
        if b - a < 1.0: issues.append(f"camera beats {a:.2f}s and {b:.2f}s are under 1s apart (whip-pan fatigue)")
    long_holds = [(a, b) for a, b in zip([0] + beats, beats + [S.DUR]) if b - a > 14]
    for a, b in long_holds: issues.append(f"camera holds {b - a:.0f}s from {a:.1f}s with no new beat (add a move, tag or mark)")
    print(f"lint: {len(S.cards)} cards, {len(sc.get('tags', []))} tags, {len(beats)} camera beats, {len(ins)} inserts, {S.DUR:.1f}s")
    for m in issues: print("  -", m)
    print("OK" if not issues else f"{len(issues)} issue(s)"); return not [m for m in issues if "overlap" not in m and "holds" not in m]

def finish(proj, music=None, music_db=-22):
    P = project_paths(proj); out = P["out"]
    vid = os.path.join(out, "board.mp4"); bed = os.path.join(out, "bed.wav")
    for p in (vid, bed): os.path.exists(p) or die(f"missing {p} (run render and sound first)")
    P["vo"] or die("no vo.mp3 in project")
    fin = os.path.join(out, "final.mp4")
    inputs = ["-i", vid, "-i", P["vo"], "-i", bed]; fc = "[1:a]aresample=48000,asplit=3[v1][v2][v3];[2:a]aformat=channel_layouts=mono[b];[b][v1]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[bd];"
    if music:
        inputs += ["-stream_loop", "-1", "-i", music]
        fc += f"[3:a]aresample=48000,volume={music_db}dB[m0];[m0][v3]sidechaincompress=threshold=0.04:ratio=8:attack=15:release=400[md];[bd][v2][md]amix=inputs=3:normalize=0:duration=first"
    else: fc += "[v3]anullsink;[bd][v2]amix=inputs=2:normalize=0:duration=first"
    fc += ",loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    r = sh(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-shortest",
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", fin])
    if r.returncode: die(r.stderr[-1500:])
    print("final ->", fin, f"({os.path.getsize(fin) / 1e6:.1f} MB)"); return fin

def qc(proj):
    P = project_paths(proj); fin = os.path.join(P["out"], "final.mp4"); os.path.exists(fin) or die("no out/final.mp4")
    rep = []
    dur = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", fin]).stdout)
    vo = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", P["vo"]]).stdout)
    rep.append(f"duration    {dur:.2f}s (voiceover {vo:.2f}s) {'OK' if abs(dur - vo) < .6 else 'MISMATCH'}")
    e = sh(["ffmpeg", "-i", fin, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", e); TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    if I: rep.append(f"loudness    {I[-1]} LUFS integrated, true peak {TP[-1] if TP else '?'} dBFS {'OK' if abs(float(I[-1]) + 14) < 1.5 else 'CHECK (target -14)'}")
    b = sh(["ffmpeg", "-i", fin, "-vf", "blackdetect=d=0.4:pix_th=0.06", "-an", "-f", "null", "-"]).stderr
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", b)
    blacks = [(float(a), float(c)) for a, c in blacks if float(a) > .6 and float(c) < dur - 1.2]
    rep.append(f"black       {'none' if not blacks else blacks} {'OK' if not blacks else 'CHECK'}")
    fz = sh(["ffmpeg", "-i", fin, "-vf", "freezedetect=n=0.002:d=4", "-an", "-f", "null", "-"]).stderr
    fr = re.findall(r"freeze_start: ([\d.]+)", fz)
    rep.append(f"freeze >4s  {'none' if not fr else fr} {'OK' if not fr else 'CHECK (camera may be static too long)'}")
    sz = os.path.getsize(fin) / 1e6; rep.append(f"file        {sz:.1f} MB")
    sheet = os.path.join(P["out"], "final_sheet.jpg")
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", fin, "-vf", f"fps={12 / max(1, dur)},scale=480:-2,tile=4x3", "-frames:v", "1", sheet])
    rep.append(f"sheet       {sheet}")
    txt = "\n".join(rep); open(os.path.join(P["out"], "qc.txt"), "w").write(txt + "\n"); print(txt)

def thumb(proj, t, headline, accent_word=None):
    """Programmatic fallback thumbnail from a board frame (use an image model for hero thumbnails)."""
    from board import Scene
    from PIL import Image, ImageDraw, ImageFilter
    from common import font
    S = Scene(proj, 1.0); im = Image.fromarray(S.frame(float(t), 0)).resize((1280, int(1280 * S.H / S.W)))
    if im.height != 720: im = im.crop((0, (im.height - 720) // 2, 1280, (im.height - 720) // 2 + 720)) if im.height > 720 else im.resize((1280, 720))
    im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), .25); d = ImageDraw.Draw(im)
    f = font("sans", 118); words = headline.upper().split(); acc = S.th["accent"]
    lines, cur = [], []
    for w in words:
        if f.getbbox(" ".join(cur + [w]))[2] > 1150 and cur: lines.append(cur); cur = [w]
        else: cur.append(w)
    lines.append(cur); y = 720 - 70 - len(lines) * 128
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for ln in lines:
        x = 60
        for w in ln:
            hot = accent_word and w.strip(",.!?") == accent_word.upper()
            if hot: gd.text((x, y), w, font=f, fill=acc + (255,))
            d.text((x, y), w, font=f, fill=acc if hot else (255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0))
            x += f.getbbox(w + " ")[2]
        y += 128
    im = Image.alpha_composite(im.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(18))).convert("RGB")
    d = ImageDraw.Draw(im)
    out = os.path.join(project_paths(proj)["out"], "thumbnail.jpg"); q = 92
    while True:
        im.save(out, quality=q)
        if os.path.getsize(out) < 1.9e6 or q < 60: break
        q -= 6
    print("thumbnail ->", out, f"({os.path.getsize(out) / 1e6:.2f} MB)")

def small(proj, max_mb=25):
    """Smaller copy of final.mp4 for chat workspaces that can't return big files."""
    P = project_paths(proj); src = os.path.join(P["out"], "final.mp4")
    os.path.exists(src) or die("no out/final.mp4 yet - run finish first")
    dur = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).stdout)
    kbps = max(400, int(max_mb * 8000 * 0.92 / dur) - 128)
    out = os.path.join(P["out"], "final_small.mp4")
    r = sh(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", "scale=-2:720", "-c:v", "libx264", "-preset", "veryfast",
            "-b:v", f"{kbps}k", "-maxrate", f"{kbps}k", "-bufsize", f"{2 * kbps}k", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out])
    if r.returncode: die(r.stderr[-400:])
    print(f"small copy -> {out} ({os.path.getsize(out) / 1e6:.1f} MB, 720p)")

def main():
    a = sys.argv
    if len(a) < 2: print(__doc__); return
    cmd = a[1]; arg = a[2] if len(a) > 2 else None
    def opt(k, d=None): return a[a.index(k) + 1] if k in a else d
    py = [sys.executable]
    if cmd == "doctor": sys.exit(0 if doctor() else 1)
    elif cmd == "new": new(arg, opt("--theme", "map_board"), opt("--format", "16:9"))
    elif cmd == "timing": subprocess.run(py + [os.path.join(HERE, "timing.py")] + a[2:], check=True)
    elif cmd == "cue": cue(arg, a[3])
    elif cmd == "grid": grid(arg)
    elif cmd == "lint": sys.exit(0 if lint(arg) else 1)
    elif cmd == "stills": subprocess.run(py + [os.path.join(HERE, "board.py"), "stills"] + a[2:], check=True)
    elif cmd == "preview": subprocess.run(py + [os.path.join(HERE, "board.py"), "render", arg, "--preview"], check=True)
    elif cmd == "render": subprocess.run(py + [os.path.join(HERE, "board.py"), "render"] + a[2:], check=True)
    elif cmd == "sound": subprocess.run(py + [os.path.join(HERE, "sound.py"), arg], check=True)
    elif cmd == "finish": finish(arg, opt("--music"), float(opt("--music-db", -22)))
    elif cmd == "qc": qc(arg)
    elif cmd == "thumb": thumb(arg, a[3], a[4], opt("--accent-word"))
    elif cmd == "small": small(arg, float(opt("--max-mb", 25)))
    elif cmd == "all":
        lint(arg)
        wk = ["--workers", opt("--workers")] if "--workers" in a else []
        print("== 1/4 render ==", flush=True); subprocess.run(py + [os.path.join(HERE, "board.py"), "render", arg] + wk, check=True)
        print("== 2/4 sound ==", flush=True); subprocess.run(py + [os.path.join(HERE, "sound.py"), arg], check=True)
        print("== 3/4 finish ==", flush=True); finish(arg, opt("--music"), float(opt("--music-db", -22)))
        print("== 4/4 qc ==", flush=True); qc(arg)
    else: print(__doc__)

if __name__ == "__main__": main()
