# claude-code-project

Generators and helper scripts for two kids YouTube Shorts channels: **Little Leo's Farm Friends** and **Bobo & Friends**.

## Layout
- `gen/` — video generators (Python, PIL, Kokoro TTS, ffmpeg)
  - `leo_ep.py` + `leo_eps.py` — Little Leo generator v2 and its episode list
  - `bobo_color.py`, `bobo_blue.py`, `bobo_vehicles.py` — Bobo Shorts
  - `lib.py` — shared drawing, text and TTS helpers
- `assets/` — fonts and character art
- `kidslive/` — script and instructions for the 24/7 YouTube live stream on a VPS (stream keys are typed in on the server, never stored here)
- `tasks/` — text notes for scheduled tasks
- `tools/` — small helpers

## Setup
```
pip install kokoro-onnx soundfile numpy pillow
mkdir -p tts out
curl -L -o tts/kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
curl -L -o tts/voices.bin  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
Emoji come from googlefonts/noto-emoji: `2D/png/512/emoji_u<code>.png` → `assets/e2/<code>.png` (3D emoji → `assets/e3/`).

## Render a Little Leo episode
```
cd gen
python3 -I leo_ep.py ../out/<file>.mp4 render ep33
```
