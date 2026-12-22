# Renderer

## Rebuild Guy’s archived V8

Run `rebuild.py` (see [REPRODUCE](../REPRODUCE.md)). This command reproduces the old take using fixed historical timing. For new performances use the assembly below. Import chain:

`rebuild.py` (V8 typing and sound) → `render_reel_v7.py` (captions, Generate bounce) → `render_reel_v5.py` (cursor and UI walkthrough) → `render_reel_v4.py` (clean Studio screens) → `render_reel_v3.py` (green-screen orbit) → `render_reel_v2.py` (layout, timing, caption table).

`paths.py` lists inputs, `verify.py` checks the package, `replace_thumbnails.py` swaps the three attachment thumbnails.

Changes from the production scripts: relative paths; old export functions removed; V2 and V3 raw captures (never visible in V8, and containing generation history) replaced by the cleaned inserts; and every frame is rendered from sources where production V8 reused V7's frames outside 17.20–19.08 s. V6 is not in the chain. The script that built the V4 inserts from raw captures is left out with those captures.

## New presenter assembly

Approve and lock the full-frame base master and transcribe the actual voice. Copy `new-take-plan.template.json` into the root of the new episode as `new-take-plan.json`. Fill real relative asset paths, the accepted master SHA-256, the total output frame count at 24 fps, measured answer frames, and source-in frame offsets for each conformed top clip. Paths are relative to the plan. Place actual conformed top footage in each slot. The template must be completed.

From the repo root after dependencies are installed:

```powershell
python episodes/002-muse-creator-transformation/render/assemble_split_screen.py --plan episodes/NNN-new-avatar/new-take-plan.json --check
python episodes/002-muse-creator-transformation/render/assemble_split_screen.py --plan episodes/NNN-new-avatar/new-take-plan.json --output episodes/NNN-new-avatar/video/locked-split.mp4
```

The check validates the base hash, ordered cue frames and top clip coverage. Assembly always places the master on the bottom, cuts only the upper track on the measured cues, and maps speech exclusively from the base. It makes a 1080 × 1350, 24 fps clean split. It does not generate AI media, add captions, or correct drifting lip sync. Conform each upper clip to the master speech before assembly. The old V8 rebuild does not serve as a renderer for new speech or avatar.

## New presenter audio

Initialize the audio timing form in the new episode:

```powershell
python episodes/002-muse-creator-transformation/render/retime_audio.py --plan episodes/NNN-new-avatar/new-take-plan.json --cues episodes/NNN-new-avatar/audio/new-cue-times.json --init
```

It creates a new form using the **exact** archived music and effect identities. Fill the remaining actual final-timeline seconds for each action. The four answer accent timings are set from the new cue frames; for each other cue measure the actual scene/cursor/mascot action. Set an omission reason only for an explicitly removed action, never an unavailable file or substituted sound. Verify/produce the audio:

```powershell
python episodes/002-muse-creator-transformation/render/retime_audio.py --plan episodes/NNN-new-avatar/new-take-plan.json --cues episodes/NNN-new-avatar/audio/new-cue-times.json --check
python episodes/002-muse-creator-transformation/render/retime_audio.py --plan episodes/NNN-new-avatar/new-take-plan.json --cues episodes/NNN-new-avatar/audio/new-cue-times.json --output episodes/NNN-new-avatar/audio/final-mix.wav
```

The mixer reads the locked master dialogue, exact original local audio assets/offsets, playback speeds and starting levels. It saves `final-mix.wav` and a resolved `final-mix-cues.json` with exact paths and new times. After captions and UI are complete, use that mix as the only audio track. In the editor, mute every other clip and import the mixed WAV. A local alternative preserves the edited picture without re-encoding it:

```powershell
$reelFfmpeg = python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"
& $reelFfmpeg -n -i episodes/NNN-new-avatar/video/picture-with-captions.mp4 -i episodes/NNN-new-avatar/audio/final-mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -movflags +faststart episodes/NNN-new-avatar/video/final-reel.mp4
```

Inspect the final waveform and listen; maintain the exact files and sufficient outro duration for the last effect. Confirm the picture and mix durations match. The archived final mix contains Guy's voice; use the new mix for a new avatar.
