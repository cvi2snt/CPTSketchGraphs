---
license: cc-by-4.0
pretty_name: CPTSketchGraphs
size_categories:
- 10M<n<100M
tags:
- cad
- cad-sketch
- sketchgraphs
- data-augmentation
- geometric-constraints
viewer: false
---

# CPTSketchGraphs

**CPTSketchGraphs** is a collection of 80 million *Constraint Preserving Transformations (CPTs)* of CAD sketches, introduced in
[DAVINCI: A Single-Stage Architecture for Constrained CAD Sketch Inference](https://github.com/cvi2snt/CPTSketchGraphs) (BMVC 2024).
CPTs are derived from CAD sketches of the large-scale [SketchGraphs](https://github.com/PrincetonLIPS/SketchGraphs) dataset.

A CPT applies a random local perturbation (for example, moving a sketch point) to a CAD sketch. Because of the geometric constraints attached to
the moved point, the change cascades through the sketch and updates every connected primitive, producing a plausible variation of the original
design. The augmentation is computed with the [FreeCAD Python API](https://wiki.freecad.org/FreeCAD_API).

## Files

| Path | Contents |
|------|----------|
| `manifest.json` | Number of sketches, shard size, and the sketch range, size and SHA-256 of every shard |
| `data/cpts-XXXXX-of-NNNNN.npy` | ~1 GB shards, each covering a contiguous range of sketch indices (~18 GB in total) |

Each shard is a SketchGraphs *flat dictionary* (`sketchgraphs.data.flat_array`) with two entries:

- `keys`: one entry per source sketch.
- `perturbations`: for each sketch, a list of 50 CPTs. Each CPT is a SketchGraphs construction sequence (a list of `NodeOp` / `EdgeOp`).

Sketch `i` is in shard `i // shard_size` at position `i % shard_size` (`shard_size` is in `manifest.json`).
Indices match the filtered SketchGraphs sequences `sg_filtered_unique.npy` from
[Vitruvion](https://github.com/PrincetonLIPS/vitruvion/tree/main?tab=readme-ov-file#data), so the CPTs of sketch `i` are perturbations of
`sequences[i]` in that file. `sg_filtered_unique.npy` is not hosted here; download it from the Vitruvion repository if you want to compare CPTs
with the original sketches.

## Usage

The shards are not loadable with `datasets.load_dataset`. Use the `CPTSketchGraphs` loader from the
[GitHub repository](https://github.com/cvi2snt/CPTSketchGraphs), which downloads only the shards you access:

```python
from cptsketchgraphs import CPTSketchGraphs

data = CPTSketchGraphs()      # downloads manifest.json only
cpts = data[1076066]          # 50 CPTs of sketch 1076066; downloads the ~1 GB shard holding it
data.download_all()           # optional: fetch all shards up front
```

`1076066` is a sketch index: sketches are numbered from 0 to 1,643,603 (`len(data)`), and `data[i]` returns the 50 CPTs of sketch `i`. It is just the example sketch used in the demo notebook.

Or download everything and open a shard directly:

```bash
hf download CVI2-UniLU/CPTSketchGraphs --repo-type dataset --local-dir cptsketchgraphs
```

```python
from sketchgraphs.data import flat_array
shard = flat_array.load_dictionary_flat("cptsketchgraphs/data/cpts-00000-of-NNNNN.npy")  # memory-mapped
cpts = shard["perturbations"][0]
```

Entries are lz4-compressed pickles of SketchGraphs objects, so the `sketchgraphs` package (bundled in the GitHub repository) must be importable
to decode them. See the [demo notebook](https://github.com/cvi2snt/CPTSketchGraphs/blob/main/show_cpts.ipynb) for rendering.

## License

The CPTSketchGraphs data is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It is derived from
[SketchGraphs](https://github.com/PrincetonLIPS/SketchGraphs); please also respect the terms of the original dataset.

## Citation

```bibtex
@inproceedings{davinci2024,
    title={DAVINCI: A Single-Stage Architecture for Constrained CAD Sketch Inference},
    author={Ahmet Serdar Karadeniz and Dimitrios Mallis and Nesryne Mejri and Kseniya Cherenkova and Anis Kacem and Djamila Aouada},
    booktitle={British Machine Vision Conference},
    year={2024}
}
```
