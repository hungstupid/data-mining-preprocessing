"""UMAP for exploratory layouts, following McInnes, Healy and Melville (2018)."""

import numpy as np
from scipy import sparse
from scipy.optimize import curve_fit
from scipy.sparse.csgraph import connected_components, laplacian
from scipy.sparse.linalg import ArpackNoConvergence, eigsh
from sklearn import config_context
from sklearn.neighbors import NearestNeighbors


def _local_memberships(distances):
    """Calibrate each local metric to log2(k) membership mass when ties permit."""
    k = distances.shape[1]
    rho = np.min(np.where(distances > 0, distances, np.inf), axis=1)
    rho[~np.isfinite(rho)] = 0
    offsets = np.maximum(distances - rho[:, None], 0)
    minimum = np.maximum(1e-3 * distances.mean(axis=1), np.finfo(float).tiny)
    lo = np.zeros(len(distances))
    hi = np.maximum(k * offsets.max(axis=1), minimum)
    target = np.log2(k)
    for _ in range(48):
        sigma = (lo + hi) / 2
        # Tied nearest neighbors can already exceed the target mass at sigma → 0.
        with np.errstate(over="ignore"):
            mass = np.exp(-offsets / sigma[:, None]).sum(axis=1)
        below_target = mass < target
        lo = np.where(below_target, sigma, lo)
        hi = np.where(below_target, hi, sigma)
    sigma = np.maximum((lo + hi) / 2, minimum)
    return np.exp(-offsets / sigma[:, None]), rho, sigma


def fuzzy_graph(data, n_neighbors):
    """Find exact Euclidean neighbors and return their symmetric sparse fuzzy union."""
    if not 3 <= n_neighbors < len(data):
        raise ValueError("n_neighbors must be at least three and smaller than the dataset")
    with config_context(working_memory=64):
        search = NearestNeighbors(n_neighbors=n_neighbors, metric="euclidean", n_jobs=1).fit(data)
        distances, neighbors = search.kneighbors()  # A training row is excluded from its own list.
    memberships, _, _ = _local_memberships(distances)
    n_rows = len(distances)
    row_ids = np.repeat(np.arange(n_rows), n_neighbors)
    local = sparse.csr_matrix(
        (memberships.ravel(), (row_ids, neighbors.ravel())), shape=(n_rows, n_rows),
    )
    reverse = local.T.tocsr()
    graph = local + reverse - local.multiply(reverse)
    graph.eliminate_zeros()
    graph.sort_indices()
    return graph


def _curve(distance, a, b):
    return 1 / (1 + a * distance ** (2 * b))


def _initial_layout(graph, n_components, rng):
    if connected_components(graph, directed=False, return_labels=False) == 1:
        try:
            values, vectors = eigsh(
                laplacian(graph, normed=True).tocsr(), k=n_components + 1,
                which="SA", v0=rng.normal(size=graph.shape[0]),
            )
            layout = vectors[:, np.argsort(values)[1:]]
            layout = 10 * layout / np.max(np.abs(layout))
            return layout + rng.normal(0, 1e-4, size=layout.shape), "spectral"
        except ArpackNoConvergence:
            pass
    # A randomized layout also handles disconnected graphs and repeated zero eigenvalues.
    return rng.uniform(-10, 10, size=(graph.shape[0], n_components)), "random"


def _layout_gradient(delta, a, b, *, negative):
    """Gradient of log(q) or log(1-q) with respect to the anchor coordinates."""
    squared = np.sum(delta * delta, axis=-1)
    q = 1 / (1 + a * squared ** b)
    if negative:
        coefficient = 2 * b * q / (0.001 + squared)
    else:
        coefficient = -2 * b * (1 - q) / np.maximum(squared, 1e-12)
    return np.clip(coefficient[..., None] * delta, -4, 4)


def _optimize(layout, graph, a, b, *, epochs, negative_rate, rng):
    edges = graph.tocoo()
    batch_size = 256
    for epoch in range(epochs):
        rate = 1 - epoch / epochs
        active = np.flatnonzero(rng.random(edges.nnz) < edges.data)
        rng.shuffle(active)
        for start in range(0, len(active), batch_size):
            edge_ids = active[start : start + batch_size]
            anchor, neighbor = edges.row[edge_ids], edges.col[edge_ids]
            noise = rng.integers(len(layout) - 1, size=(len(anchor), negative_rate))
            noise += noise >= anchor[:, None]  # Uniform draws over other vertices.
            origin = layout[anchor]
            attraction = _layout_gradient(origin - layout[neighbor], a, b, negative=False)
            repulsion = _layout_gradient(origin[:, None] - layout[noise], a, b, negative=True)
            # Both edge directions are in the sparse graph. Each draw moves its anchor.
            np.add.at(layout, anchor, rate * (attraction + repulsion.sum(axis=1)))
    layout -= layout.mean(axis=0)


class UMAP:
    """Fit an unsupervised in-sample UMAP layout with bounded-memory stochastic updates."""

    def __init__(self, *, n_neighbors=15, n_components=2, min_dist=0.1, spread=1.0,
                 epochs=200, negative_rate=5, seed=42):
        if not 0 <= min_dist <= spread or spread <= 0:
            raise ValueError("Require 0 <= min_dist <= spread and positive spread")
        if min(n_components, epochs, negative_rate) < 1:
            raise ValueError("Layout dimension, epochs and negative rate must be positive")
        self.n_neighbors = n_neighbors
        self.n_components = n_components
        self.min_dist = min_dist
        self.spread = spread
        self.epochs = epochs
        self.negative_rate = negative_rate
        self.seed = seed

    def fit_transform(self, data):
        if self.n_components + 1 >= len(data):
            raise ValueError("The number of rows must exceed n_components + 1")
        graph = fuzzy_graph(data, self.n_neighbors)
        distances = np.linspace(0, 3 * self.spread, 300)
        desired = np.exp(-np.maximum(distances - self.min_dist, 0) / self.spread)
        (a, b), _ = curve_fit(_curve, distances, desired, bounds=(1e-8, np.inf))
        rng = np.random.default_rng(self.seed)
        layout, initialization = _initial_layout(graph, self.n_components, rng)
        _optimize(layout, graph, a, b, epochs=self.epochs, negative_rate=self.negative_rate, rng=rng)
        if not np.isfinite(layout).all():
            raise FloatingPointError("UMAP generated non-finite coordinates")
        self.graph_, self.a_, self.b_ = graph, a, b
        self.initialization_ = initialization
        return layout
