# QA for a new Muse split-screen episode

Use the repository [general QA list](../../../qa/README.md) as well. The Muse example is 4:5 split-screen at 1080 × 1350, 24 fps.

## Before any top generation

- [ ] The accepted master is one continuous landscape performance with exclusively the original outfit, room and light across all words and frames.
- [ ] The words, face, teeth, eyes and voice match the intended presenter. Save the accepted master hash.
- [ ] Actual word onset frames were measured for the first Fixed, outfit answer, lighting Fixed, set answer, walkthrough and CTA. No archived timestamps were copied.
- [ ] Each top look is reviewed and includes only its intended cumulative outfit, room and lighting.

## Before captions and sound

- [ ] All transformed top clips are single-view and conformed to the same spoken words and mouth/gesture timing.
- [ ] The bottom always comes from the exact approved base master, with the original outfit, room and lighting throughout. No restyled footage or second dialogue source on the bottom.
- [ ] First answer: top improves charisma/tidy setup and retains original clothing.
- [ ] Outfit reveal: check the frame before, on, and after the actual answer word. Original shirt before, new outfit first visible on the answer and retained thereafter. Bottom still original.
- [ ] Lighting and set reveals: check before/on/after each actual answer. Preserve prior visual state until its change. Mascot action follows the set cue.
- [ ] The top enters the laptop/Studio walkthrough and returns for the CTA on the verified spoken cues. Bottom remains original.
- [ ] New assembly plan validates. Watch both panels throughout and check lip sync in every scene.

## Final export

- [ ] Every matching original cue asset is used at its new actual time. Preserve the original downloaded transformation accents, mouse clicks, typing, confirmations, music and farewell effect; no substitutions or default editor effects. Document an approved omission if its corresponding action was removed.
- [ ] Fixed, outfit, lighting and set accents hit the measured answer frames. Clicks/typing align to real actions. The final shimmer has a natural ending.
- [ ] Music and effects are underneath original master speech on phone speakers/headphones. Aim for -15.5 LUFS integrated and at or below -1.5 dBTP. One dialogue track.
- [ ] Mascot stays off the face; green-screen laptop is clean and tracks the display. Studio UI contains only the creator's authorized clean workspace.
- [ ] Captions say “iZop”, are readable on a phone, avoid faces, and follow actual speech. No model-burned graphics.
- [ ] 1080 × 1350, 24 fps, H.264/AAC, the actual new duration, one playable video. Recheck all answer frames and both tracks from the final export.
- [ ] CTA keyword matches the guide and captions. Audio usage rights confirmed for the publishing accounts. Separate publication approval.

## Archive check

`python render/verify.py` verifies the original V8 files and cue asset paths. Packaging verified its final MP4 hash, original mix and rebuild. It does not establish new-avatar timing, lip sync, outfit consistency or sound use. Complete the checks above on the actual new video.
