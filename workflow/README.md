# Production workflow

For the Claude + iZop talking-head 3D motion workflow, start with [Episode 003’s new-version workflow](../episodes/003-claude-izop-workflow/REPRODUCE.md). It uses HappyWan 480p speaking takes, verified native speech, exact retimed audio, original Blender animation, live Claude UI with the presenter visible, and one approved 1080p upscale. The episode-specific model, CTA and timing take precedence.

## 1. Set the brief

For split-screen Muse creator transformations, start with [Episode 002’s new-version workflow](../episodes/002-muse-creator-transformation/REPRODUCE.md#b-make-your-own-version). It uses a locked base master, answer-frame top edits and the exact archived sound library. The remainder of this page records Episode 001’s single-presenter workflow.

Use the human-supplied first two seconds. Keep the general structure from the example: short hook, quick explanation of the avatar and generation, a practical ChatGPT/iZop workflow, then a direct CTA. Keep delivery conversational. Record the supplied hook, avatar, rights-cleared asset choices, and any departure from the example in the episode README.

Output target is a 1080 × 1920 vertical MP4 at 25 fps. Episode 001 is 21.68 seconds. Let the approved speech determine duration before booking generation. Fit the words into the shot naturally, with a normal pace and visible breathing.

## 2. Prepare the identity, look, and voice

- Create or select a saved iZop avatar. Gather a neutral front portrait, a natural smile showing teeth, both side profiles, back, and a full-body photograph. Add a real three-quarter if available. Choose photos from the same haircut or look. Keep normal skin, eye color, jaw, brow thickness, teeth shape and spacing, and proportions.
- Build a reference sheet for the cutaway. Place the full body on the left and the remaining views on the right. Use a white page and one small “Avatar reference sheet” heading. Keep the original photos available as individual references. The reference sheet is an editorial graphic. Use the best individual photos to guide generation.
- Prepare three matched stills for front medium, three-quarter, and front close-up. Align jacket, shirt, hair, desk placement, color temperature and lighting. The opening still establishes the room and intended pose.
- For the voice, record or generate one complete take from an authorized voice. Give it direct, relaxed energy and an audible change of intent from question to explanation to CTA. Keep deliberate breaths short. Verify how names are said. In this Reel the approved Fish Audio file supplies delivery guidance. MAGI-2 produced its own audio in the render. Retain that native delivery for picture sync when it passes review. Save the actual voice guide, script, and final dialogue source to the episode.
- If using this same route, upload a compatible WAV recording, use the explicit recording as the guide, and disable fallback to the avatar's default audio or motion video. Use the current voice guide for every speaking take. Do not reuse Guy's example voice for a different presenter.

## 3. Render the speaking master once

Open iZop Studio, select Avatar / My Clones, and choose the saved avatar and the available **MAGI-2** reference workflow. The example uses Image to video, 1080p, 9:16, 22 seconds, and zero video references. Confirm the quote and review the returned audio and picture inputs before spending. The exact prompts and accepted input order are in [Episode 001](../episodes/001-solo-creator/prompts/README.md).

Write the camera move at the beginning of the direction field. The Studio path used for this production limited creative direction to 1,000 characters. Send actual dialogue in its separate field. A prompt with the camera directions late in the text was truncated during a previous attempt. The successful render kept a readable near-frontal view, arced to a three-quarter angle, and eased back into a close-up. Keep one uninterrupted speaking delivery. Check that the eyes follow the camera and the face remains consistent. Review the first frame, midpoint, and ending smile at full size.

If the new hook lasts two seconds and the remaining content stays the same, start with the same structure and re-record the full line in one delivery. If an existing master is already approved and the operator insists on protecting that take, use a distinct cutaway to bridge an edited hook boundary and check the voice transition. Never silently paste together mismatched generated voices.

## 4. Generate a separate cutaway

Generate about five seconds of over-the-shoulder coverage using the same room and outfit. Camera is already behind the presenter at frame one. Point it at the monitor and the hand using the controls. A small lateral slide creates visible perspective. Keep the mouth out of shot. Use the original dialogue from the speaking take throughout. The first reference-only render provided a gentle orbit. The inserted B-camera shot supplied the distinctly different perspective.

## 5. Build the edit to the dialogue

1. Review the generated footage first. Make a word-timing pass. Read the transcription beside the listening pass and correct model names, “iZop,” “ChatGPT,” and “MCP.”
2. At the top, place the white-and-gold serif captions on the center of the vertical frame, over the upper chest. Use one line at a time and highlight the spoken word in gold. Keep the user’s face clear. In the opening, let “do it” lead into the 3D **SOLO.** title. Use the big title to carry the word once. Keep accessibility captions faithful to the dialogue.
3. Use the reference sheet when the avatar says “these reference photos.” Bring in the MAGI-2 title on its name. Cue the user’s camera flash exactly on “shot them?”
4. On the word “shot” in “to generate this shot,” open the Codex screenshot animation. Use clean application captures. Omit personal chat history, workspace names, unrelated plugins, and the “This computer” strip. Show the cursor opening Plugins, typing **iZop**, clicking its listing, using a simulated **Install** state, typing the tagged scheduling command, and sending it. Keep the letters readable for mobile.
5. Under the walkthrough, cut to over-the-shoulder coverage. On “schedule it across my socials,” animate the Reel branching to the active destinations selected for that episode. Episode 001 uses Instagram, TikTok, YouTube, Facebook, Threads, LinkedIn and X. Pinterest was excluded. Use glossy floating marks, each with a slightly different tilt and rotation. No icon labels, cards, colored backing panels, or borders. Give the central Reel a subtle glass highlight and a plain white play triangle.
6. Return to a close-up for the CTA. Give **VIDEO** the same 3D depth treatment as **SOLO.**. If the comment keyword differs, use the approved word and destinations.
7. Keep the voice track locked to picture. Tighten pauses with local edits. For Episode 001, the span 5.12–6.08 was compressed to 0.48 seconds and everything after it moved 0.48 seconds earlier. The words on either side kept their original speed. Apply the same time mapping to captions, clicks, and titles.

## 6. Mix the audio and export

Use the production's approved downloaded sound files. Align the attack of each cue to an action or spoken word. Reference the [exact Episode 001 cue sheet](../episodes/001-solo-creator/audio/effects/README.md) for a practical starting point. Find a separate instrumental bed with room for speech. Episode 001 uses “A Journalist’s Dream,” starting 63.20 seconds into the original track, with a gentle fade and dialogue ducking. Keep the voice intelligible on phone speakers. Leave the full decay of tonal cues such as the 3.013-second shimmer. A short fade is for a purposely trimmed one-shot. It can sound broken on a naturally decaying cue.

Render H.264 / AAC, 1080 × 1920, 25 fps, AAC stereo 48 kHz, with fast-start metadata. Follow [the final QA checklist](../qa/README.md). Save the deliverable, components, timeline, and notes under the episode. Compare the final timings in the cue sheet before asking for review. Use a separate approval for any actual scheduling or publishing.

## 7. Prepare platform-specific social copy

For each new Reel, prepare the English captions for Instagram, Facebook Reels, TikTok, YouTube Shorts, X and Threads using the [caption guidelines](../publishing/CAPTION_GUIDELINES.md). Include the copy and guide details in the episode handoff. When a publishing draft is requested, verify the saved captions, exactly five hashtags per platform and the matching Meta guide automation. Show one combined review for the requested accounts before publishing or scheduling.
