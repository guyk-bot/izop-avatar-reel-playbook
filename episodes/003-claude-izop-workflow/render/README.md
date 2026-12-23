# Rebuild and retime

This folder includes the actual historical alignment, transcription, trimming, CTA replacement, Blender and compositing scripts, with paths made portable within the episode. Do the new work in its own project folder. Archived scripts that are specific to Guy can overwrite their archived intermediate output when executed, so use them in a working copy.

## Requirements

Python 3.10+ with the packages in requirements.txt, FFmpeg through imageio-ffmpeg, and local licensed fonts Gill Sans Ultra Bold Condensed / Franklin Gothic Demi Condensed. On Windows the production fonts are C:/Windows/Fonts/GILLUBCD.TTF and FRADMCN.TTF. If installed elsewhere set IZOP_DISPLAY_FONT and IZOP_BODY_FONT to absolute paths. Windows proprietary fonts are not redistributed; the OFL Lato fonts are included solely for the old UI-heavy renderer. The ready-made 3D sprites permit rendering without Blender. To rebuild geometry use Blender with Cycles or equivalent GPU/CPU support. The original used Cycles with OPTIX where available.

From this episode directory:

```powershell
python -m pip install -r render/requirements.txt
python render/render_3d_motion_reel.py --preview
```

The second command uses Guy's archived clean source to produce a still contact sheet. Running it without --preview rebuilds the archived 720p composite, mix and picture. The actual iZop-upscaled 1080p output already sits in video/final-reel.mp4.

## New avatar alignment and retiming

Create an independent new production folder. Generate and approve its own clean synced 24 fps speaking master with the production script. Verify the actual delivery with independent speech recognition and listening before alignment.

The model files are fetched/cached from the public Hugging Face Xenova/wav2vec2-base-960h repository on first use. The historical CTC script forced spelling variants CLOD and ISOB for brand pronunciation and ITO at one Guy-specific word index. The generic tool defaults to CLOD/ISOB and accepts a custom JSON map of phonetic spellings by normalized word or zero-based index. Inspect all uncertain words manually.

```powershell
python render/align_new_avatar.py --source "D:/new-creator/clean-master.mp4" --script "D:/new-creator/approved-script.txt" --output "D:/new-creator/alignment.json"
python render/retime_and_render.py --source "D:/new-creator/clean-master.mp4" --alignment "D:/new-creator/alignment.json" --output-dir "D:/new-creator/assembly" --preview
```

Review the generated preview.jpg, measured alignment and retimed-sound-cues.json. With the unchanged instructional body the helper maps archival word start/end anchors onto the new ones. It allows a different opening/CTA, uses the actual new words for the changed section, and automatically removes the old opening icons/SFX if the hook wording changes. Use --keep-hook-motion only if the approved new hook still describes Claude/Instagram and the new reveal timing is manually checked. The unchanged body uses the original custom typography and animations. For a substantially changed instructional body, adapt the renderer's phrase groups, feature markers and SFX anchors explicitly. Do not trick the helper into accepting unrelated text.

Retimed sounds retain original source clip, duration, source offset and gain. Check clicks, typing, 3D phase boundaries and CTA decay at real playback speed. If necessary move visual/sound anchors and give the outro an appropriate natural hold. The original audio is always the new clean dialogue. The helper requires a valid 24 fps clean master and non-overlapping measured word timings.

After preview review, rerun the second command without --preview to render picture.mp4, mix.wav, pre-upscale.mp4 and the new cue map. Confirm the final video before using the iZop Studio Video Upscaler at 1080p. The native upscale is a separate paid step. No upscaling is executed by this Python tool.

## Historical tools

- tighten_first_take.py — rejected attempt trim; no repair of missing words.
- verify_regenerated_takes.py — independent Whisper transcription and comparison.
- join_regenerated_takes.py — original silence detection, synchronized speed adjustment and concat. Adapt trim intervals to the new recording.
- replace_cta.py — historical exact splice, use only as example. The 791/24 cut is Guy-specific.
- align_captions_ctc.py / force_align_captions.py — original local model and sequence alignment.
- render_claude_reel.py — rejected feature-UI-heavy edit, historical source (redacted inbox input).
- build_motion_assets.py — original Blender sources for all 3D sprites.
- render_3d_motion_reel.py — final composition and exact historical mix implementation.
- align_new_avatar.py / retime_and_render.py — new portable helpers based on the final workflow.

A changed mouth movement or voice cannot be validated from captions alone. Compare the actual output to the approved script and viewing checks before any paid upscale or publishing.

## Verify a checkout

Run `python render/verify.py` from this episode to validate the SHA-256 manifest, exact audio source paths and final cue count. A pre-upscale build writes intermediate files, so do integrity verification before building or in an untouched checkout.
