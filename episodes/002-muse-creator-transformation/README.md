# Episode 002 · Muse Video 2 Creator Transformation

[Final Reel](video/final-reel.mp4) · [Reproduce it](REPRODUCE.md) · [Prompts and settings](prompts/README.md) · [References](references/README.md) · [Audio](audio/README.md) · [Captions](captions/README.md) · [Renderer](render/README.md) · [QA](qa/README.md) · [Publishing](publishing/README.md) · [New-chat prompt](NEW_CHAT_PROMPT.md)

1080 × 1350 (4:5), 24 fps, 21.125 s, H.264/AAC. `video/final-reel.mp4` is a byte-for-byte copy of the published `iZop AI - Muse 2 - Creator Transformation v8.mp4`. Mix: -15.5 LUFS integrated, -1.5 dBTP, as recorded in the V8 production manifest.

The top half shows the transformation and the Studio walkthrough. The bottom half shows the base performance from the same take, with one dialogue track throughout.

## Before generating a new presenter

**Read [the new-presenter generation directions](prompts/NEW_AVATAR_GENERATION.md), [new-version workflow](REPRODUCE.md#b-make-your-own-version), and [mandatory sound reuse](audio/README.md#new-presenter-sound-effects) first.** Every new avatar needs its own approved base master, measured answer frames, separate fixed-look top clips and newly timed exact SFX. Base-panel wardrobe and timing are locked throughout.

## Archived timeline (Guy’s existing V8)

| Final time (s) | Top panel | Narration |
| --- | --- | --- |
| 0.00–1.24 | Base look | "No charisma?" / "Fixed." |
| 1.24–3.02 | Tidy room | "Boring outfit?" |
| 3.02–4.66 | Petrol jacket over ivory knit | "Upgraded." / "No studio lighting?" |
| 4.66–6.25 | Cinematic light | "Fixed." / "Need a better set?" |
| 6.25–7.60 | Loft, mascot lands | "Done." / "Here's how." |
| 7.60–9.48 | Camera orbit into the MacBook | "Open iZop Studio." |
| 9.48–15.08 | Model selection, three uploads | "Select Muse Video 2. Add your photo, outfit, and location." |
| 15.08–17.43 | Prompt typing, scroll | "Paste your script and hit…" |
| 17.43–18.13 | Generate press and bounce | "…generate." |
| 18.13–21.125 | Loft CTA, mascot waves | "Comment MUSE and I'll send you the full guide." |

Transformation times are historical requested cut points; the model determined the actual visual onsets. The numbers are not new-generation instructions. In V8 the new jacket becomes visible around 3.1 s while the bottom stays in the blue shirt. The new workflow places the reveal on the new recording’s measured answer frame.

## Rules for reuse

- **Use your own authorized avatar, photos, voice and hook.** Guy's face, voice and name in this folder are an internal example, as in Episode 001.
- This episode uses Muse Video 2, including a video-to-video restyle. The repository default is MAGI-2 with stills only, so get the operator's approval for this workflow before rendering.
- Old quotes, asset IDs and job IDs cannot be reused. Request a fresh quote.
- The typed Studio prompt in the Reel (`Use @1 face, @2 outfit, @3 room.`) and the on-screen "5 seconds / 43 Sparks" are a demonstration. The real generation settings are in [prompts](prompts/README.md).

## Known gaps

- The saved voice reference (`Guy Kogen - original voice, relaxed reference.wav`) was not found on the production computer and is **not included**. The included voice file is the dialogue Muse generated.
- The production record holds account asset IDs for the input images, not filenames. The mapping in the prompts README is inferred and marked as such.
- Prompts for the approved ChatGPT stills 01–08 and the approved storyboard were not recorded. Only the prompts that survive are included.
- The inputs to the first Muse Image 2 draft, rejected edits V1–V7 and third-party reference material are excluded.
- Music and effects licence coverage is unverified: no licence document came with the library. See [audio](audio/README.md).

Check file integrity with `python render/verify.py` from this folder.
