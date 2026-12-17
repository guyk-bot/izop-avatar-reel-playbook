"""Rebuild the editorial cut from the archived footage and audio without paid generation."""
from finish_multicam_reel import render as render_composite
from tighten_solo_and_mix_music import OUTPUT, render as render_final

if __name__ == "__main__":
    render_composite()
    render_final()
    print(OUTPUT)
