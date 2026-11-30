"""Small, testable representation diagnostics; experiment orchestration stays in Stage 04."""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import Normalizer, normalize
from sklearn.svm import LinearSVC
from sklearn.metrics import silhouette_score


def fixed_text_folds(labels, base_texts, *, n_splits=5, seed=42):
    """Exactly the Stage 03 recipe: grouping before any representation-specific change."""
    labels = np.asarray(labels)
    groups = pd.factorize(pd.Series(base_texts), sort=True)[0]
    if len(np.unique(groups)) < len(groups):
        splitter = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        folds = list(splitter.split(np.zeros(len(labels)), labels, groups))
    else:
        splitter = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        folds = list(splitter.split(np.zeros(len(labels)), labels))
    return folds, groups


def disjoint_text_fit_folds(folds, *text_keys):
    """Preserve validation indices and remove fitting rows duplicated in any input view.

    A key can be a string or a tuple of tokens. Use the same surviving fitting
    indices for every method in the comparison. No label or score enters the rule.
    """
    views = [list(keys) for keys in text_keys]
    filtered = []
    for fitting, validation in folds:
        keep = np.ones(len(fitting), dtype=bool)
        for view in views:
            validation_keys = {view[i] for i in validation}
            keep &= np.fromiter((view[i] not in validation_keys for i in fitting),
                                dtype=bool, count=len(fitting))
        filtered.append((fitting[keep], validation))
    return filtered


def paired_group_f1_interval(truth, baseline, candidate, group_ids, *, n_resamples=999, seed=42):
    """Percentile interval for candidate minus baseline macro F1, resampling whole groups."""
    truth, baseline, candidate, group_ids = map(np.asarray, (truth, baseline, candidate, group_ids))
    if (n_resamples < 1 or truth.ndim != 1 or not len(truth)
            or any(x.shape != truth.shape for x in (baseline, candidate, group_ids))):
        raise ValueError("Paired scores require aligned nonempty vectors and positive resamples")
    classes, labels = np.unique(truth, return_inverse=True)
    if not all(np.isin(prediction, classes).all() for prediction in (baseline, candidate)):
        raise ValueError("Predicted labels must occur in the assessment population")
    groups, group_index = np.unique(group_ids, return_inverse=True)

    # Store a confusion matrix for each group and estimator so both use the same sampled groups.
    counts = np.zeros((len(groups), 2, len(classes), len(classes)), dtype=np.int64)
    for j, prediction in enumerate((baseline, candidate)):
        np.add.at(counts[:, j], (group_index, labels, classes.searchsorted(prediction)), 1)

    rng = np.random.default_rng(seed)
    weights = rng.multinomial(len(groups), np.full(len(groups), 1 / len(groups)), size=n_resamples)
    confusion = (weights @ counts.reshape(len(groups), -1)).reshape(n_resamples, 2, len(classes), len(classes))
    true_positive = np.diagonal(confusion, axis1=-2, axis2=-1)
    denominator = confusion.sum(axis=-1) + confusion.sum(axis=-2)
    class_f1 = np.divide(2 * true_positive, denominator, out=np.zeros_like(denominator, dtype=float),
                         where=denominator != 0)
    differences = np.diff(class_f1.mean(axis=-1), axis=1).ravel()
    return np.quantile(differences, [.025, .975])


def word_vectorizer(*, tfidf=True, max_n=1, max_features=30000, min_df=2):
    """Space-joined lexical tokens; built-in WORD analyzer really constructs n-grams.

    A callable analyzer would bypass ngram_range. str.split retains single letters,
    numbers and apostrophized tokens without applying a second regex or lowercasing.
    """
    constructor = TfidfVectorizer if tfidf else CountVectorizer
    parameters = dict(analyzer="word", tokenizer=str.split, preprocessor=None,
                      token_pattern=None, lowercase=False, ngram_range=(1, max_n),
                      min_df=min_df, max_df=1.0, max_features=max_features, dtype=np.float64)
    if tfidf:
        parameters.update(sublinear_tf=True, use_idf=True, smooth_idf=True, norm="l2")
    return constructor(**parameters)


def linear_svm():
    return LinearSVC(C=1.0, dual=False, loss="squared_hinge", tol=1e-4,
                     max_iter=10000, random_state=42, class_weight=None)


def sparse_svm_pipeline(*, tfidf=True, max_n=1, max_features=30000, min_df=2):
    return Pipeline([
        ("vectorizer", word_vectorizer(tfidf=tfidf, max_n=max_n,
                                       max_features=max_features, min_df=min_df)),
        ("unit_norm", Normalizer(norm="l2")),
        ("classifier", linear_svm()),
    ])


def row_norms(matrix):
    if sparse.issparse(matrix):
        return np.sqrt(np.asarray(matrix.multiply(matrix).sum(axis=1)).ravel())
    return np.linalg.norm(np.asarray(matrix), axis=1)


