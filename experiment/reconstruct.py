"""Fit a linear shape model and measure the cost of missing a small feature."""

from pathlib import Path
import argparse
import csv
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mesh_fit import Mesh, summarize, vertex_errors


N = 33
AXIS = np.linspace(-1, 1, N)
X, Y = np.meshgrid(AXIS, AXIS)
FACES = [(a, a + 1, a + N + 1, a + N)
         for a in range(1, N * (N - 1) + 1) if a % N]
RANKS = (0, 2, 6, 10)
HEIGHT = 0.22


def gaussian(cx, cy, width):
    return np.exp(-((X - cx)**2 + (Y - cy)**2) / (2 * width**2))


def surfaces(seed, count):
    """Each row describes heights on the same registered grid."""
    atoms = np.stack([gaussian(x, y, 0.42).ravel()
                      for x in (-0.75, -0.25, 0.25, 0.75)
                      for y in (-0.65, 0, 0.65)])
    weights = np.random.default_rng(seed).normal(0, 0.10, (count, len(atoms)))
    return weights @ atoms + 0.28 * gaussian(0, 0, 0.62).ravel()


def fit(train):
    mean = train.mean(axis=0)
    _, _, components = np.linalg.svd(train - mean, full_matrices=False)
    return mean, components


def project(samples, model, rank):
    mean, components = model
    basis = components[:rank]
    return ((samples - mean) @ basis.T) @ basis + mean


def mesh(z):
    return Mesh(list(zip(X.ravel(), Y.ravel(), z)), FACES)


def measure():
    model = fit(surfaces(101, 128))
    smooth = surfaces(202, 32)
    # Choose patch locations on the grid, away from its edges.
    indices = np.random.default_rng(303).integers(7, N - 7, (len(smooth), 2))
    patch = np.stack([HEIGHT * gaussian(AXIS[i], AXIS[j], 0.09).ravel()
                      for i, j in indices])
    shifted = smooth + patch
    records = []
    for rank in RANKS:
        clean_fit = project(smooth, model, rank)
        patch_fit = project(shifted, model, rank)
        for group, actual, estimate in (("smooth", smooth, clean_fit),
                                        ("bump", shifted, patch_fit)):
            for n, (truth, pred) in enumerate(zip(actual, estimate)):
                errors = vertex_errors(mesh(truth), mesh(pred))
                stats = summarize(errors)
                np.testing.assert_allclose(errors, np.abs(truth - pred), atol=1e-12)
                i, j = indices[n]
                center = j * N + i
                gain = (patch_fit[n, center] - clean_fit[n, center]) / HEIGHT
                records.append(dict(group=group, sample=n+1, rank=rank,
                                    mean=stats["mean_error"], peak=stats["max_error"],
                                    retained=gain if group == "bump" else None))
                if rank == 10 and group == "bump" and n == 0:
                    example = truth.reshape(N, N), pred.reshape(N, N), j
    return records, example


def summary(records):
    table = []
    for rank in RANKS:
        for group in ("smooth", "bump"):
            batch = [r for r in records if r["rank"] == rank and r["group"] == group]
            assert len(batch) == 32
            mean = np.mean([r["mean"] for r in batch])
            peak = np.mean([r["peak"] for r in batch])
            gain = np.mean([r["retained"] for r in batch]) if group == "bump" else None
            table.append((rank, group, mean, peak, gain))
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write results.svg and per-surface errors.csv here")
    args = parser.parse_args()
    records, example = measure()
    table = summary(records)
    print("rank  group      mean    peak   retained")
    for rank, group, mean, peak, gain in table:
        pct = f"{gain:.1%}" if gain is not None else "    -"
        print(f"{rank:4}  {group:7}  {mean:.4f}  {peak:.4f}  {pct:>7}")
    if args.output:
        from figure import draw

        args.output.mkdir(parents=True, exist_ok=True)
        with (args.output / "errors.csv").open("w", newline="", encoding="utf8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            for row in records:
                writer.writerow({k: round(v, 8) if isinstance(v, float) else v
                                 for k, v in row.items()})
        (args.output / "results.svg").write_text(draw(*example), encoding="utf8")


if __name__ == "__main__":
    main()
