from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from mesh_fit import load_obj, summarize, vertex_errors


SAMPLES = Path(__file__).resolve().parents[1] / "samples"


class MeshFitTests(unittest.TestCase):
    def test_known_offsets(self):
        reference = load_obj(SAMPLES / "reference.obj")
        errors = vertex_errors(reference, load_obj(SAMPLES / "fitted.obj"))
        self.assertEqual(errors, [0.0] * 4 + [0.2, 0.1] + [0.0] * 3)
        report = summarize(errors)
        self.assertEqual(report["vertex_count"], 9)
        self.assertEqual(report["worst_vertex"], 5)
        self.assertAlmostEqual(report["mean_error"], 0.3 / 9)
        self.assertAlmostEqual(report["rmse"], (0.05 / 9) ** 0.5)
        self.assertAlmostEqual(report["p95_nearest_rank"], 0.2)
        self.assertAlmostEqual(report["max_error"], 0.2)

    def test_identity(self):
        reference = load_obj(SAMPLES / "reference.obj")
        self.assertEqual(vertex_errors(reference, reference), [0.0] * 9)

    def test_topology_mismatch(self):
        reference = load_obj(SAMPLES / "reference.obj")
        fitted = load_obj(SAMPLES / "reversed-face.obj")
        self.assertEqual(reference.vertices, fitted.vertices)
        self.assertEqual(reference.faces[1:], fitted.faces[1:])
        self.assertEqual(fitted.faces[0], (1, 5, 2))
        with self.assertRaisesRegex(ValueError, "topology differs"):
            vertex_errors(reference, fitted)

    def test_invalid_and_relative_indices(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test.obj"
            vertices = "v 0 0 0\nv 0 1 0\nv 1 0 0\n"
            path.write_text(vertices + "f -3 -2 -1\n", encoding="utf-8")
            self.assertEqual(load_obj(path).faces, [(1, 2, 3)])
            path.write_text(vertices + "f 1 2 4\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing vertex"):
                load_obj(path)


if __name__ == "__main__":
    unittest.main()
