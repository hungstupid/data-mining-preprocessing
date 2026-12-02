import unittest

import numpy as np

from src.text_duplicates import character_shingles, duplicate_components, near_duplicate_pairs
from src.text_representations import disjoint_text_fit_folds, paired_group_f1_interval


class TextDuplicateTests(unittest.TestCase):
    def test_exact_join_matches_brute_force_with_unseen_and_short_shingles(self):
        reference = ["abcdef", "abcdefghi", "abcdeXYZ", "longer document", "xy", "xx", ""]
        query = ["abcdef", "abcdefghi新", "abcdeZZZ", "longer documents", "xy", "y", "🚀🚀🚀🚀🚀", ""]
        for width in (2, 5):
            for threshold in (1.0, 0.90, 0.5):
                expected = {}
                for a, left in enumerate(reference):
                    for b, right in enumerate(query):
                        l_set = character_shingles(left, width=width)
                        r_set = character_shingles(right, width=width)
                        if l_set and r_set and len(l_set & r_set) / len(l_set | r_set) >= threshold:
                            expected[a, b] = len(l_set & r_set) / len(l_set | r_set)
                pairs = near_duplicate_pairs(reference, query, width=width, threshold=threshold)
                observed = {(a, b): score for a, b, score in pairs.itertuples(index=False, name=None)}
                self.assertEqual(observed, expected)

    def test_threshold_includes_exact_point_nine_and_counts_unknown_shingles_in_union(self):
        pairs = near_duplicate_pairs(["abcdefghi"], ["abcdefghij", "abcdefghijk"], width=1)
        self.assertEqual(list(pairs.itertuples(index=False, name=None)), [(0,0,0.9)])

    def test_components_purge_transitive_fitting_matches_without_changing_validation(self):
        docs = ["abcdefghi", "abcdefgXYZ", "defgXYZ", "other", ""]
        pairs = near_duplicate_pairs(docs, docs, width=2, threshold=0.4)
        groups = duplicate_components(len(docs), pairs)
        self.assertEqual(groups[0], groups[2])
        self.assertFalse(((pairs.reference_position == 0) & (pairs.query_position == 2)).any())
        (fitting, validation), = disjoint_text_fit_folds([(np.array([0,1,3,4]), np.array([2]))], groups)
        np.testing.assert_array_equal(fitting, [3,4])
        np.testing.assert_array_equal(validation, [2])

    def test_paired_bootstrap_samples_groups_and_repeats_for_same_seed(self):
        labels = ['a','a','b','b']
        groups = [0,0,1,1]
        baseline = ['b','b','a','a']
        np.testing.assert_array_equal(paired_group_f1_interval(labels, baseline, baseline, groups), [0,0])
        first = paired_group_f1_interval(labels, baseline, labels, groups)
        np.testing.assert_array_equal(first, [0.5,1])
        np.testing.assert_array_equal(first, paired_group_f1_interval(labels, baseline, labels, groups))
