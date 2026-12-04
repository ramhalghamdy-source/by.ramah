#!/usr/bin/env bash
set -euo pipefail
cd phantomband-ar
mkdir -p public
cp index.html public/index.html
python3 - <<'PY'
from pathlib import Path
import base64, hashlib
chunks = sorted(Path("model_chunks").glob("part-*.txt"))
assert len(chunks) == 28, f"Missing asset chunks; found {len(chunks)}"
encoded = b"".join(p.read_bytes() for p in chunks)
data = base64.b64decode(encoded, validate=True)
assert len(data) == 7431144, f"Unexpected model size: {len(data)}"
digest = hashlib.sha256(data).hexdigest()
assert digest == "6edbdb7029452f23e0713b40360549c36cd8bb95e4bad856ee2582747da5f472", "Uploaded model checksum mismatch"
Path("public/PhantomBand_Sense_v03.glb").write_bytes(data)
print("Built PhantomSense from user Blender export: 250 objects, 7.43 MB, sha256="+digest)
PY
python3 -m pip install --disable-pip-version-check --no-cache-dir numpy trimesh pillow
python3 realistic_postprocess.py
