# Prompts and model settings

Exact historical provider requests, dialogue, quotes, input ID order, and result IDs are in [Generation request.json](Generation%20request.json), [Regeneration request.json](Regeneration%20request.json), and [CTA replacement request.json](CTA%20replacement%20request.json). The [working notes](Script%20and%20storyboard.md) also contain superseded early editing directions. The final script and REPRODUCE.md govern new versions.

| Stage | Model | Duration | Sparks | Outcome |
|---|---|---:|---:|---|
| Initial | HappyWan 480p image-to-video | 38 s | 204 | Rejected for incomplete speech/slow unfriendly delivery |
| A | Same model, workflow, approved voice | 23 s | 124 | Accepted |
| B | Same model, workflow, approved voice | 25 s | 134 | Body accepted, old CTA later removed |
| CTA | Same model, workflow, approved voice | 6 s | 33 | Accepted |
| Upscale v2 | iZop Video Upscaler 1080p | ~36 s | 20 | Superseded |
| Upscale v3 | iZop Video Upscaler 1080p | 36.125 s | 20 | Published output |
| Total | | | 535 | Final retained generations and upscale 311 |

The recorded model used Guy Kogen 1 (New Haircut), three image IDs (approved opening and two identity references), explicit audio ID, useAvatarAudio false, video IDs empty, separate dialogue. The first rejected attempt used Guy Kogen - original voice, relaxed reference.wav; the raw sample was not located. Revised generations used Fish Audio - Approved - Full MAGI-2 Reference.wav whose SHA-256 equals [the prior approved guide](../../001-solo-creator/audio/voice/approved-fish-audio-guide.wav). Use the new avatar's own recording. Historical audio/photo IDs and quote IDs are never reusable for a different creator. The provider prompt retained the dialogue, but cut off the long performance direction. Put important constraints first.

## New storyboard prompt

Photoreal close head-and-shoulders portrait of the creator from supplied own current neutral, smile and three-quarter photos. Preserve their recognizable face, skin, eye color, teeth and jaw, hair, build. Premium olive suede overshirt over ivory tee or creator's approved outfit. Dark charcoal/navy studio, subtle violet ambient glow and soft cool off-camera rim, no visible blue light tube, realistic key light, natural skin. Eye-level camera, direct warm eye contact, confident friendly expression, purposeful low hand gesture. Create four matched 2×2 storyboard frames with same look/lighting: direct hook, friendly explanation, emphasis and relaxed CTA. No logos, captions, UI, graphics, or camera movement. Export the approved single opening frame separately. The exact original image-generation call text was not preserved; this prompt captures the confirmed decisions.

## Copy-ready generation direction

Use HappyWan image-to-video, 480p, portrait 9:16, approved saved avatar, individual stills, explicit own recording, no video reference. Put dialogue in its separate field. For A emphasize hook and transition to setup; for B emphasize action verbs and end with a natural inviting gesture.

```text
CAMERA: Fixed eye-level close head-and-shoulders 9:16, hands naturally enter the lower frame. Match approved still and creator exactly: face, eyes, teeth, haircut, skin, proportions, outfit and dark charcoal/violet set. Same framing and lighting throughout, no visible blue fixture. Begin speaking promptly at a natural conversational pace with friendly sincerity, clear English and creator's authentic supplied voice. Lively eye contact, small natural smiles, expressive pitch, confident emphasis, intense but purposeful hand and shoulder motion. Avoid slow motion, monotone delivery, artificial accent changes, elongated vowels, artificial gestures, long pauses or filler. Deliver every word in order and finish naturally within the duration. Clean native dialogue, no music, captions, graphics, UI, cuts or additional voices.
```

### A (historically 23 s)

Claude just annihilated Instagram. You can now manage your entire content creation workflow, social media engagement, and analytics directly from Claude. Here's how to set it up. Open Claude, go to Plugins, add the iZop Studio connector, and sign in for free.

### B (historically 25 s, corrected CTA)

Then ask Claude to analyze your social media performance and plan next week's content. It can write your scripts, generate images and videos, edit your footage, manage your comments and messages, and schedule content across all your connected socials. Comment iZop, and I'll send you the link.

Keep the supplied human hook and approved CTA verbatim. The original B ended with the wrong CTA. This version avoids a third generation if correctly delivered. No claim of a coupon or full guide that differs from the approved link.
