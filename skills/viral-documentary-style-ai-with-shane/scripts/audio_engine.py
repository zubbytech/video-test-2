"""Reusable Documentary Audio & Strictly Event-Matched SFX Engine (AI With Shane)."""
import os
import math
import numpy as np
from scipy.signal import butter, lfilter
from scipy.io import wavfile
from pydub import AudioSegment

SR = 44100


def detect_speech_pauses(mp3_path, min_pause_sec=0.28, rms_thresh=0.025):
    """Return (duration_sec, list of (start, end, length) silence windows)."""
    audio = AudioSegment.from_mp3(mp3_path).set_channels(1).set_frame_rate(16000)
    duration = len(audio) / 1000.0
    samples = np.array(audio.get_array_of_samples(), dtype=np.float32)
    samples /= (np.max(np.abs(samples)) + 1e-9)
    win = int(0.05 * 16000)
    rms = np.array([np.sqrt(np.mean(samples[i:i + win] ** 2)) for i in range(0, len(samples) - win, win)])
    is_silent = rms < rms_thresh
    pauses, start = [], None
    for i, s in enumerate(is_silent):
        if s and start is None:
            start = i * 0.05
        elif not s and start is not None:
            end = i * 0.05
            if end - start >= min_pause_sec:
                pauses.append((round(start, 2), round(end, 2), round(end - start, 2)))
            start = None
    return duration, pauses


def lp_filter(x, cutoff, order=3):
    b, a = butter(order, min(cutoff / (SR / 2), 0.98), btype="low")
    return lfilter(b, a, x)


def bp_filter(x, low, high, order=2):
    b, a = butter(order, [max(low / (SR / 2), 0.001), min(high / (SR / 2), 0.98)], btype="band")
    return lfilter(b, a, x)


def add_sfx(buf, sig, t_sec, gain=1.0, pan=0.0):
    i0 = int(t_sec * SR)
    if i0 >= len(buf) or i0 + len(sig) <= 0:
        return
    s0, d0 = max(0, -i0), max(0, i0)
    n = min(len(sig) - s0, len(buf) - d0)
    if n <= 0:
        return
    l_gain = gain * math.cos((pan + 1) * math.pi / 4)
    r_gain = gain * math.sin((pan + 1) * math.pi / 4)
    chunk = sig[s0:s0 + n]
    buf[d0:d0 + n, 0] += chunk * l_gain
    buf[d0:d0 + n, 1] += chunk * r_gain


def sfx_whoosh(dur=0.6, low=170, high=920):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    out = bp_filter(np.random.randn(n), low, high) * (np.sin(np.pi * (t / dur)) ** 1.8)
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_pop(freq=330, dur=0.08):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    phase = 2 * np.pi * np.cumsum(freq * np.exp(-t * 20) + 92) / SR
    out = np.sin(phase) * np.exp(-t * 42) * (1 - np.exp(-t * 400))
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_tick(freq=1850, dur=0.028):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    click = bp_filter(np.random.randn(n) * np.exp(-t * 160), freq * 0.7, freq * 1.5)
    tone = np.sin(2 * np.pi * freq * t) * np.exp(-t * 130) * 0.35
    out = click + tone
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_stamp_thud(dur=0.28):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    phase = 2 * np.pi * np.cumsum(120 * np.exp(-t * 18) + 38) / SR
    out = np.sin(phase) * np.exp(-t * 12) + lp_filter(np.random.randn(n), 620) * np.exp(-t * 48) * 0.65
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_lock_clunk(dur=0.20):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    metal = np.sin(2 * np.pi * 640 * t) * np.exp(-t * 30) + 0.65 * np.sin(2 * np.pi * 1210 * t) * np.exp(-t * 38)
    out = metal * 0.5 + np.sin(2 * np.pi * 105 * t) * np.exp(-t * 26) * 0.85
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_parchment(dur=0.38):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    out = bp_filter(np.random.randn(n), 1500, 4800) * (np.sin(np.pi * t / dur) ** 1.4)
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_cannon(dur=0.85):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    out = np.sin(2 * np.pi * (80 * np.exp(-t * 7) + 28) * t) * np.exp(-t * 4.8) + lp_filter(np.random.randn(n), 280) * np.exp(-t * 4.0)
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_sword_clash(dur=0.45):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    ring = (np.sin(2 * np.pi * 2450 * t) * np.exp(-t * 10)
            + 0.7 * np.sin(2 * np.pi * 3820 * t) * np.exp(-t * 14)
            + 0.4 * np.sin(2 * np.pi * 5180 * t) * np.exp(-t * 18))
    out = ring * 0.5 + bp_filter(np.random.randn(n), 1200, 5500) * np.exp(-t * 45) * 0.7
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_war_drum(dur=0.55):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    phase = 2 * np.pi * np.cumsum(95 * np.exp(-t * 10) + 42) / SR
    out = np.sin(phase) * np.exp(-t * 6.5) + lp_filter(np.random.randn(n), 240) * np.exp(-t * 14) * 0.45
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_fire_storm(dur=3.1):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    env = np.minimum(t / 0.35, 1.0) * np.minimum((dur - t) / 0.45, 1.0)
    wind = bp_filter(np.random.randn(n), 180, 620) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.6 * t))
    fire = bp_filter(np.random.randn(n), 1300, 4600) * (np.random.rand(n) > 0.93).astype(float)
    out = (wind * 0.6 + lp_filter(fire, 3200) * 1.4) * env
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_monsoon_thunder(dur=5.5):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    env = np.minimum(t / 0.45, 1.0) * np.minimum((dur - t) / 0.6, 1.0)
    rain = bp_filter(np.random.randn(n), 1100, 4800) * 0.45
    thunder = lp_filter(np.random.randn(n), 160) * np.exp(-((t - 1.6) ** 2) / 0.45) * 1.4
    out = (rain + thunder) * env
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_coins(dur=0.40):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    out = np.zeros(n)
    for offset, f0 in [(0.0, 2700), (0.08, 3250), (0.16, 3800)]:
        mask = t >= offset
        out[mask] += np.sin(2 * np.pi * f0 * (t[mask] - offset)) * np.exp(-(t[mask] - offset) * 20)
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_bell(dur=1.8, freq=220.0):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    out = (np.sin(2 * np.pi * freq * t) * np.exp(-t * 1.6)
           + 0.35 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.5)) * (1 - np.exp(-t * 45))
    return out / (np.max(np.abs(out)) + 1e-6)


