# Exact recovered prompts and settings

Source: the V2 (master, transformation), V3 (orbit) and V4 (stills) production manifests, which the V8 edit reuses. The JSON files hold the full requests. `brandId` and `avatarId` are redacted; other asset IDs identify inputs in the original account and will not work elsewhere. The public guide shows shortened, generalized versions of these prompts; these files are the exact ones.

| Generation | Quoted Sparks then | Output used |
| --- | ---: | --- |
| [Base master](01-base-master.json), 24 s | 206 | `video/source/master.mp4` |
| [Transformation](02-transformation.json), 11 s | 189 | `video/source/upper.mp4` |
| [Laptop orbit](03-laptop-orbit.json), 4 s | 35 | `video/source/orbit-green-screen.mp4` |

Total quoted: 430. These are historical quotes, not current prices. No new video was generated for V4–V8.

**New avatar:** use [NEW_AVATAR_GENERATION.md](NEW_AVATAR_GENERATION.md) and the [new-version workflow](../REPRODUCE.md#b-make-your-own-version). The JSON files and directions below archive Guy’s original requests. Never reuse their fixed cue times or input asset IDs. The historical transformation prompt contains sequential scene changes; for a new take generate fixed-look top clips and cut on measured spoken answer frames.

## 1. Archived base master

| Setting | Value |
| --- | --- |
| `modelId` | `"muse-video-2.0"` |
| `workflow` | `"text-to-video"` |
| `aspectRatio` | `"16:9"` |
| `resolution` | `"720p"` |
| `seconds` | `24` |
| `useAvatarAudio` | `true` |
| `consent` | `true` |

**Dialogue**

```text
No charisma? Fixed. Boring outfit? Upgraded. No studio lighting? Fixed. Need a better set? Done. Here's how. Open iZop Studio, select Muse Video Two, add your photo, outfit and location. Paste your script and hit generate. Comment Muse and I'll send you the full guide.
```

**Direction**

```text
Generate the continuous original presenter performance for a split-screen transformation tutorial. The slate-blue fitted T-shirt, ordinary home studio, seated chest-up centered framing and camera height of the approved reference are the setting throughout. The two close-up portraits are the exact identity, face, natural green-grey iris tone, real teeth, short current hairstyle. Guy speaks with the voice of @Audio1. Use its personal accent, cadence and inflection; calm but engaged, confident and spontaneous conversational energy with clear crisp emphasis on each problem and solution, easy natural speed, subtle smiles and believable hand gestures and head movements starting right away. Eyes engage the camera lens. Lock one medium camera on the seated presenter; the framing accommodates his hands and shoulders; do not crop the head. Keep the same clothing, face, room and camera setup during the entire performance. The four opening question-and-answer beats occupy approximately the first 8.4 seconds, the tutorial explanation from 8.4 to 20.9 seconds, the final CTA for the last 3.1 seconds. A natural rhythm is more important than exact subdivision; finish every word inside 24 seconds. Only the presenter speaks. Clean isolated natural close-miked dialogue, no music, no generated text, no captions, no edits, no second character.
```

## 2. Archived transformation (historical record only)

| Setting | Value |
| --- | --- |
| `modelId` | `"muse-video-2.0"` |
| `workflow` | `"video-to-video"` |
| `aspectRatio` | `"16:9"` |
| `resolution` | `"720p"` |
| `seconds` | `11` |
| `useAvatarAudio` | `false` |
| `consent` | `true` |

**Direction**

```text
Restyle @Video1 as a photoreal cinematic before/after showcase. CLEAN footage with all existing words, captions, title boxes and graphics erased. Preserve Guy's exact face from @Image1, teeth, haircut, eye color, mouth positions, gestures, gaze and every frame's speech timing from @Video1. Match-cut on the spoken answers: 0–1.24s original; at 1.24s tidy room @Image2; at 3.02s petrol suede jacket over ivory knit @Image3; at 4.66s cinematic light @Image4; at 6.25s loft @Image5. At 6.55s the small cream plush friend in @Image5 springs in from frame right, lands softly on his left shoulder by 7.25s, Guy briefly glances then returns to camera. Hard cut at 8s to the matching loft and shoulder mascot for the final CTA, mascot cheerfully waves goodbye as in @Image6. Same presenter and smooth natural expressions. Keep his hands visible. No extra text, no subtitles, no logos, no music. Keep the audio from @Video1 unchanged.
```

## 3. Archived laptop orbit

| Setting | Value |
| --- | --- |
| `modelId` | `"muse-video-2.0"` |
| `workflow` | `"image-to-video"` |
| `aspectRatio` | `"16:9"` |
| `resolution` | `"720p"` |
| `seconds` | `4` |
| `useAvatarAudio` | `false` |
| `consent` | `true` |

**Direction**

```text
One continuous physical cinematic camera orbit and dolly shot. Start on the exact frontal medium close shot @Image1, same Guy, petrol-blue jacket, ivory knit, cream mascot perched on his left shoulder and warm city loft. Camera immediately accelerates in a curved horizontal arc around Guy, passing his three-quarter and side profile with close shoulder parallax; the actual open silver MacBook enters from the right as Guy turns toward it. Around 1.8s see the back of his shoulder and mascot with the laptop on the wood desk, matching @Image2. By 2.6s approach the laptop at its tilted diagonal angle, then physically glide rapidly forward to the display until nearly straight-on, filling frame as in @Image3. Smooth continuous orbit, strong depth parallax, natural lens motion blur during the swing, clear final computer display. The laptop display stays perfectly solid pure bright chroma green, with real black bezel and keyboard. No UI, lettering, logos, screen animation, cuts, speech or music.
```

## Reference slots (inferred)

The record stores IDs only. These matches come from the direction text and filenames.

| Request slot | Likely file | Confidence |
| --- | --- | --- |
| Master: 3 `imageIds` | `references/stills/01-base-video-framing.png` plus two close-up portraits of the presenter | The portraits' filenames are unknown |
| Master: `audioId` | Saved voice reference (not included) | Named in the record |
| Transformation: `sourceVideoId` | `video/source/performance-reference-intro-cta.mp4` | Inferred from name and 11 s length |
| Transformation: `@Image1` | One of the master's three images (same ID as its second) | Recorded ID match; file unknown |
| Transformation: `@Image2`–`@Image6` | stills 02, 03, 04, one of 05–07 with mascot, 08 | Inferred |
| Orbit: `@Image1`, `@Image2`, `@Image3` | `references/laptop/orbit-start-avatar.png`, `green-screen-over-shoulder.png`, `green-screen-close.png` | Inferred |

## Outfit and location stills

### Outfit - petrol suede jacket and ivory knit

Method: Built-in ChatGPT image generation

```text
Create a single square photorealistic premium menswear product reference photograph for an AI outfit reference picker. Match the two garments from the supplied image: the dark petrol-blue/teal suede-textured collared jacket/overshirt, open in front over the ivory ribbed fine-knit crew-neck shirt. Show the outfit arranged neatly on an invisible zero-body ghost mannequin or hanger-like form, entire shoulders, sleeves, body and hems visible, true color and fabric details, centered on a clean soft light-gray seamless studio background. The ivory shirt is visible underneath the jacket. No human, no face, no hands, no visible mannequin, no logos, no labels or other text, no extra clothing. Full outfit isolated and instantly identifiable at small thumbnail size.
```

### Location - empty evening loft

Method: Built-in ChatGPT image generation

```text
Generate a square photorealistic location reference image of the exact cinematic creative studio loft in the supplied reference, viewed straight on at seated camera height. Empty room, absolutely no people or characters. Walnut shelving on the left with warm shelf illumination, trailing green plants, large dark-framed floor-to-ceiling windows with blue dusk city skyline, a glowing amber globe lamp on a slender tripod and a caramel leather lounge chair to the right, cozy natural cinematic amber and cool blue light. Keep the same materials, geometry, mood and lighting as the source room. Show the space clearly with natural architectural perspective, no text, no logo, no person, no mannequin, no mascot, no screen. Intended as a room-only image in an AI reference picker, immediately recognizable even in thumbnail.
```

## Storyboard

[storyboard-image-prompt.txt](storyboard-image-prompt.txt) is the exact prompt for the **earlier** nine-panel board (ivory blazer). The approved petrol-jacket board has no recorded prompt. That prompt's reference images 4–5 were third-party frames and are not distributed; make your version without them.

## On-screen demo prompt

```text
Use @1 face, @2 outfit, @3 room.
```
