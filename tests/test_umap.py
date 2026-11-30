import unittest

import numpy as np
from scipy import sparse
from sklearn.datasets import make_swiss_roll
from sklearn.manifold import trustworthiness

from src.umap import UMAP, _local_memberships, fuzzy_graph


class UMAPTests(unittest.TestCase):
    def test_local_connectivity_and_target_mass_with_tied_neighbors(self):
        distances = np.array([[1., 2., 3., 4.], [0., 0., 1., 2.], [0., 0., 0., 0.]])
        weights, rho, sigma = _local_memberships(distances)
        np.testing.assert_array_equal(rho, [1, 1, 0])
        self.assertTrue((sigma > 0).all() and np.isfinite(weights).all())
        self.assertAlmostEqual(weights[0].sum(), np.log2(4))
        self.assertTrue((np.diff(weights, axis=1) <= 0).all())
        np.testing.assert_array_equal(weights[1, :3], [1, 1, 1])
        np.testing.assert_array_equal(weights[2], [1, 1, 1, 1])

    def test_graph_is_sparse_symmetric_and_uses_fuzzy_union(self):
        data = np.array([[0.], [1.], [3.], [6.], [10.], [15.]])
        graph = fuzzy_graph(data, 3)
        self.assertTrue(sparse.isspmatrix_csr(graph))
        self.assertEqual(graph.shape, (6, 6))
        self.assertLessEqual(graph.nnz, 2 * 3 * len(data))
        self.assertEqual((graph != graph.T).nnz, 0)
        self.assertFalse(graph.diagonal().any())
        self.assertTrue(((graph.data > 0) & (graph.data <= 1)).all())
        self.assertEqual(graph[0, 1], 1)
        self.assertEqual(graph[0, 5], 0)
        a = _local_memberships(np.array([[1., 3., 6.]]))[0][0, 1]
        b = _local_memberships(np.array([[2., 3., 3.]]))[0][0, 1]
        self.assertAlmostEqual(graph[0, 2], a + b - a*b)

    def test_embedding_is_seeded_finite_and_preserves_neighborhoods(self):
        data, _ = make_swiss_roll(n_samples=350, noise=.02, random_state=42)
        model = UMAP(epochs=80, seed=42)
        first = model.fit_transform(data)
        second = UMAP(epochs=80, seed=42).fit_transform(data)
        self.assertEqual(first.shape, (350, 2))
        self.assertTrue(np.isfinite(first).all())
        np.testing.assert_allclose(first, second, atol=1e-10)
        self.assertEqual(model.initialization_, 'spectral')
        self.assertGreater(trustworthiness(data, first, n_neighbors=10), .95)

    def test_disconnected_graph_with_duplicate_points(self):
        data = np.repeat([[0., 0.], [100., 100.]], 5, axis=0)
        model = UMAP(n_neighbors=3, epochs=10, seed=42)
        layout = model.fit_transform(data)
        self.assertEqual(model.initialization_, 'random')
        self.assertTrue(np.isfinite(layout).all())
        with self.assertRaises(ValueError):
            UMAP(n_neighbors=10).fit_transform(data)
