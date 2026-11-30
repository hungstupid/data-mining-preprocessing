import unittest

import numpy as np

from src.text_representations import mean_word_vectors
from src.word2vec import CBOWWord2Vec, _contexts, _loss_and_gradients, _negative_samples, _sgd_step, build_vocabulary


class Word2VecTests(unittest.TestCase):
    def test_count_threshold_and_deterministic_vocabulary_order(self):
        vocabulary, counts = build_vocabulary([['b', 'a', 'b'], [], ['a', 'c', 'b', 'z', 'z']], 2)
        self.assertEqual(list(vocabulary.items()), [('b', 0), ('a', 1), ('z', 2)])
        np.testing.assert_array_equal(counts, [3, 2, 2])

    def test_context_respects_local_radius_document_edges_and_repeated_tokens(self):
        tokens = np.array([10, 10, 12, 13, 20, 21])
        documents = np.array([0, 0, 0, 0, 1, 1])
        centers, radii, offsets = np.array([0, 2, 3, 4]), np.array([2, 2, 1, 2]), np.array([-2, -1, 1, 2])
        expected = [[-1, -1, 10, 12], [10, 10, 13, -1], [-1, 12, -1, -1], [-1, -1, 21, -1]]
        np.testing.assert_array_equal(_contexts(tokens, documents, centers, radii, offsets), expected)

    def test_noise_distribution_is_power_unigram_conditioned_on_excluding_target(self):
        weights = np.array([1, 3, 17, 71], dtype=float) ** 0.75
        targets = np.repeat(np.arange(4), 10000)
        samples = _negative_samples(targets, np.r_[0, weights.cumsum()], 5, np.random.default_rng(42))
        self.assertEqual(samples.shape, (40000, 5))
        self.assertFalse((samples == targets[:, None]).any())
        self.assertTrue((samples[:, 0] == samples[:, 1]).any())
        for target in range(4):
            expected = weights.copy()
            expected[target] = 0
            empirical = np.bincount(samples[targets == target].ravel(), minlength=4) / 50000
            np.testing.assert_allclose(empirical, expected / expected.sum(), atol=0.008)

    def test_finite_difference_gradient_matches_actual_sgd_with_repeats(self):
        rng = np.random.default_rng(3)
        inputs, outputs = rng.normal(size=(2, 4, 3))
        contexts = np.array([[0, 1, 0], [2, 0, -1]])
        samples = np.array([[2, 1, 1], [0, 2, 1]])

        def loss():
            hidden = np.array([inputs[row[row >= 0]].mean(axis=0) for row in contexts])
            scores = (hidden[:, None, :] * outputs[samples]).sum(axis=2)
            return np.logaddexp(0, -scores[:, 0]).sum() + np.logaddexp(0, scores[:, 1:]).sum()

        numerics = []
        epsilon = 1e-6
        for weights in (inputs, outputs):
            numeric = np.zeros_like(weights)
            for index in np.ndindex(weights.shape):
                value = weights[index]
                weights[index] = value + epsilon
                above = loss()
                weights[index] = value - epsilon
                below = loss()
                weights[index] = value
                numeric[index] = (above - below) / (2 * epsilon)
            numerics.append(numeric)

        new_inputs, new_outputs = inputs.copy(), outputs.copy()
        step = 0.03
        self.assertAlmostEqual(_sgd_step(new_inputs, new_outputs, contexts, samples, step), loss())
        np.testing.assert_allclose((inputs - new_inputs) / step, numerics[0], atol=2e-9)
        np.testing.assert_allclose((outputs - new_outputs) / step, numerics[1], atol=2e-9)

    def test_duplicate_negative_contributions_are_summed_at_zero_logits(self):
        inputs = np.array([[2., 0.], [1., 3.], [0., 0.]])
        outputs = np.zeros_like(inputs)
        loss = _sgd_step(inputs, outputs, np.array([[0, 0, 1]]), np.array([[2, 1, 1]]), 1.)
        np.testing.assert_allclose(outputs, [[0, 0], [-5 / 3, -1], [5 / 6, .5]])
        self.assertAlmostEqual(loss, 3 * np.log(2))

    def test_logistic_loss_and_gradients_remain_finite_for_large_logits(self):
        inputs = np.array([[1000.], [-1000.]])
        outputs = np.array([[-1000.], [1000.]])
        loss, input_grad, output_grad = _loss_and_gradients(inputs, outputs, np.array([[0]]), np.array([[0, 1]]))
        self.assertEqual(loss, 2e6)
        self.assertTrue(np.isfinite(input_grad).all() and np.isfinite(output_grad).all())

    def test_reproducible_training_reduces_loss_and_preserves_train_boundary(self):
        train = [['red', 'apple', 'fruit'], ['blue', 'water', 'clear']] * 150 + [['rare']]
        test = [['apple', 'test_only', 'test_only'], ['test_only'], [], ['apple', 'apple', 'clear']]
        kwargs = dict(vector_size=8, epochs=8, batch_size=32, sample=0, seed=42)
        first = CBOWWord2Vec(**kwargs).fit(train)
        second = CBOWWord2Vec(**kwargs).fit(iter(train))
        self.assertEqual(first.vocabulary_, second.vocabulary_)
        for name in ('input_embeddings_', 'output_embeddings_', 'loss_history_'):
            a, b = getattr(first, name), getattr(second, name)
            np.testing.assert_array_equal(a, b)
            self.assertTrue(np.isfinite(a).all())
        self.assertEqual(first.input_embeddings_.shape, (6, 8))
        self.assertEqual(first.output_embeddings_.shape, (6, 8))
        self.assertEqual(first.loss_history_.shape, (8,))
        self.assertLess(first.loss_history_[-1], 0.5 * first.loss_history_[0])
        self.assertNotIn('rare', first)
        self.assertNotIn('test_only', first)
        original_input = first.input_embeddings_.copy()
        original_output = first.output_embeddings_.copy()
        pooled, audit = mean_word_vectors(test, first)
        self.assertEqual(pooled.shape, (4, 8))
        np.testing.assert_allclose(pooled[0], first['apple'])
        np.testing.assert_array_equal(pooled[1:3], np.zeros((2, 8)))
        np.testing.assert_allclose(pooled[3], (2 * first['apple'] + first['clear']) / 3)
        self.assertEqual(audit['OOV_occurrences'], 3)
        self.assertEqual(audit['zero_documents'], 2)
        self.assertTrue(np.isfinite(pooled).all())
        self.assertNotIn('test_only', first)
        np.testing.assert_array_equal(first.input_embeddings_, original_input)
        np.testing.assert_array_equal(first.output_embeddings_, original_output)
        empty, audit = mean_word_vectors([[]], first)
        np.testing.assert_array_equal(empty, np.zeros((1, 8)))
        self.assertEqual((audit['token_occurrences'], audit['OOV_rate']), (0, 0.0))

    def test_training_requires_negative_candidates_and_a_context(self):
        with self.assertRaisesRegex(ValueError, 'at least two'):
            CBOWWord2Vec(sample=0).fit([[], ['one', 'one']])
        with self.assertRaisesRegex(ValueError, 'No training contexts'):
            CBOWWord2Vec(min_count=1, sample=0).fit([['one'], ['two']])
