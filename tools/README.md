# Local rebuild

The [archived final MP4](../episodes/001-solo-creator/video/final-reel.mp4) is the delivered master. The scripts rebuild the composite, captions, staged Codex sequence, glossy logos, and soundtrack from the included assets. They run locally and do not make paid AI calls or publish.

From the repository root with Python 3.12 or newer:

```sh
python -m venv .venv
# Activate the environment, or use .venv/Scripts/python.exe on Windows
python -m pip install -r tools/requirements.txt
python tools/rebuild_episode_001.py
```

The rebuild writes `.build/rebuilt-final.mp4`. The recipe uses Georgia Bold, Impact, and Segoe UI on Windows when installed, with local fallbacks elsewhere. Typography and encoder output may differ. The archived MP4 is the reference for the exact delivery. For new episodes use the [workflow](../workflow/README.md) and retime the graphics against the new voice. Use `python tools/verify_assets.py` to validate the archive.
