"""Split cptsketchgraphs.npy into shards by sketch index for the Hugging Face Hub.

Each shard is itself a SketchGraphs flat dictionary (same format as the original file), holding a
contiguous range of sketches. Shards are cut directly from the memory-mapped bytes, so no CPT is
decoded or re-encoded. A ``manifest.json`` records which sketch range each shard covers.

Usage:
    python shard.py SOURCE.npy OUT_DIR [--target-gb 1.0] [--sketchgraphs PATH]
"""

import argparse
import hashlib
import json
import math
import os
import sys


def parse_args():
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", help="path to cptsketchgraphs.npy")
    p.add_argument("out_dir", help="directory to write manifest.json and data/*.npy into")
    p.add_argument("--target-gb", type=float, default=1.0, help="approximate shard size in GB (default 1.0)")
    p.add_argument("--sketchgraphs", default=os.path.join(here, "..", "SketchGraphs", "sketchgraphs"),
                   help="path to the bundled sketchgraphs package")
    return p.parse_args()


def sha256(path, chunk=64 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    args = parse_args()
    sys.path.insert(0, os.path.abspath(args.sketchgraphs))
    import numpy as np
    from sketchgraphs.data import flat_array

    src = flat_array.load_dictionary_flat(args.source)
    if "perturbations" not in src:
        raise SystemExit(f"no 'perturbations' entry in {args.source}; found {list(src)}")

    perts = src["perturbations"]
    n = len(perts)
    print(f"source entries: { {k: type(v).__name__ for k, v in src.items()} }")
    print(f"sketches: {n}")

    # Entries with one item per sketch are split; anything else is copied into every shard.
    per_sketch, shared = [], []
    for k, v in src.items():
        (per_sketch if hasattr(v, "__len__") and len(v) == n else shared).append(k)
    if shared:
        print(f"copied whole into every shard (length != {n}): {shared}")

    total_bytes = os.path.getsize(args.source)
    num_shards = max(1, math.ceil(total_bytes / (args.target_gb * 1e9)))
    shard_size = math.ceil(n / num_shards)
    num_shards = math.ceil(n / shard_size)
    print(f"{num_shards} shards of {shard_size} sketches")

    data_dir = os.path.join(args.out_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    def cut(value, start, stop):
        if isinstance(value, flat_array.FlatSerializedArray):
            offsets = np.asarray(value._offsets[start:stop + 1], dtype=np.int64)
            payload = np.asarray(value._pickle_data[offsets[0]:offsets[-1]])
            return flat_array.pack_list_flat(offsets - offsets[0], payload)
        if isinstance(value, np.ndarray):
            return np.ascontiguousarray(value[start:stop])
        return value[start:stop]

    shards = []
    for j in range(num_shards):
        start, stop = j * shard_size, min((j + 1) * shard_size, n)
        name = f"cpts-{j:05d}-of-{num_shards:05d}.npy"
        path = os.path.join(data_dir, name)
        part = {k: cut(src[k], start, stop) if k in per_sketch else src[k] for k in src}
        np.save(path, flat_array.pack_dictionary_flat(part), allow_pickle=False)

        # Read the shard back and compare its first and last CPT lists with the source bytes.
        check = flat_array.load_dictionary_flat(path)["perturbations"]
        assert len(check) == stop - start
        for local, glob in ((0, start), (stop - start - 1, stop - 1)):
            assert bytes(check.get_raw_bytes(local)) == bytes(perts.get_raw_bytes(glob)), (name, glob)

        size = os.path.getsize(path)
        shards.append({"file": f"data/{name}", "start": start, "stop": stop, "bytes": size, "sha256": sha256(path)})
        print(f"  {name}: sketches [{start}, {stop})  {size / 1e9:.2f} GB")

    manifest = {
        "format": "sketchgraphs-flat-dictionary",
        "num_sketches": n,
        "cpts_per_sketch": 50,
        "shard_size": shard_size,
        "entries": list(src),
        "sharded_entries": per_sketch,
        "source_file": os.path.basename(args.source),
        "source_bytes": total_bytes,
        "shards": shards,
    }
    with open(os.path.join(args.out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print(f"wrote {os.path.join(args.out_dir, 'manifest.json')}")


if __name__ == "__main__":
    main()
