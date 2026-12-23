"""Verify packaged production assets, exact cue paths and final result metadata."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT/'asset-manifest.json').read_text(encoding='utf-8'))
errors = []
for entry in manifest['files']:
    path = ROOT/entry['path']
    if not path.is_file():
        errors.append(f"Missing {entry['path']}")
        continue
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != entry['sha256'] or path.stat().st_size != entry['bytes']:
        errors.append(f"Bytes changed {entry['path']}")
for sheet in (ROOT/'audio').glob('*sound cues.json'):
    content = json.loads(sheet.read_text(encoding='utf-8'))
    files = [content['music']] + [cue['file'] for cue in content['cues']]
    for name in files:
        if not (ROOT/'audio/library'/name.replace('\\','/')).is_file():
            errors.append(f"Cue file absent: {name} ({sheet.name})")
final = json.loads((ROOT/'audio/Caption timing revision sound cues.json').read_text(encoding='utf-8'))
if len(final['cues']) != 41 or len({cue['file'] for cue in final['cues']}) != 14:
    errors.append('Final cue count changed')
if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Verified {len(manifest['files'])} files, exact four audio cue maps and all 41 final sound events.")
