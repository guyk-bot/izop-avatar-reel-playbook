# Reproduce on another computer

## A. Rebuild the delivered Reel (free, offline after install)

Needs Windows, Python 3.12, and these system fonts: `segoeui.ttf`, `segoeuib.ttf`, `BOD_BI.TTF` (Bodoni MT Bold Italic) and `AGENCYB.TTF` (Agency FB Bold). The last two usually arrive with Microsoft Office. They are not redistributable, so they are not in the repo. Without them the renderer warns and substitutes Lato. On another OS set `REEL_FONT_DIR` to a folder holding those files.

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r episodes/002-muse-creator-transformation/render/requirements.txt
.venv\Scripts\python.exe episodes/002-muse-creator-transformation/render/verify.py
.venv\Scripts\python.exe episodes/002-muse-creator-transformation/render/rebuild.py
```

Output goes to `.build/episode-002/`: `rebuilt-final.mp4`, `final-mix.wav` and `sound-cues.json`.

Test on the production computer when packaged: the rebuilt `final-mix.wav` matched the shipped mix sample for sample, the cue sheet matched, and all 507 frames scored at least 39.4 dB PSNR against the final MP4. The MP4 bytes differ because V8 re-encoded V7 frames, while the rebuild renders every frame from sources. It was not tested on a second computer.

## B. Make your own version

1. **Collect** your avatar or saved avatar name, identity photos (neutral, smile with teeth, three-quarter), your own voice recording or approved voice guide, the first two seconds of your hook, and the CTA if it changes.
2. **Stills** (16:9): base framing, tidy room, new outfit, lighting, new location, and the optional mascot poses. Use [the stills](references/stills/) as composition examples only. Make separate [outfit-only](references/outfit-only.png) and [location-only](references/location-only.png) images with [the recorded prompts](prompts/README.md). Approve stills before any video render.
3. **Quote, then generate the master** (24 s, 720p, 16:9) from [01-base-master](prompts/01-base-master.json) with your identity images and voice. Check the words, teeth, eyes and hands.
4. **Cut the 11 s source** for the restyle: the opening transformation lines plus the CTA from your master. See [the example](video/source/performance-reference-intro-cta.mp4). The exact cut points used for that file were not recorded; transcribe your master and cut at sentence boundaries.
5. **Quote, then restyle** with [02-transformation](prompts/02-transformation.json). Compare mouth movement phrase by phrase.
6. **Quote, then generate the laptop orbit** (4 s) with [03-laptop-orbit](prompts/03-laptop-orbit.json). Keep the display solid green.
7. **Capture your own Studio screens** in the six states under [studio-ui](references/studio-ui/), or swap the three thumbnails in the included ones with `render/replace_thumbnails.py`. Included screens show the original account's avatar in the header, so recapture for anything you publish. Remove history, sidebars and other private data.
8. **Copy this whole folder** to `episodes/NNN-your-name/` and replace the files named in [render/paths.py](render/paths.py). Keep filenames, frame rate (24) and durations.
9. **Retime to your voice.** These values are hard-coded to the original take:

| What | Where |
| --- | --- |
| Removed pause (`CUT_A`, `CUT_B`, `END`, in frames) and `CAPTIONS` | `render/render_reel_v2.py` |
| Bottom-panel face crop (`lower`) | `render/render_reel_v2.py`, plus the 20.4–20.5 s patch in `render_reel_v7.py` |
| Upper retiming and orbit speed ramp | `top` in `render_reel_v2.py` and `render_reel_v3.py` |
| Cursor path, zooms, upload times | `render/render_reel_v5.py` |
| Generate press | `render/render_reel_v7.py` |
| Typed prompt, typing times, music offset, every sound cue | `render/rebuild.py` |

Times in code are **source** times on the master. After the removed pause, final time = source time − 2.125 s. `rebuild.py` regenerates the cue sheet in `.build/episode-002/`; `captions/` files are exports and do not drive the render. `replace_thumbnails.py` does not change the MacBook orbit's screen, which uses `studio-clean-start.png`.

10. **Check** with [QA](qa/README.md), then hand off one playable master plus the editable assets. Publishing needs a separate instruction: see [publishing](publishing/README.md).
