#!/usr/bin/env bash
# Shard cptsketchgraphs.npy and upload it to the Hugging Face Hub.
# Usage: huggingface/upload.sh /path/to/cptsketchgraphs.npy [SHARD_DIR]
#   SHARD_DIR defaults to a "hf" folder next to the source file (needs ~18 GB free).
set -euo pipefail

REPO_ID="CVI2-UniLU/CPTSketchGraphs"
DATA_FILE="${1:?pass the path to cptsketchgraphs.npy}"
SHARD_DIR="${2:-$(dirname "$DATA_FILE")/hf}"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(dirname "$HERE")"

# The Homebrew Python behind ~/.local/bin/hf is missing libssl, so run everything through uv.
HF=(uvx --python 3.12 --managed-python --from 'huggingface_hub>=0.34' hf)
PY=(uv run --no-project --python 3.12 --managed-python --with numpy --with lz4 --with matplotlib --with scipy --with huggingface_hub python -I)

if [ ! -f "$SHARD_DIR/manifest.json" ]; then
  echo "== Sharding $DATA_FILE into $SHARD_DIR"
  "${PY[@]}" "$HERE/shard.py" "$DATA_FILE" "$SHARD_DIR" --sketchgraphs "$REPO_ROOT/SketchGraphs/sketchgraphs"
else
  echo "== Reusing shards in $SHARD_DIR"
fi
cp "$HERE/README.md" "$SHARD_DIR/README.md"
mkdir -p "$SHARD_DIR/assets" && cp "$REPO_ROOT/assets/cpt_figure.png" "$REPO_ROOT/assets/cpt_mechanism.png" "$SHARD_DIR/assets/"

echo "== Checking the shards against the source file"
"${PY[@]}" - "$DATA_FILE" "$SHARD_DIR" "$REPO_ROOT" <<'PY'
import sys, os, random
src_path, shard_dir, root = sys.argv[1:]
sys.path[:0] = [root, os.path.join(root, "SketchGraphs", "sketchgraphs")]
from sketchgraphs.data import flat_array
from cptsketchgraphs import CPTSketchGraphs
src = flat_array.load_dictionary_flat(src_path)
d = CPTSketchGraphs(shard_dir)
assert len(d) == len(src["perturbations"]) == len(src["keys"]), "sketch counts differ"
idx = [0, len(d) - 1, 1076066] + random.Random(0).sample(range(len(d)), 2000)
for i in idx:
    assert d[i] == src["perturbations"][i], f"sketch {i} differs"
cpts = d[1076066]
print(f"{len(d)} sketches, {len(d.manifest['shards'])} shards; {len(idx)} sampled sketches match the source")
print(f"sketch 1076066: {len(cpts)} CPTs, first op {cpts[0][0]}")
PY

echo "== Logged in as"
"${HF[@]}" auth whoami

if curl -sf -o /dev/null "https://huggingface.co/api/datasets/$REPO_ID"; then
  echo "== Dataset repo $REPO_ID already exists"
else
  echo "== Creating public dataset repo $REPO_ID"
  "${HF[@]}" repos create "$REPO_ID" --repo-type dataset --public
fi

echo "== Uploading $SHARD_DIR (re-run the script if interrupted; already uploaded data is skipped)"
"${HF[@]}" upload "$REPO_ID" "$SHARD_DIR" . --repo-type dataset \
  --include "README.md" --include "manifest.json" --include "assets/*.png" --include "data/*.npy" \
  --commit-message "Add sharded CPTSketchGraphs"

echo "== Done: https://huggingface.co/datasets/$REPO_ID"
