#!/usr/bin/env bash
# ==========================================================================
# Viral Documentary Style - AI With Shane :: one-shot installer
#
# Installs everything the skill needs inside this repo/sandbox:
#   1. Python deps (numpy, scipy, opencv, pillow, pydub, geopandas, imageio-ffmpeg)
#   2. A working `ffmpeg`/`ffprobe` (no root here: uses the static binary that
#      ships inside the imageio-ffmpeg wheel)
#   3. Inter fonts (Black Italic / Bold / ExtraBold ...) used by map_engine.py
#   4. Natural Earth lowres country polygons (bundled in geopandas 0.14.4)
#   5. Optional: pre-build/cache the 5400x2700 relief map master canvas
#
# Usage:  ./setup.sh            install + verify
#         ./setup.sh --build-map  install + verify + build relief cache (~1-2 min)
# ==========================================================================
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_DIR"

BUILD_MAP=0
[ "${1:-}" = "--build-map" ] && BUILD_MAP=1

green() { printf '\033[32m%s\033[0m\n' "$*"; }
step()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }

step "1/6  Python dependencies"
PIP_FLAGS=(--no-cache-dir --only-binary=:all:)
if pip3 install "${PIP_FLAGS[@]}" -r requirements.txt 2>/tmp/pip_err.log; then
    green "installed"
else
    # Debian marks the system Python as externally managed (PEP 668).
    pip3 install --break-system-packages "${PIP_FLAGS[@]}" -r requirements.txt
    green "installed (--break-system-packages)"
fi

step "2/6  ffmpeg / ffprobe shims"
chmod +x bin/ffmpeg bin/ffprobe
export PATH="$REPO_DIR/bin:$PATH"
"$REPO_DIR/bin/ffmpeg" -hide_banner -version | head -1
PROBE_TMP="$(mktemp -d)/probe.wav"
"$REPO_DIR/bin/ffmpeg" -hide_banner -loglevel error -y -f lavfi \
    -i "sine=frequency=440:duration=1" "$PROBE_TMP"
echo "ffprobe duration check: $("$REPO_DIR/bin/ffprobe" -v error -show_entries format=duration \
    -of default=nw=1:nk=1 "$PROBE_TMP")s"
green "bin/ffmpeg + bin/ffprobe ready"

step "3/6  Inter fonts"
NEEDED=(Inter-BlackItalic.otf Inter-Bold.otf Inter-ExtraBold.otf Inter-Black.otf Inter-SemiBold.otf)
MISSING=0
for f in "${NEEDED[@]}"; do [ -f "fonts/$f" ] || MISSING=1; done
if [ "$MISSING" = "1" ]; then
    TMP="$(mktemp -d)"
    curl -sSL -o "$TMP/inter.tar.gz" "https://codeload.github.com/rsms/inter/tar.gz/refs/tags/v3.19"
    tar xzf "$TMP/inter.tar.gz" -C "$TMP"
    mkdir -p fonts
    find "$TMP"/inter-3.19/docs/font-files -name 'Inter-*.otf' -exec cp {} fonts/ \;
    rm -rf "$TMP"
    green "downloaded Inter v3.19 static OTFs"
else
    green "already present ($(ls fonts | wc -l) files)"
fi

step "4/6  Natural Earth polygons"
python3 - <<'PY'
import warnings; warnings.filterwarnings("ignore")
import geopandas as gpd
path = gpd.datasets.get_path("naturalearth_lowres")
g = gpd.read_file(path)
print(f"naturalearth_lowres -> {len(g)} countries  ({path})")
PY

step "5/6  Import check"
python3 - <<'PY'
import sys
sys.path.insert(0, "skills/viral-documentary-style-ai-with-shane/scripts")
import numpy, scipy, cv2, PIL, pydub, geopandas
import map_engine, audio_engine
print("numpy", numpy.__version__, "| scipy", scipy.__version__, "| cv2", cv2.__version__)
print("pillow", PIL.__version__, "| geopandas", geopandas.__version__)
print("map_engine canvas:", map_engine.MW, "x", map_engine.MH, "->", map_engine.W, "x", map_engine.H,
      "@", map_engine.FPS, "fps")
print("fonts:", map_engine.FONT_EXTRA_BOLD)
assert map_engine.FONT_EXTRA_BOLD.endswith(".otf")
PY

step "6/6  Relief map cache"
if [ "$BUILD_MAP" = "1" ]; then
    python3 tools/build_map_cache.py
else
    echo "skipped (pass --build-map, or the first render will build it automatically)"
fi

cat > env.sh <<'EOF'
# source me:  source env.sh
export PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/bin:$PATH"
export DOC_FONT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/fonts"
EOF
green "
ALL SET.  Run:  source env.sh   then use tools/ commands, or ask the agent to render."
