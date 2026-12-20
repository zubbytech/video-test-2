#!/usr/bin/env bash
# Sandbox setup for the WAYNE Documentary skill (this Arena/Linux sandbox).
# Creates a venv outside the repo (~/.wayne-doc/venv) so nothing heavy is committed.
# On your own computer you can instead install ffmpeg normally and use any Python
# with numpy / opencv-python-headless / pillow.
set -euo pipefail

VENV="$HOME/.wayne-doc/venv"
BIN="$HOME/.wayne-doc/bin"
mkdir -p "$BIN"

[ -d "$VENV" ] || python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q numpy pillow opencv-python-headless imageio-ffmpeg
# Word-level timing (faster-whisper). Per SKILL.md: skip PyAV (often fails to
# build; the skill decodes audio with ffmpeg and stubs `av` when missing).
"$VENV/bin/pip" install -q --no-deps faster-whisper ctranslate2 tokenizers huggingface_hub tqdm \
  || "$VENV/bin/pip" install -q faster-whisper
# huggingface_hub's own deps (httpx2/filelock/...), missed by --no-deps above;
# without them WhisperModel() fails at import with "No module named 'httpx2'".
"$VENV/bin/pip" install -q huggingface_hub
# NOTE: the small.en model weights download from huggingface.co on first use.
# Sandboxes that block that host fall back to silence-based timing automatically.

FFMPEG_EXE="$("$VENV/bin/python" -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')"
ln -sf "$FFMPEG_EXE" "$BIN/ffmpeg"

# Minimal ffprobe shim: the skill only ever asks ffprobe for a file's duration,
# and imageio-ffmpeg ships ffmpeg but not ffprobe. This parses `ffmpeg -i`.
cat > "$BIN/ffprobe" <<PYEOF
#!$VENV/bin/python
import subprocess, sys, re, imageio_ffmpeg
r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-i", sys.argv[-1]], capture_output=True, text=True)
m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", r.stderr)
if not m:
    print("0"); sys.exit(1)
print(int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3)))
PYEOF
chmod +x "$BIN/ffprobe"

echo "Setup done. Run each command with the venv Python and this PATH prefix:"
echo "  export PATH=\"\$HOME/.wayne-doc/bin:\$PATH\""
echo "  PY=~/.wayne-doc/venv/bin/python"
echo "  \$PY wayne-documentary/scripts/wdoc.py doctor"
