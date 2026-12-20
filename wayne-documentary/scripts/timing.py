"""Word-level timing for a voiceover -> <project>/words.json + timing.json.

  python timing.py <project> [--model small.en] [--fallback]

1. faster-whisper (word timestamps, best). Audio is decoded with ffmpeg, so the PyAV
   package is not needed (it is stubbed when missing; it fails to build on new Pythons).
2. Fallback: ffmpeg silencedetect + script.txt. Sentences are spread over the speech
   regions by syllable count and snapped to pause ends, then words are spread inside
   each sentence. Good enough for cueing, a little looser than Whisper.
If script.txt exists, Whisper words are aligned to the script so cue words match its spelling.
"""
import json, os, re, subprocess, sys, types, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import project_paths, die, norm

def duration(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", p], capture_output=True, text=True)
    return float(o.stdout.strip())

def decode16k(p):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)

def whisper_words(vo, model_name):
    try: import av  # noqa
    except ImportError: sys.modules["av"] = types.ModuleType("av")      # decode is done by ffmpeg instead
    from faster_whisper import WhisperModel
    m = WhisperModel(model_name, device="auto", compute_type="int8")
    segs, _ = m.transcribe(decode16k(vo), word_timestamps=True, vad_filter=False, beam_size=5, language="en" if model_name.endswith(".en") else None)
    out = []
    for s in segs:
        for w in s.words or []:
            if w.word.strip(): out.append(dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)))
    return out

def align_to_script(words, script):
    """Replace Whisper's spellings with the script's where the sequences match (keeps times)."""
    sw = script.split(); a = [norm(w["w"]) for w in words]; b = [norm(w) for w in sw]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): words[i1 + k]["w"] = sw[j1 + k]
    return words

def syl(w): return max(1, len(re.findall(r"[aeiouy]+", w.lower()))) + (3 if re.search(r"\d", w) else 0)

def fallback_words(vo, script, D):
    if not script.strip(): die("fallback timing needs script.txt (the exact narration text)")
    o = subprocess.run(["ffmpeg", "-i", vo, "-af", "silencedetect=n=-35dB:d=0.2", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", o)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", o)]
    speech, t = [], 0.0
    for a, b in zip(st, en):
        if a > t: speech.append((t, a))
        t = b
    if t < D: speech.append((t, D))
    tot = sum(b - a for a, b in speech) or D
    def at(frac):
        x = frac * tot
        for a, b in speech:
            if x <= b - a: return a + x
            x -= b - a
        return D
    sents = [s for s in re.split(r"(?<=[.!?])\s+", script.strip()) if s.strip()]
    W = [sum(syl(w) for w in s.split()) for s in sents]; T = sum(W); c = 0; starts = []
    for w in W:
        t = at(c / T); near = min(en + [0.0], key=lambda e: abs(e - t))
        starts.append(near if abs(near - t) < 1.2 else t); c += w
    starts.append(D); out = []
    for i, s in enumerate(sents):
        a, b = starts[i], max(starts[i] + .3, starts[i + 1] - .15); ws = s.split(); sy = [syl(w) for w in ws]; tot_s = sum(sy); acc = 0
        for w, k in zip(ws, sy):
            s0 = a + (b - a) * acc / tot_s; acc += k; out.append(dict(w=w, s=round(s0, 3), e=round(a + (b - a) * acc / tot_s, 3)))
    return out

def main():
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    P = project_paths(sys.argv[1]); a = sys.argv
    if not P["vo"]: die("put the voiceover in the project folder as vo.mp3 (or vo.wav)")
    D = duration(P["vo"]); script = open(P["script"]).read() if os.path.exists(P["script"]) else ""
    model = a[a.index("--model") + 1] if "--model" in a else os.environ.get("WDOC_WHISPER", "small.en")
    method = "fallback"
    if "--fallback" not in a:
        try:
            words = whisper_words(P["vo"], model); method = f"whisper:{model}"
            if script: words = align_to_script(words, script)
        except Exception as e:
            print(f"whisper unavailable ({type(e).__name__}: {e}); using silence-based fallback", file=sys.stderr)
            words = fallback_words(P["vo"], script, D)
    else: words = fallback_words(P["vo"], script, D)
    open(P["words"], "w").write("[\n" + ",\n".join(json.dumps(w) for w in words) + "\n]\n")
    gaps = [round(words[i + 1]["s"] - words[i]["e"], 2) for i in range(len(words) - 1)]
    wps = len(words) / max(1, D)
    json.dump(dict(duration=round(D, 3), method=method, words=len(words), wps=round(wps, 2),
                   long_pauses=[(round(words[i]["e"], 2), g) for i, g in enumerate(gaps) if g > 1.2]), open(P["timing"], "w"), indent=1)
    print(f"{len(words)} words, {D:.2f}s, {wps:.2f} words/s via {method} -> {P['words']}")
    if wps > 3.1: print("NOTE: fast read (>3.1 w/s). Holds will feel rushed; consider a slower voice setting.")

if __name__ == "__main__": main()
