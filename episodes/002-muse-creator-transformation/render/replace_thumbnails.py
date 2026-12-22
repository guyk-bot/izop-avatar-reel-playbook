"""Put your identity, outfit and location images into the Studio attachment cards.

Edits studio-reference-images.png and studio-prompt-filled.png. Run it on your
own copy of the episode, not on the archived one.

    python replace_thumbnails.py identity.png outfit.png location.png [output-folder]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from paths import STUDIO

CARDS = [(58, 929, 222, 1094), (235, 929, 399, 1094), (58, 1106, 222, 1271)]

if len(sys.argv) not in (4, 5):
    raise SystemExit(__doc__)
out = Path(sys.argv[4]) if len(sys.argv) == 5 else STUDIO
out.mkdir(parents=True, exist_ok=True)
for name in ('studio-reference-images.png', 'studio-prompt-filled.png'):
    screen = Image.open(STUDIO / name).convert('RGB')
    for (x0, y0, x1, y1), source in zip(CARDS, sys.argv[1:4]):
        size = (x1 - x0, y1 - y0)
        original = screen.crop((x0, y0, x1, y1))
        thumb = ImageOps.fit(Image.open(source).convert('RGB'), size, Image.Resampling.LANCZOS)
        rounded = Image.new('L', size, 0)
        ImageDraw.Draw(rounded).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=14, fill=255)
        card = Image.composite(thumb, original, rounded)
        # Keep the captured @N tag and remove button.
        keep = Image.new('L', size, 0)
        draw = ImageDraw.Draw(keep)
        draw.rounded_rectangle((8, 8, 49, 30), radius=8, fill=255)
        draw.ellipse((size[0] - 34, 6, size[0] - 7, 33), fill=255)
        screen.paste(Image.composite(original, card, keep), (x0, y0))
    screen.save(out / name)
print('Wrote', out)
