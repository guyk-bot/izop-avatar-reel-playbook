# Captions

- `final-captions.json` / `.srt`: the burned-in captions on **final** times, exported from the renderer. JSON also has source times and the highlighted word.
- `final-transcript.json`: V8 speech-recognition check. "ISO Studio" there is a recognition error for "iZop Studio"; do not use it as caption text.

## Style (from `render/render_reel_v7.py`)

| Item | Value |
| --- | --- |
| Position | Centered at the panel seam; 112 px tile with top at y = 567, baseline 88 px inside it; max width 920 px |
| Body | Lato Black 55 px (49 px for lines over three words) |
| Highlight | Bodoni MT Bold Italic 72 px (65 px for longer lines); "iZop" in Wendy One 64 px; "Muse" in Lato Black 65 px |
| One-word answers | Agency FB Bold 90 px, uppercase, cream-to-amber gradient with layered extrusion |
| Dark footage | Cream text (255,249,235), amber accent (252,204,134), lavender brand words (222,204,255) |
| Light Studio UI (source 9.67–19.0 s) | Charcoal (44,44,67), violet accent (93,61,201), light outline |
| Motion | 0.10 s eased fade and 5 px rise in; 0.055 s fade out |
| Backing | Soft gradient over the 115 px above the seam: up to 43% dark, 12% on light UI |

The final Reel has no persistent panel labels.
