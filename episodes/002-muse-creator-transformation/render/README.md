# Renderer

Run `rebuild.py` (see [REPRODUCE](../REPRODUCE.md)). Import chain:

`rebuild.py` (V8 typing and sound) → `render_reel_v7.py` (captions, Generate bounce) → `render_reel_v5.py` (cursor and UI walkthrough) → `render_reel_v4.py` (clean Studio screens) → `render_reel_v3.py` (green-screen orbit) → `render_reel_v2.py` (layout, timing, caption table).

`paths.py` lists inputs, `verify.py` checks the package, `replace_thumbnails.py` swaps the three attachment thumbnails.

Changes from the production scripts: relative paths; old export functions removed; V2 and V3 raw captures (never visible in V8, and containing generation history) replaced by the cleaned inserts; and every frame is rendered from sources where production V8 reused V7's frames outside 17.20–19.08 s. V6 is not in the chain. The script that built the V4 inserts from raw captures is left out with those captures.
