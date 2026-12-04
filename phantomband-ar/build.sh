#!/usr/bin/env bash
set -eu
cd phantomband-ar
mkdir -p public
cp index.html public/index.html
python3 - <<'PY'
from pathlib import Path
import base64,gzip
Path('generate_model.py').write_bytes(gzip.decompress(base64.b64decode(Path('model_generator.gz.b64').read_text().strip())))
PY
python3 -m pip install --disable-pip-version-check --no-cache-dir numpy trimesh pillow
python3 generate_model.py
cp PhantomBand_Sense_v03.glb public/PhantomBand_Sense_v03.glb
echo "Built PhantomBand 3D AR site"
