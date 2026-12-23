# Caption timing and typography

- [Final forced word alignment](Caption%20forced%20alignment.json) has all 89 spoken words, measured start/end, confidence and exact script.
- [Phrase-group subtitle SRT](final-phrases.srt) is a plain companion generated from the final word map and renderer groups. [Group indices](phrase-groups.json) list each phrase. Final burned-in graphics are in [render_3d_motion_reel.py](../render/render_3d_motion_reel.py).
- [Published independent transcript](final-published-transcript.json) and [archived CTC logits](Caption%20alignment%20logits.npy) preserve the final recognition and local alignment inputs.

Initial recognition timestamps drifted in v2. V3 used CTC on the actual clean dialogue and corrected word onsets. New avatars require new speech verification and timings. A forced alignment cannot recover missing speech. Verify pronunciation by listening, especially Claude and iZop.

Gill Sans Ultra Bold Condensed (GILLUBCD.TTF) for highlighted words, Franklin Gothic Demi Condensed (FRADMCN.TTF) for body. Use licensed local font files (Windows fonts not redistributed). Claude orange RGB 242/130/76, Instagram gradient orange 255/176/32 → pink 248/61/102 → magenta 222/34/169 → purple 153/70/242, yellow accent 255/224/45, white 255/250/244. White annihilated, manage/your and Comment. ENTIRE, WORKFLOW and COMMENTS in larger centered second rows. Previous workout chart and analytics graphic removed. Orange Claude icon directly after the appropriate caption. No commas or periods.

Archived base is 720×1280. Caption y around 761 for ordinary phrases, 958–980 when motion is active. Two-row manage/workflow at y 702/714, comments y 925. In connection segment y 968 avoids face. Fit to horizontal width 608px with shadow and outline. Word enters roughly 35 ms before measured start with short 70 ms reveal and 0.18–0.27 s group hold. Inspect in phone-size preview. See [new retiming instructions](../render/README.md).
