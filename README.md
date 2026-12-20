# Mesh Fit Diagnostics

**3D reconstruction in Python · A reproducible test on synthetic surfaces**

[See how corresponding points and surface errors work](https://me-au.github.io/engineering-case-studies/story-geomorph.html#mesh-lab). The illustration uses invented geometry. The experiment below measures error on a separate set of generated surfaces.

Adding four principal components reduced average reconstruction error on **all 32 synthetic test surfaces**. On **17 of them**, the worst vertex error grew. If I had selected the model using average error alone, I would have missed the regions where the fit got worse.

I built tools for [GeMorph’s 3D facial research](https://github.com/Me-AU/GeMorph/blob/main/RESEARCH.md) to locate the regions where a reconstruction lost detail. This standalone Python tool compares aligned OBJ meshes with corresponding vertices. Use the summary to compare fits, then export the per-vertex CSV to locate the largest deviations. [Explore a synthetic surface](https://me-au.github.io/engineering-case-studies/geometry.html).

[![Python tests](https://github.com/Me-AU/mesh-fit-diagnostics/actions/workflows/tests.yml/badge.svg)](https://github.com/Me-AU/mesh-fit-diagnostics/actions/workflows/tests.yml)

**Why I built this test** · In [GeMorph’s DNA-to-Face study](https://github.com/Me-AU/GeMorph/blob/main/RESEARCH.md#what-our-team-studied), we had to separate the shape we started with from what the model learned about a person. Here I can isolate a simpler question on synthetic surfaces. When the model sees the shape, which details survive compression?

## A reconstruction experiment

I fitted a linear shape model on 128 generated surfaces and added a narrow bump to copies of 32 held-out shapes. I compared two reconstructions of each altered shape, one with six principal components and one with ten.

[![Cross-section through the first test mesh. The ten-component reconstruction misses the peak. The map shows the error concentrated in a small region.](experiment/results.svg)](experiment/README.md)

| Across the 32 altered surfaces | Six components | Ten components |
|---|---:|---:|
| Mean vertex error, grid units | 0.0257 | 0.0091 |
| Average of the maximum error on each surface, grid units | 0.1927 | 0.1958 |
| Mean added height retained at the bump’s center | 7.2% | 10.0% |

The ten-component model retained more of the added height on every surface. Even so, it recovered only a tenth of that height on average. If the feature matters, I would inspect where the error occurs before choosing a model on mean error alone.

<details>
<summary>Reproduce the 32 comparisons from the published CSV</summary>

Run this from the repository root with Python 3.10 or later. It reads [the recorded measurements](experiment/errors.csv) and pairs the altered shapes by sample ID.

~~~python
import csv

with open("experiment/errors.csv", newline="") as source:
    rows = {(row["sample"], row["rank"]): row
            for row in csv.DictReader(source) if row["group"] == "bump"}

samples = {sample for sample, rank in rows}
pairs = [(rows[sample, "6"], rows[sample, "10"]) for sample in samples]
print(len(pairs))                                               # 32
print(sum(float(b["mean"]) < float(a["mean"]) for a, b in pairs))  # 32
print(sum(float(b["peak"]) > float(a["peak"]) for a, b in pairs))  # 17
~~~

</details>

[Inspect the paired experiment, baseline and limitations](experiment/README.md) · [Read the Python implementation](experiment/reconstruct.py)

### A controlled displacement check

![A reference surface and its perturbed fit look similar at first glance. The bright spot on the error map identifies the displaced region.](assets/mesh-fit-preview.png)

*For this separate check I introduced a known offset on a 1,089-point synthetic surface. Its peak displacement is 0.22 and its mean is 0.013. The bright patch marks the points I moved. These values describe the input to the check.*

## Run it

The CLI needs Python 3.10 or later and the standard library. From the repository root, compare the nine-point fixtures below. They use a smaller grid than the figure so you can check the arithmetic yourself.

```sh
python mesh_fit.py samples/reference.obj samples/fitted.obj --csv errors.csv
```

| Vertex in the OBJ file | Displacement |
|---|---:|
| 5 | 0.20 |
| 6 | 0.10 |
| Other seven vertices | 0.00 each |

The mean is `(0.20 + 0.10) / 9 ≈ 0.0333`. The JSON summary also reports an RMSE of about `0.0745`, nearest-rank p95 of `0.20` and worst vertex `5`. The CSV preserves the one-based vertex order. All distances use the original coordinate units.

## Try a topology mismatch

[The mismatch fixture](samples/reversed-face.obj) has the same coordinates as the reference. Only the first face changes, from `1 2 5` to `1 5 2`.

```sh
python mesh_fit.py samples/reference.obj samples/reversed-face.obj
```

Expect exit code `1` and `ordered face topology differs`. Comparing only coordinates would produce a reassuring zero even though the first triangle's winding changed.

The tool checks vertex count and exact ordered face lists. There is a second question it cannot answer from those lists. Does vertex 5 refer to the same physical point on both surfaces? Establish that correspondence and align the frames and scale before interpreting displacement. Run `python -m unittest discover -s tests` to check the fixtures and OBJ index handling.

## Reproduce the figure

With NumPy and Matplotlib installed, run the following command. The generator checks the displacement at each vertex against the known perturbation before writing [the figure](assets/mesh-fit-preview.png).

```sh
python mesh-fit-preview.py
```

[Portfolio](https://github.com/Me-AU) · [Geometry work samples](https://github.com/Me-AU/Me-AU/blob/main/WORK-SAMPLES.md)
