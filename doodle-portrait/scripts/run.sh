#!/usr/bin/env bash
# opencv-contrib (pulled in by mediapipe) wants a screen; the headless build replaces it, so this also works on servers.
# Runs doodle.py with everything it needs. First run sets up a private Python environment; nothing is installed system-wide.
set -e
here="$(cd "$(dirname "$0")" && pwd)"; env="${DOODLE_ENV:-$HOME/.cache/doodle-portrait/venv}"; need="mediapipe opencv-python-headless pillow numpy imageio-ffmpeg"
export GLOG_minloglevel=3 TF_CPP_MIN_LOG_LEVEL=3 PYTHONWARNINGS=ignore
if [ ! -f "$env/.ready" ]; then
  echo "first run: setting up (about 250 MB, once)" >&2; mkdir -p "$(dirname "$env")"
  if command -v uv >/dev/null; then uv venv -q --allow-existing --python 3.12 "$env" && uv pip install -q -p "$env/bin/python" $need && { uv pip uninstall -q -p "$env/bin/python" opencv-contrib-python 2>/dev/null || true; } && uv pip install -q --reinstall-package opencv-python-headless -p "$env/bin/python" opencv-python-headless
  else python3 -m venv --system-site-packages "$env" && "$env/bin/pip" install -q $need && { "$env/bin/pip" uninstall -q -y opencv-contrib-python 2>/dev/null || true; } && "$env/bin/pip" install -q --force-reinstall --no-deps opencv-python-headless; fi && touch "$env/.ready" || { echo "SETUP FAILED: see references/troubleshooting.md" >&2; exit 3; }
fi
"$env/bin/python" "$here/doodle.py" "$@" 2> >(grep -v -E 'accelerator|environment.cc|compiled_model|XNNPACK|cpu_registry|face_landmarker_graph|inference_feedback|landmark_projection|^W0000|^I0000|^INFO|^$' >&2)
