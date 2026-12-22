"""Check archived files against the manifest and confirm every cue path exists."""
import hashlib
import json
from pathlib import Path

EPISODE = Path(__file__).resolve().parents[1]

files = json.loads((EPISODE / 'asset-manifest.json').read_text(encoding='utf-8'))
for item in files:
    path = EPISODE / item['path']
    if not path.is_file() or path.stat().st_size != item['bytes']:
        raise SystemExit('Missing or changed size: ' + item['path'])
    if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
        raise SystemExit('Hash mismatch: ' + item['path'])
cues = json.loads((EPISODE / 'audio' / 'sound-cues.json').read_text(encoding='utf-8'))
for name in [cues['music']] + [c['file'] for c in cues['cues']]:
    if Path(name).is_absolute() or not (EPISODE / name).is_file():
        raise SystemExit('Bad cue path: ' + name)
print(f"Verified {len(files)} files and {len(cues['cues'])} sound cues.")
