"""Verify the assets archived for Episode 001."""
import hashlib
import json
from project_paths import CASE

def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

if __name__=="__main__":
    files=json.loads((CASE/"asset-manifest.json").read_text(encoding="utf-8"))
    for asset in files:
        path=CASE/asset["path"]
        if not path.is_file() or path.stat().st_size!=asset["bytes"] or sha256(path)!=asset["sha256"]:
            raise SystemExit("Missing or mismatched asset: "+asset["path"])
    print(f"Verified {len(files)} archived assets.")
