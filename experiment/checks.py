"""Regression tests for the independent synthetic reconstruction experiment."""

import unittest

import numpy as np

import reconstruct as study


class ReconstructionChecks(unittest.TestCase):
    def test_mean_and_orthogonal_projection(self):
        model = study.fit(study.surfaces(101, 128))
        samples = study.surfaces(202, 32)
        np.testing.assert_allclose(study.project(samples, model, 0),
                                   np.broadcast_to(model[0], samples.shape))
        reduced = study.project(samples, model, 10)
        np.testing.assert_allclose(study.project(reduced, model, 10), reduced, atol=1e-12)
        np.testing.assert_allclose((samples - reduced) @ model[1][:10].T, 0, atol=1e-12)

    def test_correspondence_and_vertex_distance(self):
        z = np.zeros(study.N**2)
        point = z.copy()
        point[500] = 0.22
        delta = study.vertex_errors(study.mesh(z), study.mesh(point))
        self.assertEqual(study.summarize(delta)["worst_vertex"], 501)
        self.assertAlmostEqual(sum(delta), 0.22)

    def test_paired_effect_and_reported_results(self):
        rows, _ = study.measure()
        self.assertEqual(len(rows), 256)
        self.assertEqual(len({(r["sample"], r["rank"], r["group"]) for r in rows}), 256)
        figures = {(rank, group): (mean, peak, gain)
                   for rank, group, mean, peak, gain in study.summary(rows)}
        self.assertEqual(figures[0, "bump"][2], 0)
        self.assertEqual(round(figures[0, "smooth"][0], 4), 0.0943)
        self.assertEqual(round(figures[10, "smooth"][0], 4), 0.0059)
        mean, peak, gain = figures[10, "bump"]
        self.assertEqual((round(mean, 4), round(peak, 4), round(gain, 3)), (0.0091, 0.1958, 0.100))


if __name__ == "__main__":
    unittest.main()
