# QA for this episode

Run the repository [QA list](../../../qa/README.md) too. It was written for a 9:16 single-presenter Reel; this one is 4:5 split-screen.

- [ ] `python render/verify.py` passes.
- [ ] 1080 × 1350, 24 fps, H.264/AAC, about 21 s, one playable file.
- [ ] Your face, teeth, eyes, hair and hands match your real photos in both panels.
- [ ] Mouth movement in both panels matches the single dialogue track at 1.2, 3.0, 4.7, 6.3 and 18.4 s (or your equivalents).
- [ ] Each change lands on its answer word, not on the question.
- [ ] Mascot stays off the face; laptop screen tracks the display with no green fringe.
- [ ] Cursor, clicks, uploads, typing and Generate line up with their sounds.
- [ ] No burned-in model text in the bottom panel, including the last second.
- [ ] Captions say "iZop", are readable on a phone, and avoid faces.
- [ ] Studio frames show no other person's account, history, chats or private data.
- [ ] Dialogue clearly above music and effects on phone speakers and headphones; about -15.5 LUFS, true peak at or below -1.5 dBTP.
- [ ] CTA keyword matches the captions and the saved automation.
- [ ] Music and effects cleared for each publishing channel.

## Checked at packaging

Final MP4 SHA-256 matched the production file; cue paths resolved; the offline rebuild matched as described in [REPRODUCE](../REPRODUCE.md). Loudness figures are copied from the production manifest and were not re-measured. No listening test or second-computer test was done.
