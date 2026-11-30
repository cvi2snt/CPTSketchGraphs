"""Load the sharded CPTSketchGraphs dataset from the Hugging Face Hub (or a local copy).

    from cptsketchgraphs import CPTSketchGraphs
    data = CPTSketchGraphs()          # downloads only manifest.json
    cpts = data[1076066]              # 50 CPTs of sketch 1076066; downloads the one shard holding it
    data.download_all()               # optional: fetch every shard up front (parallel, resumable)

``data[i]`` is sketch index ``i`` (0 to len(data) - 1), numbered as in Vitruvion's filtered SketchGraphs
sequences ``sg_filtered_unique.npy``. Downloaded shards are cached by huggingface_hub and reused.
"""

import json
import os

HF_REPO_ID = "CVI2-UniLU/CPTSketchGraphs"


class CPTSketchGraphs:
    """List-like view over all sketches; ``data[i]`` is the list of CPT sequences for sketch ``i``.

    Parameters
    ----------
    source : str
        A Hub dataset repo id (default) or a local directory containing ``manifest.json`` and ``data/``.
    revision : str, optional
        Hub branch, tag or commit to read from.
    cache_dir : str, optional
        Where huggingface_hub caches downloaded files (defaults to ``~/.cache/huggingface``).
    """

    def __init__(self, source=HF_REPO_ID, revision=None, cache_dir=None):
        self._local = os.path.isdir(source)
        self._source = source
        self._revision = revision
        self._cache_dir = cache_dir
        with open(self._fetch("manifest.json")) as f:
            self.manifest = json.load(f)
        self._shard_size = self.manifest["shard_size"]
        self._loaded = {}

    def _fetch(self, filename):
        if self._local:
            return os.path.join(self._source, filename)
        from huggingface_hub import hf_hub_download
        return hf_hub_download(self._source, filename, repo_type="dataset",
                               revision=self._revision, cache_dir=self._cache_dir)

    def shard(self, j):
        """Return shard ``j`` as a SketchGraphs flat dictionary (memory-mapped), downloading it if needed."""
        if j not in self._loaded:
            from sketchgraphs.data import flat_array
            self._loaded[j] = flat_array.load_dictionary_flat(self._fetch(self.manifest["shards"][j]["file"]))
        return self._loaded[j]

    def _locate(self, i):
        n = len(self)
        if i < 0:
            i += n
        if not 0 <= i < n:
            raise IndexError(f"sketch index {i} out of range for {n} sketches")
        return divmod(i, self._shard_size)

    def __len__(self):
        return self.manifest["num_sketches"]

    def __getitem__(self, i):
        j, local = self._locate(i)
        return self.shard(j)["perturbations"][local]

    def key(self, i):
        """The ``keys`` entry of the original file for sketch ``i``."""
        j, local = self._locate(i)
        return self.shard(j)["keys"][local]

    def download_all(self, max_workers=8):
        """Download every shard now instead of on first access. Returns the local snapshot directory."""
        if self._local:
            return self._source
        from huggingface_hub import snapshot_download
        return snapshot_download(self._source, repo_type="dataset", revision=self._revision,
                                 cache_dir=self._cache_dir, max_workers=max_workers,
                                 allow_patterns=["manifest.json", "data/*.npy"])

    def __repr__(self):
        return (f"CPTSketchGraphs({self._source!r}, sketches={len(self)}, "
                f"shards={len(self.manifest['shards'])}, loaded={sorted(self._loaded)})")
