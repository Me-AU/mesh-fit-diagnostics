"""Measure displacement between corresponding vertices in two aligned OBJ meshes."""

import argparse
import csv
from dataclasses import dataclass
import json
from math import ceil, dist, isfinite, sqrt
from pathlib import Path
import sys


Point = tuple[float, float, float]


@dataclass
class Mesh:
    vertices: list[Point]
    faces: list[tuple[int, ...]]


def load_obj(path: Path) -> Mesh:
    vertices = []
    faces = []
    with path.open(encoding="utf-8-sig") as source:
        for line_number, line in enumerate(source, 1):
            fields = line.partition("#")[0].split()
            if not fields or fields[0] not in {"v", "f"}:
                continue
            try:
                if fields[0] == "v":
                    if len(fields) < 4:
                        raise ValueError("vertex requires three coordinates")
                    x, y, z = map(float, fields[1:4])
                    if not all(map(isfinite, (x, y, z))):
                        raise ValueError("vertex coordinates must be finite")
                    vertices.append((x, y, z))
                else:
                    if len(fields) < 4:
                        raise ValueError("face requires three or more vertices")
                    face = []
                    for field in fields[1:]:
                        index = int(field.split("/", 1)[0])
                        if index < 0:
                            index = len(vertices) + index + 1
                            if index < 1:
                                raise ValueError("negative face index is outside the available vertices")
                        if index == 0:
                            raise ValueError("OBJ face indices are one-based")
                        face.append(index)
                    faces.append(tuple(face))
            except ValueError as error:
                raise ValueError(f"{path.name}:{line_number}: {error}") from error
    if not vertices or not faces:
        raise ValueError(f"{path.name} needs vertices and faces")
    if any(index > len(vertices) for face in faces for index in face):
        raise ValueError(f"{path.name} has a face referencing a missing vertex")
    return Mesh(vertices, faces)


def vertex_errors(reference: Mesh, fit: Mesh) -> list[float]:
    if len(reference.vertices) != len(fit.vertices):
        raise ValueError("vertex counts differ")
    if reference.faces != fit.faces:
        raise ValueError("ordered face topology differs")
    errors = [dist(a, b) for a, b in zip(reference.vertices, fit.vertices)]
    if not all(map(isfinite, errors)):
        raise ValueError("displacement exceeded the finite floating-point range")
    return errors


def summarize(errors: list[float]) -> dict:
    count = len(errors)
    ordered = sorted(errors)
    maximum = ordered[-1]
    # Scaling avoids overflow when a finite distance is too large to square.
    scaled = [error / maximum for error in errors] if maximum else errors
    return {
        "vertex_count": count,
        "mean_error": maximum * (sum(scaled) / count),
        "rmse": maximum * sqrt(sum(value * value for value in scaled) / count),
        "p95_nearest_rank": ordered[ceil(0.95 * count) - 1],
        "max_error": maximum,
        "worst_vertex": errors.index(maximum) + 1,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("fitted", type=Path)
    parser.add_argument("--csv", type=Path, help="write per-vertex errors as a CSV")
    args = parser.parse_args()
    try:
        errors = vertex_errors(load_obj(args.reference), load_obj(args.fitted))
        report = summarize(errors)
        if args.csv is not None:
            if args.csv.resolve() in {args.reference.resolve(), args.fitted.resolve()}:
                raise ValueError("the CSV destination cannot overwrite an input mesh")
            with args.csv.open("w", newline="", encoding="utf-8") as destination:
                writer = csv.writer(destination)
                writer.writerow(("vertex_index", "euclidean_error"))
                writer.writerows(enumerate(errors, 1))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    json.dump(report, sys.stdout, indent=2, allow_nan=False)
    print()


if __name__ == "__main__":
    main()
