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

This is the authoritative procedure for a new avatar or new take. Section A reproduces Guy's archived V8 and uses the original hard-coded timestamps, crops and audio. Think of that edit as the visual example.

### 1. Prepare the base and cumulative looks

Collect the new presenter’s approved identity, voice, ordinary outfit, room and spoken hook. Prepare clean 16:9 base framing and the individual cumulative fixed-look references. Keep the original shirt in the first improved look. The new outfit starts in the wardrobe reference and persists through the later lighting/set looks. Use only a single intended look per generation. Follow [new avatar generation directions](prompts/NEW_AVATAR_GENERATION.md) and the current model catalog. Old asset IDs, Spark quotes and example timecodes are archival.

### 2. Generate and lock one base master

Create one continuous single-view talking clip with the original wardrobe, room, camera and lighting. Check every speech beat, including the ending. If the original look changes, repair the master first. Resolve unwanted pauses or duplicates and approve the continuous final base master before doing any top generation. Save its hash. This one file is the bottom panel and only dialogue source throughout the final Reel. The bottom may be cropped for framing but always reads the exact same master.

### 3. Measure actual new speech

Transcribe and listen at word level to the accepted master. Copy [new-take-plan.template.json](render/new-take-plan.template.json) to the new episode root as `new-take-plan.json`. Record the first audible frame at 24 fps for the first Fixed, outfit answer, lighting Fixed, set answer, walkthrough entrance and CTA. Use the actual new answer words, even if the outfit answer is changed to Done. Measure and fill the plan **before spending on top restyles**. The locked master is the new timeline. If its timing changes, remeasure.

### 4. Generate fixed-look top clips

Quote and generate each upper clip individually from the corresponding source interval of the accepted single-view master, including source handles for supported model lengths. Use the approved reference for that one cumulative look. Top begins with the same base master. First improvement keeps original shirt; wardrobe clip begins already in the new outfit; lighting clip retains the outfit; final set clip retains outfit and new lighting. Keep each clip in its assigned look from first frame through last. Conform the top clips to the actual words and gestures of the master. If a generated segment is wrong, repair that specific segment. The editor controls precisely when each appearance is revealed.

Generate the separate laptop orbit and CTA from their appropriate sources. Capture clean real Studio UI in the six states under [studio-ui](references/studio-ui/). Show outfit-only and empty-location attachments. Assemble this top-track walkthrough independently of the bottom.

### 5. Assemble from the locked timeline

Use [the new-take split-screen assembly](render/README.md#new-presenter-assembly) or the same track rules in the editor. Fill actual asset paths and aligned source-in frames. The bottom is the unmodified master footage and speech; only the upper clip changes at the measured cue frames. At the wardrobe answer, top has original shirt through the preceding frame, then the new outfit on the answer frame. The bottom stays in the original shirt at every frame. Check before/on/after all four reveal cues and all scene transitions, then watch the entire composite.

### 6. Retime captions, UI and exact sounds

Use the [caption style](captions/README.md) with the actual voice timings. Align Studio clicks, attachments, typing and Generate to the new words and visible actions. Use the [mandatory sound-effects workflow](audio/README.md#new-presenter-sound-effects) to retime all matching archived cues using the exact included music and effect files. Keep each recorded source offset, speed and excerpt and starting gain. Never default to the editor's unrelated effects. Use the single base voice with music and effects underneath. Final captions, UI and sound must align to the new cue map, not the archived V8 times.

### 7. Review and deliver

Run the [episode QA checklist](qa/README.md) for the new version, verify both panels at each actual answer, verify the exact retimed audio asset list and listen to the full export. Repair the specific failed segment before final delivery. Save the playable video, new cue maps, editable project and episode handoff. Publishing needs a separate instruction; see [publishing](publishing/README.md).
