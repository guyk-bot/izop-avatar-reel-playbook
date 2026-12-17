# Captions and typesetting

- [final-captions.srt](final-captions.srt) is the editable spoken-text track on the final 21.68-second timebase. [final-captions.json](final-captions.json) contains the same cue data.
- [source-word-timing.json](source-word-timing.json) is the raw 22.16-second MAGI-2 transcription with individual word timings. It can mishear product names and “edited.” Use the final cue text and listen before revising.
- The rendered captions use Georgia Bold, around 57 px at 1080 × 1920. Reduce to 48 px for a long line. Cream primary `#FFF8E9`, warm highlighted word `#FFD38A`, thin dark stroke and shadow. Use one short reading group at a time. Opening baseline is approximately y=971 in the 1920px frame; move the captions beneath any staged UI where needed. Confirm safe areas on the target platform.
- **SOLO.**, **FULL CREW**, **MAGI-2**, and **VIDEO** are separate animated titles in condensed cream type with perspective and extruded sides. The big titles can take over those words from the small burned caption. The standalone SRT still contains the spoken words for accessibility.
- For a changed avatar or first-two-second hook, derive new timings from the new native speech and nudge the word accents by listening. Do not reuse frame-locked cues from a different take.
