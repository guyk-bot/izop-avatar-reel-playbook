# Generation directions for a new presenter

Use this page and the [new-version assembly workflow](../REPRODUCE.md#b-make-your-own-version) for every new avatar. The files `01-base-master.json` and `02-transformation.json` document the original V2 requests for Guy's archived V8 Reel. Their reference IDs, duration and cue times are historical.

## 1. Generate the locked base first

Create one 16:9 talking master from the approved identity, ordinary room, original outfit, and voice. This clip is the exclusive source of the bottom panel and the dialogue in the completed split-screen. Approve its full duration before generating anything intended for the top.

Use only individual base-look photos and the approved voice recording. Keep upgraded outfits, improved lighting, the loft, mascot, before/after sheets, transformed video, and UI screenshots outside this request.

**Reusable direction** (substitute the actual identity details and reference tags supported in the live quote):

```text
Create one photorealistic full-frame 16:9 presenter performance. One person, one continuous camera view. Use [identity reference] for exact facial proportions, eyes, teeth, hair and body. Match [base framing still]: [original shirt], [ordinary room], original simple lighting, seated chest-up framing. Keep this exact wardrobe, room and lighting from the first through the last frame, including every answer and the final CTA. Maintain eye contact with the lens. Natural head and hand movement, conversational confidence and clear question-and-answer emphasis; use the approved voice guide and normal pacing. Speak the supplied dialogue once. Single clean talking shot with isolated dialogue, no scene changes, split screen, transformation, captions, graphics or music.
```

Pass the script as the separate dialogue field. Set the supported Muse Video 2 Avatar workflow and the current approved recording input. Resolve the actual model, avatar and reference IDs in the current workspace. The new master duration follows its own approved delivery.

Check the base outfit, room and identity at every answer word, throughout the tutorial and at the CTA. If Muse introduces an unauthorized wardrobe or location change, reject that master before spending on the transformed footage.

## 2. Map the actual spoken answers

Transcribe the **accepted master** with word-level timings. Listen and check the frames at each answer. Save the actual first audible frame of each phrase in [the assembly plan template](../render/new-take-plan.template.json). At 24 fps, the first frame at the word onset is the editorial cut point. Mark the two occurrences of “Fixed” separately. If the presenter says “Done” rather than “Upgraded”, use their actual outfit answer.

| Spoken cue | Top panel look from that frame until the next cue | Bottom panel |
| --- | --- | --- |
| Start | Same original base master | Original master |
| First answer to “No charisma?” | Improved expression/tidier version of the base setup, still the original shirt and ordinary light | Original master |
| Answer to “Boring outfit?” | First appearance of the new outfit, retaining the preceding room and lighting | Original master |
| Answer to “No studio lighting?” | First appearance of cinematic lighting, retaining the upgraded outfit and location | Original master |
| Answer to “Need a better set?” | First appearance of the new location; optional original mascot enters only after this cue | Original master |
| “Here's how” / walkthrough entrance | Cinematic laptop transition followed by actual iZop Studio inserts | Original master |
| CTA begins | Return to the final upgraded look, optional mascot farewell | Original master |

The values for Guy's old 24-second take are useful for examining the accepted example. They cannot be submitted as the timing of a new voice, avatar or hook.

## 3. Generate separate fixed-look top clips

Use only the appropriate piece of the approved **single-presenter** master as the video input for each restyle. Make one deliberately fixed look per clip. Never give Muse a split-screen export to restyle. The editor places the top clip above the base master and decides the exact answer-frame cut.

For each cue, extract the corresponding continuous source interval from the accepted base master. Include enough leading and trailing frames to satisfy the live model's minimum duration and provide editing handles. Use the base performance to preserve speech and gestures. Attach only the identity reference and the one approved cumulative look for this interval. Avoid a storyboard containing future looks in any individual request.

**Reusable direction per clip** (fill in the actual single look, source segment and reference tags):

```text
One photorealistic full-frame 16:9 shot of the same single presenter as [source video reference]. Keep the same performance timing, mouth shapes, teeth, facial proportions, hair, eye color, gaze, hand movements and body proportions throughout. Use [identity reference] for the face. Use [approved look reference] for [exact wardrobe, room, lighting, camera framing]. This one look already exists on the very first frame and remains consistent through the last frame. Preserve the source dialogue rhythm and gesture timing. Deliver clean footage for an edit with a single camera view, no collage, split-screen, before/after reveal, transition, captions or music.
```

For the first improvement, explicitly specify the ORIGINAL shirt. For the wardrobe clip, explicitly specify the NEW outfit and the preceding room and lighting. Lighting and loft clips retain the earlier outfit. The mascot, if requested, is its own action within the final location after the set answer. Do not put the upgraded shirt in the base or charisma references. Do not ask a model for four sequential transformations at exact times in one generation.

Save the outputs separately for the top track. Use the actual source interval, fresh quoted duration and current reference slots from iZop. Check that the first and last frames of each output already show only the intended look. If a generated clip starts or ends with a different look, choose a verified clean span or repair only that clip. If its lips, words or gesture timing drift, conform that top clip to the master or regenerate it. Use the original master audio. A model-generated transition cannot establish the timing of an editorial reveal.

The laptop orbit and real Studio inserts are separate top-track assets. Keep the same final look into the laptop orbit. The CTA is a restyle of the exact final spoken source segment.

## 4. Assemble in the editor

Use the [new-take split-screen assembler](../render/README.md#new-presenter-assembly) or reproduce its track layout and cuts in an editor. The lower track always points to the same base master, every frame and every word. Only the top track switches takes. The approved master supplies the only speech audio. Captions, SFX and Studio actions are placed at the verified spoken frames. The old V8 renderer reproduces Guy's existing edit and is not a parameterized template for new performances.

Verify frames one before, at, and one after every cue before adding effects, and repeat after final export.