def matrix_profile(matrix):
    """Stored CSR buffers or dense array bytes; explicit sparse zeros are not nonzeros."""
    rows, columns = matrix.shape
    if sparse.issparse(matrix):
        stored = matrix.tocsr(copy=False)
        nonzeros = int(stored.count_nonzero())
        nbytes = stored.data.nbytes + stored.indices.nbytes + stored.indptr.nbytes
        layout = "CSR"
    else:
        stored = np.asarray(matrix)
        nonzeros = int(np.count_nonzero(stored))
        nbytes = stored.nbytes
        layout = "dense"
    cells = rows * columns
    return dict(documents=rows, dimensions=columns, nnz=nonzeros,
                sparsity=1-nonzeros/cells if cells else np.nan,
                storage_bytes=int(nbytes), dense_equivalent_bytes=int(cells*stored.dtype.itemsize),
                zero_documents=int(np.count_nonzero(row_norms(stored)==0)), layout=layout)


def paired_cosines(matrix, pairs):
    """One dot product per sampled pair after L2 normalization; zero-vector cosine is 0."""
    unit = normalize(matrix, norm="l2", copy=True)
    indices = np.asarray(pairs, dtype=int)
    left, right = unit[indices[:, 0]], unit[indices[:, 1]]
    if sparse.issparse(unit):
        values = np.asarray(left.multiply(right).sum(axis=1)).ravel()
    else:
        values = np.einsum("ij,ij->i", left, right)
    return np.clip(values, -1, 1)


def sample_document_pairs(labels, *, same_per_class=600, different_per_class_pair=400, seed=42):
    """Unique unordered non-self pairs, equal quota per class / unordered class pair."""
    labels = np.asarray(labels)
    classes = np.unique(labels)
    positions = {label: np.flatnonzero(labels == label) for label in classes}
    rng = np.random.default_rng(seed)
    records = []
    for left_class, right_class in [(c,c) for c in classes] + list(combinations(classes,2)):
        same = left_class == right_class
        quota = same_per_class if same else different_per_class_pair
        left, right = positions[left_class], positions[right_class]
        available = len(left)*(len(left)-1)//2 if same else len(left)*len(right)
        if quota > available or quota < 0:
            raise ValueError("Pair quota exceeds distinct available pairs")
        selected = set()
        while len(selected) < quota:
            if same:
                a,b = rng.choice(left, size=2, replace=False)
            else:
                a,b = rng.choice(left), rng.choice(right)
            selected.add(tuple(sorted((int(a),int(b)))))
        for a,b in sorted(selected):
            records.append(dict(i=a,j=b,same_class=same,class_a=left_class,class_b=right_class))
    return pd.DataFrame(records, columns=["i","j","same_class","class_a","class_b"])


def balanced_subset(labels, *, per_class=300, seed=42):
    labels = np.asarray(labels)
    rng = np.random.default_rng(seed)
    selected = []
    for label in np.unique(labels):
        positions = np.flatnonzero(labels == label)
        if per_class > len(positions):
            raise ValueError("Subset quota exceeds class support")
        selected.extend(rng.choice(positions, size=per_class, replace=False).tolist())
    return np.sort(selected)


def mean_word_vectors(documents, vectors):
    """Average known token occurrences. Report zero rows and a zero OOV rate for zero tokens."""
    output = np.zeros((len(documents), vectors.vector_size), dtype=np.float32)
    total = unknown = 0
    for i,tokens in enumerate(documents):
        known = [token for token in tokens if token in vectors]
        total += len(tokens)
        unknown += len(tokens)-len(known)
        if known:
            output[i] = np.mean([vectors[token] for token in known], axis=0)
    return output, dict(token_occurrences=total, OOV_occurrences=unknown,
                        OOV_rate=unknown/total if total else 0.0,
                        zero_documents=int(np.count_nonzero(row_norms(output)==0)))


def frozen_sentence_vectors(model, texts, *, batch_size=32):
    """No fit/adaptation; empty strings explicitly receive zero vectors, with rows kept."""
    output = np.asarray(model.encode(list(texts), batch_size=batch_size,
        normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False), dtype=np.float32)
    empty = np.array([not text.strip() for text in texts])
    output[empty] = 0
    return output


def safe_silhouette(matrix, labels, *, metric="cosine", max_documents=2000):
    labels = np.asarray(labels)
    if matrix.shape[0] != len(labels):
        raise ValueError("Silhouette row/label mismatch")
    if len(labels) > max_documents:
        raise ValueError("Use the declared bounded silhouette subset, not the full corpus")
    unique = len(np.unique(labels))
    if not 2 <= unique < len(labels):
        return np.nan, "invalid_label_count"
    data = matrix.data if sparse.issparse(matrix) else np.asarray(matrix)
    if not np.isfinite(data).all():
        return np.nan, "nonfinite_values"
    if np.any(row_norms(matrix)==0):
        return np.nan, "zero_vectors"
    return float(silhouette_score(matrix, labels, metric=metric)), "ok"
