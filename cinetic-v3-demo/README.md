# Cinetic Studio practical demo — FocusFlow
An original fictional product concept for Knowledge Ninja. It uses the official
Cinetic Studio `stage.py` renderer and easing helpers, with original vector-like
Pillow artwork. No third-party video or music is included.

## Reproduce
Python 3.10+, Git, FFmpeg (libx264 and ffprobe), NumPy and Pillow. Run in a new
project folder. Install these Python dependencies in an isolated virtual environment.

```sh
git clone https://github.com/Leonxlnx/cinetic.git upstream
git -C upstream checkout 3f7836b6b7b49f09c4b9768d8930b1ca8004164b
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install numpy pillow
python focusflow.py --accent mint --output focusflow-mint.mp4
python focusflow.py --accent coral --output focusflow-coral.mp4
python upstream/skills/cinetic-studio/scripts/review.py focusflow-mint.mp4 --fps 30 --size 1920x1080 --seconds 12 --silent --out proof-mint
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration focusflow-mint.mp4
```

The demo used Linux and its DejaVu font files. On Windows or macOS, install or
supply DejaVu Sans and update the FONTS path in the Python script. Cinetic is not
a video generation model: it is a skill and local tooling for a coding agent.

## Optional official skill/plugin installation
Choose one method. For the standalone skill:
```sh
npx skills add Leonxlnx/cinetic --skill cinetic-studio
```
For Codex CLI:
```sh
codex plugin marketplace add Leonxlnx/cinetic
codex plugin add cinetic@cinetic
```
For Claude Code, use the two slash commands documented in its official README:
```
/plugin marketplace add Leonxlnx/cinetic
/plugin install cinetic@cinetic
```

The upstream Cinetic repository is MIT-licensed; see its LICENSE and official docs:
https://github.com/Leonxlnx/cinetic

Tested with Python 3.12.16, FFmpeg 7.1.6. Both 12-second films rendered at
1920x1080, 30fps, and Cinetic review reported no technical errors.
