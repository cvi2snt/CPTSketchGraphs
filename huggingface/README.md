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

[📄 Paper (arXiv)](https://arxiv.org/abs/2410.22857) · [BMVC 2024](https://bmvc2024.org/proceedings/486/) · [🌐 Project page](https://cvi2snt.github.io/davinci) · [💻 Code (GitHub)](https://github.com/cvi2snt/CPTSketchGraphs)

**CPTSketchGraphs** is a collection of **82 million** *Constraint Preserving Transformations (CPTs)* of CAD sketches: 50 variations
for each of 1,643,604 sketches from the [SketchGraphs](https://github.com/PrincetonLIPS/SketchGraphs) dataset. It was introduced in
the BMVC 2024 paper [DAVINCI: A Single-Stage Architecture for Constrained CAD Sketch Inference](https://arxiv.org/abs/2410.22857).

> [!IMPORTANT]
> **You need the [GitHub repository](https://github.com/cvi2snt/CPTSketchGraphs) to use this dataset.** The files store sketches as
> SketchGraphs Python objects. The code that loads, decodes and renders them (the `CPTSketchGraphs` loader and the bundled
> `sketchgraphs` package) lives in the repository, not here.

![Examples of Constraint Preserving Transformations (CPTs) of CAD sketches](assets/cpt_figure.png)

## What is a CPT?

A CPT applies a random local change to a CAD sketch, such as moving a sketch point. Because of the geometric constraints attached to
that point, the change spreads through the sketch and updates every connected primitive. The result is a new, plausible variation of the
original design that still satisfies all of its constraints. CPTs are computed with the [FreeCAD Python API](https://wiki.freecad.org/FreeCAD_API).

![The CPT augmentation strategy](assets/cpt_mechanism.png)

## Quick start

**1. Get the code** (Python 3.10):

```bash
git clone https://github.com/cvi2snt/CPTSketchGraphs.git
cd CPTSketchGraphs
pip install -r requirements.txt
```

**2. Load and plot CPTs.** Run this from the repository root. The loader downloads data from this page automatically, only the parts you use:

```python
import sys
sys.path.append("SketchGraphs/sketchgraphs")      # bundled sketchgraphs package

from cptsketchgraphs import CPTSketchGraphs
from sketchgraphs.data import render_sketch
from sketchgraphs.data.sequence import sketch_from_sequence

data = CPTSketchGraphs()          # fetches only the small manifest
print(len(data))                  # 1643604 sketches

cpts = data[42]                   # the 50 CPTs of sketch 42 (downloads its ~1 GB shard once)
seq = cpts[0]                     # one CPT: a list of NodeOp (entities) and EdgeOp (constraints)
render_sketch(sketch_from_sequence(seq))          # plot it with matplotlib
```

The [demo notebook](https://github.com/cvi2snt/CPTSketchGraphs/blob/main/show_cpts.ipynb) shows more, including a CPT next to its
original sketch.

## What's in the dataset

- **1,643,604 sketches, 50 CPTs each.** `data[i]` returns the 50 CPTs of sketch `i` (0 to 1,643,603).
- **Each CPT is a full CAD sketch:** its primitives (lines, arcs, circles, points) and the constraints between them (coincident, parallel,
  diameter, ...), in the SketchGraphs sequence format.
- **19 files of about 1 GB** (~18 GB in total), each holding a block of consecutive sketches. You only download the files containing
  the sketches you use, and each file is downloaded once and then cached. `manifest.json` lists which sketches are in which file.
- **Same numbering as the original sketches.** Sketch `i` here is sketch `i` in the filtered SketchGraphs sequences
  (`sg_filtered_unique.npy`) from [Vitruvion](https://github.com/PrincetonLIPS/vitruvion/tree/main?tab=readme-ov-file#data). That file is
  not hosted here; download it from Vitruvion if you want to compare CPTs with their original sketches.

To download everything up front (for example, for training), call `data.download_all()`, or use the command line and point the loader
at the folder:

```bash
hf download CVI2-UniLU/CPTSketchGraphs --repo-type dataset --local-dir cptsketchgraphs
```

```python
data = CPTSketchGraphs("cptsketchgraphs")
```

<details>
<summary>File format details</summary>

- `manifest.json`: number of sketches, sketches per file (`shard_size`), and the sketch range, size and SHA-256 of every file.
- `data/cpts-XXXXX-of-00019.npy`: sketch `i` is in file `i // shard_size`, at position `i % shard_size`.

Each `.npy` file is a SketchGraphs *flat dictionary* (`sketchgraphs.data.flat_array`) with two entries: `keys` (one per sketch) and
`perturbations` (the 50 CPTs of each sketch). Entries are stored as compressed Python pickles of SketchGraphs objects, which is why the
`sketchgraphs` package from the GitHub repository is needed to read them, and why `datasets.load_dataset` cannot load this dataset.
A single file can also be opened without the loader:

```python
from sketchgraphs.data import flat_array
shard = flat_array.load_dictionary_flat("cptsketchgraphs/data/cpts-00000-of-00019.npy")  # memory-mapped
cpts = shard["perturbations"][0]
```

</details>

## License

The CPTSketchGraphs data is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It is derived from
[SketchGraphs](https://github.com/PrincetonLIPS/SketchGraphs); please also respect the terms of the original dataset.

## Citation

If you use this dataset, please cite:

```bibtex
@inproceedings{davinci2024,
    title={DAVINCI: A Single-Stage Architecture for Constrained CAD Sketch Inference},
    author={Ahmet Serdar Karadeniz and Dimitrios Mallis and Nesryne Mejri and Kseniya Cherenkova and Anis Kacem and Djamila Aouada},
    booktitle={British Machine Vision Conference},
    year={2024}
}
```
