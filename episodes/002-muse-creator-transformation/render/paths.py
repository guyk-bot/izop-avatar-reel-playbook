"""All inputs of the episode 002 rebuild, relative to the episode folder.

To reuse the edit with your own avatar, copy the whole episode folder and
replace the files these names point to.
"""
import os
from pathlib import Path

EPISODE = Path(__file__).resolve().parents[1]
VIDEO = EPISODE / 'video' / 'source'
STUDIO = EPISODE / 'references' / 'studio-ui'
PLATES = EPISODE / 'references' / 'laptop' / 'screen-replacement-plates.png'
MUSIC = EPISODE / 'audio' / 'library'
FONTS = EPISODE / 'render' / 'fonts'
LATO = FONTS / 'lato' / 'Lato-Black.ttf'
WENDY = FONTS / 'wendy-one' / 'WendyOne-Regular.ttf'
BUILD = EPISODE.parents[1] / '.build' / 'episode-002'
BUILD.mkdir(parents=True, exist_ok=True)

# Segoe UI, Bodoni MT Bold Italic and Agency FB Bold are not redistributable.
SYSTEM_FONTS = Path(os.environ.get('REEL_FONT_DIR', Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'))


def system_font(name):
    path = SYSTEM_FONTS / name
    if path.is_file():
        return str(path)
    print(f'WARNING: {name} not found in {SYSTEM_FONTS}; using Lato Black. Text will differ from the master.')
    return str(LATO)
