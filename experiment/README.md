# How much local detail survives mesh compression?

A model can reconstruct the overall shape of a surface and miss most of a small feature. I wanted to measure that loss separately from the average error across the grid.

I fitted a linear shape model to 128 generated surfaces. On 32 unseen smooth surfaces, ten principal components reduced the mean vertex error from **0.0943** with the training mean to **0.0059**. Then I added a narrow bump to each test surface. Mean error rose to **0.0091**, but the model recovered only **10.0% of the added height** at the center on average.

![The first test surface has a narrow peak. The ten-component fit misses the top by 0.1935 grid units. Most of the error map remains dark.](results.svg)

*The first test pair, with the bump added. The dashed line across the map marks the cut shown on the left. The gap of 0.1935 is the absolute error on this example. The table below summarizes all 32 pairs.*

## A paired test

Each sample is a 33 × 33 grid on the square from −1 to 1 on each axis. I kept the horizontal coordinates and the 1,024 quadrilateral faces fixed. The 1,089 heights vary. A common dome and twelve broad Gaussian functions with random coefficients produce the smooth surfaces.

1. **Fit.** I used principal component analysis (PCA) on the centered training heights. The zero-component baseline returns the mean training surface for every input.
2. **Reconstruct.** I projected each held-out surface onto the first 2, 6 or 10 components and transformed it back into grid coordinates. The encoder sees the entire test surface. Only the training set determines the mean and basis.
3. **Stress the model.** I made a second copy of each test surface and added a Gaussian bump of height 0.22 and width σ = 0.09 at a randomly selected interior vertex. The training functions use σ = 0.42. I kept the fitted model fixed.
4. **Measure the change.** At the bump center I subtracted the reconstruction of the original from the reconstruction of the altered surface, then divided by 0.22. This paired difference removes the model’s existing bias at that vertex.

## Measurements

| Components | Smooth mean | Smooth peak | With bump, mean | With bump, peak | Added height retained |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.0943 | 0.2465 | 0.0952 | 0.2821 | 0.0% |
| 2 | 0.0587 | 0.1687 | 0.0597 | 0.2210 | 3.8% |
| 6 | 0.0243 | 0.0746 | 0.0257 | 0.1927 | 7.2% |
| 10 | 0.0059 | 0.0177 | 0.0091 | 0.1958 | 10.0% |

The [mesh comparison tool](../mesh_fit.py) measures Euclidean distances between corresponding vertices. Mean and peak are the average and largest distance on each surface, in grid units. Each column averages its per-surface measurement over the same 32 test cases.

**Six or ten components?** On the altered surfaces, four extra components cut mean error from 0.0257 to 0.0091. Yet the average peak error increased slightly. PCA minimizes squared error across the grid. It has little incentive to reserve capacity for a narrow feature absent from the training examples. For an application where that feature matters, I would inspect an error map and track feature retention alongside the overall score.

These measurements describe one fixed synthetic split and one choice of bump width. They isolate a compression failure on aligned surfaces. They say nothing about performance on real scans, other models or prediction from external data.

## Reproduce the results

Run from the repository root with Python 3.10 or later and NumPy. The recorded run used NumPy 2.2.6. No external data or GPU is required.

```sh
python -m pip install numpy
python experiment/reconstruct.py --output run
python experiment/checks.py
```

The [experiment](reconstruct.py) uses seeds 101, 202 and 303 for training, test surfaces and bump locations respectively. It prints the table and writes `run/errors.csv` and `run/results.svg`. Compare against the [256 saved measurements](errors.csv) and [figure generator](figure.py). The [three checks](checks.py) cover projection, vertex correspondence and the reported results. The reconstruction script also verifies each measured displacement against the absolute height difference.

[Back to the OBJ comparison tool](../README.md)
