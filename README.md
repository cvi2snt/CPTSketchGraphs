# DAVINCI: A Single-Stage Architecture for Constrained CAD Sketch Inference
### [Ahmet Serdar Karadeniz](https://askaradeniz.github.io/), [Dimitrios Mallis](https://dimitrismallis.github.io/), [Nesryne Mejri](https://www.uni.lu/snt-en/people/nesryne-mejri/), [Kseniya Cherenkova](https://www.linkedin.com/in/kseniya-cherenkova-a3a65a54/), [Anis Kacem](https://www.uni.lu/snt-en/people/anis-kacem/), [Djamila Aouada](https://www.uni.lu/snt-en/people/djamila-aouada/)

## 📢 News
- **[Nov 2026]** 🤗 **CPTSketchGraphs is now available on the [Hugging Face Hub](https://huggingface.co/datasets/CVI2-UniLU/CPTSketchGraphs)!** Load the CPTs of any sketch in a few lines of code, downloading only the ~1 GB shards you need. See [CPTSketchGraphs Dataset](#cptsketchgraphs-dataset).
- **[2024]** 🎉 DAVINCI is accepted for publication at [BMVC2024](https://bmvc2024.org/)!

### Download the [CPTSketchGraphs dataset](https://huggingface.co/datasets/CVI2-UniLU/CPTSketchGraphs) from the Hugging Face Hub (~18 GB, sharded).

This is the repository for the **CPTSketchGraphs** dataset, a collection of 80 million *Constraint Preserving Transformations (CPTs)* of CAD sketches. CPTs are derived from CAD sketches of the large-scale [SketchGraphs](https://github.com/PrincetonLIPS/SketchGraphs/tree/master) dataset. We aim for **CPTSketchGraphs** to serve as a valuable resource for advancing research in the CAD sketch domain.

![alt text](assets/cpt_figure.png "Examples of Constraint Preservint Transformations (CPTs) of CAD sketches.")

## Constraint Preserving Transformations (CPTs)

Our proposed *Constraint Preserving Transformations (CPTs)*, is a novel augmentation strategy particularly tailored for CAD sketches. CPTs leverage the existing _geometric constraints_ within CAD sketches to generate plausible variations of the original design. 

A random local perturbation, such as the translation of a sketch point, is automatically applied to the CAD sketch. Due to the constraints associated with the manipulated point, this local change cascades across the sketch, modifying the parameterization of all connected primitives. The augmentation process is enabled via integration with the [FreeCAD Python API](https://wiki.freecad.org/FreeCAD_API). 

![alt text](assets/cpt_mechanism.png "The CPT augmentation Strategy")

## Setup
Clone the repository and create the environment used by the dataset loader and the [demo notebook](show_cpts.ipynb):

```
git clone https://github.com/cvi2snt/CPTSketchGraphs.git
cd CPTSketchGraphs
conda create --name cptsketchgraphs python=3.10
conda activate cptsketchgraphs
pip install -r requirements.txt
```

Run the code below and the notebook from the repository root, so that `cptsketchgraphs.py` and the bundled `SketchGraphs/sketchgraphs` package can be imported.

## CPTSketchGraphs Dataset
The dataset is hosted on the Hugging Face Hub at [CVI2-UniLU/CPTSketchGraphs](https://huggingface.co/datasets/CVI2-UniLU/CPTSketchGraphs), split into ~1 GB shards by sketch index. Load it with the `CPTSketchGraphs` class, which downloads only the shards you touch:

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

data.download_all()               # optional: fetch all 19 shards (~18 GB) up front
```

`data[i]` is sketch number `i` (0 to `len(data) - 1`) and returns its 50 CPTs. Sketches are numbered as in the filtered SketchGraphs sequences (`sg_filtered_unique.npy`, see below), so `data[i]` holds the CPTs of sketch `i` in that file.

To download everything from the command line instead:

```
hf download CVI2-UniLU/CPTSketchGraphs --repo-type dataset --local-dir data/cptsketchgraphs
```

and load it with `CPTSketchGraphs("data/cptsketchgraphs")`.


The CPTs shared in this work are derived from CAD sketches from the [SketchGraphs](https://github.com/PrincetonLIPS/SketchGraphs/tree/master) dataset. We use the preprocessing as in [Vitruvion](https://github.com/PrincetonLIPS/vitruvion/tree/main). For effective visualization of both CPTs and original CAD sketches, the user can optionally download the filtered sequences in `sg_filtered_unique.npy` as described [here](https://github.com/PrincetonLIPS/vitruvion/tree/main?tab=readme-ov-file#data).

You can visualize CPTs using our [demo notebook](show_cpts.ipynb).


## Citation
If you use this dataset in your research, please cite:

```
@inproceedings{davinci2024,
    title={DAVINCI: A Single-Stage Architecture for Constrained CAD Sketch Inference},
    author={Ahmet Serdar Karadeniz and Dimitrios Mallis and Nesryne Mejri and Kseniya Cherenkova and Anis Kacem and Djamila Aouada},
    booktitle={British Machine Vision Conference},
    year={2024}
  }
```