def sfx_crowd(dur=4.2):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    env = np.minimum(t / 0.5, 1.0) * np.minimum((dur - t) / 0.7, 1.0)
    out = bp_filter(np.random.randn(n), 300, 1400) * env
    return out / (np.max(np.abs(out)) + 1e-6)


def build_orchestral_score(total_sec, key="dm"):
    """Clean minor-key orchestral strings + cello + sparse piano/harp (zero random clicks)."""
    n = int(total_sec * SR)
    stereo = np.zeros((n, 2), dtype=np.float32)
    chords = [
        (73.42, [146.83, 174.61, 220.00, 293.66]),
        (58.27, [116.54, 174.61, 233.08, 293.66]),
        (87.31, [174.61, 220.00, 261.63, 349.23]),
        (65.41, [130.81, 196.00, 261.63, 329.63]),
    ]
    chord_dur = 6.5
    pad_l, pad_r = np.zeros(n, dtype=np.float32), np.zeros(n, dtype=np.float32)
    for ci in range(int(math.ceil(total_sec / chord_dur))):
        i0 = int(ci * chord_dur * SR)
        i1 = int(min(total_sec, (ci + 1) * chord_dur + 0.8) * SR)
        if i1 <= i0:
            continue
        dt = np.linspace(0, (i1 - i0) / SR, i1 - i0, endpoint=False)
        env = np.minimum(dt / 0.9, 1.0) * np.minimum(((i1 - i0) / SR - dt) / 1.0, 1.0)
        bass_f, notes = chords[ci % len(chords)]
        bass = (np.sin(2 * np.pi * bass_f * (1.0 + 0.002 * np.sin(2 * np.pi * 4.0 * dt)) * dt) + 0.28 * np.sin(2 * np.pi * bass_f * 2 * dt)) * 0.45
        pad_l[i0:i1] += bass * env
        pad_r[i0:i1] += bass * env
        for k, nf in enumerate(notes):
            pad_l[i0:i1] += np.sin(2 * np.pi * nf * (1.0 - 0.0015 * (k % 2)) * dt) * 0.16 * env
            pad_r[i0:i1] += np.sin(2 * np.pi * nf * (1.0 + 0.0015 * (k % 2)) * dt) * 0.16 * env
    stereo[:, 0] += lp_filter(pad_l, 820)
    stereo[:, 1] += lp_filter(pad_r, 820)
    fi, fo = int(1.0 * SR), int(2.4 * SR)
    stereo[:fi] *= np.linspace(0, 1, fi)[:, None]
    stereo[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return stereo / (np.max(np.abs(stereo)) + 1e-6)


def mix_documentary_audio(mp3_path, out_wav, sfx_events, tail_sec=1.2):
    """Mix voiceover MP3 + ducked orchestral score + list of (time_sec, sig, gain, pan)."""
    vo_seg = AudioSegment.from_mp3(mp3_path).set_frame_rate(SR).set_channels(2)
    vo_raw = np.array(vo_seg.get_array_of_samples(), dtype=np.float32).reshape((-1, 2)) / 32768.0
    total_samples = len(vo_raw) + int(tail_sec * SR)
    total_sec = total_samples / SR
    vo = np.zeros((total_samples, 2), dtype=np.float32)
    vo[:len(vo_raw)] = vo_raw
    vo = vo / (np.max(np.abs(vo)) + 1e-6) * 0.85

    music = build_orchestral_score(total_sec)
    vo_env = np.clip(lp_filter(np.abs(vo[:, 0]) + np.abs(vo[:, 1]), 3.0) * 3.5, 0.0, 1.0)
    mix = vo + music * (0.20 - 0.085 * vo_env)[:, None]

    sfx = np.zeros((total_samples, 2), dtype=np.float32)
    for t_sec, sig, gain, pan in sfx_events:
        add_sfx(sfx, sig, t_sec, gain=gain, pan=pan)
    mix += sfx
    mix = np.tanh(mix * 0.96) / np.tanh(0.96)
    os.makedirs(os.path.dirname(out_wav), exist_ok=True)
    wavfile.write(out_wav, SR, (mix * 32767.0).astype(np.int16))
    return total_sec
