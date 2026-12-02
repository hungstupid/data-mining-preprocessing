"""Bounded-memory exact Jaccard join on sets of character shingles."""

from fractions import Fraction
from functools import partial
from itertools import repeat

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.feature_extraction.text import CountVectorizer

DUPLICATE_THRESHOLD = 0.90
SHINGLE_WIDTH = 5


def character_shingles(text, *, width=SHINGLE_WIDTH):
    """Represent short nonempty strings by the whole string, and blanks by no shingles."""
    if not text:
        return set()
    if len(text) < width:
        return {text}
    return {text[start : start + width] for start in range(len(text) - width + 1)}


def near_duplicate_pairs(reference, query, *, threshold=DUPLICATE_THRESHOLD, width=SHINGLE_WIDTH):
    """Return every nonempty pair meeting the Jaccard threshold, using positional IDs."""
    minimum = Fraction(str(threshold))
    if not 0 < minimum <= 1 or width < 1:
        raise ValueError("Use 0 < threshold <= 1 and a positive shingle width")
    numerator, denominator = minimum.numerator, minimum.denominator
    reference = list(reference)
    query = list(query)
    result_columns = {"reference_position": int, "query_position": int, "jaccard": float}
    if not any(reference) or not any(query):
        return pd.DataFrame(columns=result_columns).astype(result_columns)

    shingles_for = partial(character_shingles, width=width)
    vectorizer = CountVectorizer(analyzer=shingles_for, binary=True, dtype=np.int32)
    rows = vectorizer.fit_transform(reference).tocsr()
    postings = rows.tocsc()
    reference_sizes = np.diff(rows.indptr)
    posting_sizes = np.diff(postings.indptr)
    indicator = np.zeros(rows.shape[1], dtype=np.int32)
    vocabulary = vectorizer.vocabulary_
    pairs = []

    for query_position, text in enumerate(query):
        shingles = shingles_for(text)
        size = len(shingles)
        if not size:
            continue
        known = np.array(sorted(vocabulary[shingle] for shingle in shingles if shingle in vocabulary), dtype=np.intp)
        # A qualifying pair shares at least ceil(threshold * |query|) shingles.
        # Hence every prefix of length |query| - ceil(...) + 1 hits its postings.
        min_intersection = (numerator * size + denominator - 1) // denominator
        if len(known) < min_intersection:
            continue
        prefix_size = len(known) - min_intersection + 1
        rare_first = np.argsort(posting_sizes[known], kind="stable")[:prefix_size]
        prefix = known[rare_first]
        candidates = np.unique(np.concatenate([
            postings.indices[postings.indptr[col] : postings.indptr[col + 1]] for col in prefix
        ]))
        counts = reference_sizes[candidates]
        # Even identical smaller sets cannot exceed min(size, counts) / max(size, counts).
        valid_length = (counts >= min_intersection) & (counts <= denominator * size // numerator)
        candidates, counts = candidates[valid_length], counts[valid_length]
        if not len(candidates):
            continue

        indicator[known] = 1
        shared = (rows[candidates] @ indicator).astype(np.int64)
        indicator[known] = 0
        union = counts + size - shared
        matched = np.fromiter(
            (denominator * int(hit) >= numerator * int(total) for hit, total in zip(shared, union)),
            dtype=bool, count=len(shared),
        )
        pairs.extend(zip(candidates[matched], repeat(query_position), shared[matched] / union[matched]))

    return pd.DataFrame(pairs, columns=result_columns).astype(result_columns)


def duplicate_components(size, pairs):
    """Use connected components to keep chains of related documents together."""
    ends = (pairs["reference_position"].to_numpy(dtype=np.intp), pairs["query_position"].to_numpy(dtype=np.intp))
    graph = csr_matrix((np.ones(len(pairs), dtype=bool), ends), shape=(size, size))
    return connected_components(graph, directed=False, return_labels=True)[1]


def document_families(documents, *, exact_views=()):
    """Join Jaccard neighbors and equal inputs within each additional text view."""
    documents = list(documents)
    pairs = near_duplicate_pairs(documents, documents)
    pairs = pairs.loc[pairs.reference_position < pairs.query_position].reset_index(drop=True)
    positions = np.arange(len(documents))
    edges = [pairs[["reference_position", "query_position"]]]
    for view in exact_views:
        keys = pd.Series(view)
        if len(keys) != len(documents) or keys.isna().any():
            raise ValueError("Each text view needs one string per document")
        first = positions[~keys.duplicated().to_numpy()][pd.factorize(keys, sort=False)[0]]
        repeated = first != positions
        edges.append(pd.DataFrame({"reference_position": first[repeated],
                                   "query_position": positions[repeated]}))
    return duplicate_components(len(documents), pd.concat(edges, ignore_index=True)), pairs
