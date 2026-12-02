"""NumPy CBOW with negative sampling and bounded mini-batch SGD."""

from collections import Counter
from itertools import chain

import numpy as np


def build_vocabulary(documents, min_count):
    """Count token occurrences and assign IDs in frequency, then lexical, order."""
    counts = Counter(chain.from_iterable(documents))
    words = sorted(
        (word for word, count in counts.items() if count >= min_count),
        key=lambda word: (-counts[word], word),
    )
    return {word: i for i, word in enumerate(words)}, np.array([counts[word] for word in words])


def _contexts(tokens, document_ids, centers, radii, offsets):
    """Collect neighbors up to each center's radius. A -1 denotes an unused slot."""
    positions = centers[:, None] + offsets
    clipped = positions.clip(0, len(tokens) - 1)
    valid = (
        (positions == clipped)
        & (document_ids[clipped] == document_ids[centers, None])
        & (np.abs(offsets) <= radii[:, None])
    )
    return np.where(valid, tokens[clipped], -1)


def _negative_samples(targets, cumulative, n_samples, rng):
    """Inverse CDF sampling after removing each target's interval, with replacement."""
    lower, upper = cumulative[targets, None], cumulative[targets + 1, None]
    remaining = cumulative[-1] - (upper - lower)
    positions = rng.random((len(targets), n_samples)) * remaining
    positions = np.minimum(positions, np.nextafter(remaining, 0))
    positions = np.where(positions < lower, positions, upper + (positions - lower))
    positions = np.minimum(positions, np.nextafter(cumulative[-1], 0))
    return np.searchsorted(cumulative[1:], positions, side="right")


def _loss_and_gradients(inputs, outputs, contexts, samples):
    """Return summed logistic loss and the derivatives for each embedding occurrence."""
    valid = contexts >= 0
    counts = valid.sum(axis=1).astype(inputs.dtype)
    context_weights = valid / counts[:, None]
    hidden = np.einsum("bc,bcd->bd", context_weights, inputs[contexts.clip(min=0)])
    output_vectors = outputs[samples]
    scores = np.einsum("bkd,bd->bk", output_vectors, hidden)
    signed_scores = scores.copy()
    signed_scores[:, 0] *= -1  # The positive target always occupies column zero.
    loss = np.logaddexp(0, signed_scores).sum(dtype=np.float64)
    errors = np.exp(-np.logaddexp(0, -signed_scores))
    errors[:, 0] *= -1
    input_grad = np.einsum("bk,bkd->bd", errors, output_vectors) / counts[:, None]
    output_grad = errors[:, :, None] * hidden[:, None, :]
    return loss, input_grad, output_grad


def _sgd_step(inputs, outputs, contexts, samples, step_size):
    loss, input_grad, output_grad = _loss_and_gradients(inputs, outputs, contexts, samples)
    rows, slots = np.nonzero(contexts >= 0)
    # Repeated IDs contribute once per occurrence, using the same pre-update weights.
    np.add.at(inputs, contexts[rows, slots], -step_size * input_grad[rows])
    np.add.at(outputs, samples.ravel(), -step_size * output_grad.reshape(-1, outputs.shape[1]))
    return loss


class CBOWWord2Vec:
    """Learn word vectors from training documents. Indexing returns input embeddings."""

    def __init__(
        self, *, vector_size=100, window=5, min_count=2, negative=5, epochs=10,
        seed=42, sample=1e-3, batch_size=128, learning_rate=0.025, min_learning_rate=0.0025,
    ):
        if min(vector_size, window, min_count, negative, epochs, batch_size) < 1:
            raise ValueError("Sizes, vocabulary threshold and epochs must be positive")
        if not 0 <= sample < 1 or not 0 < min_learning_rate <= learning_rate < np.inf:
            raise ValueError("Use a sample threshold in [0, 1) and positive learning rates")
        self.vector_size = vector_size
        self.window = window
        self.min_count = min_count
        self.negative = negative
        self.epochs = epochs
        self.seed = seed
        self.sample = sample
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.min_learning_rate = min_learning_rate

    def fit(self, documents):
        """Build the vocabulary and train using only the supplied documents."""
        documents = [tuple(document) for document in documents]
        vocabulary, counts = build_vocabulary(documents, self.min_count)
        if len(vocabulary) < 2:
            raise ValueError("Negative sampling requires at least two words after min_count")

        encoded = [
            np.fromiter((vocabulary[word] for word in document if word in vocabulary), dtype=np.int32)
            for document in documents
        ]
        tokens = np.concatenate(encoded)
        lengths = np.array([len(document) for document in encoded])
        document_ids = np.repeat(np.arange(len(encoded), dtype=np.int32), lengths)
        del documents, encoded

        noise = counts.astype(np.float64) ** 0.75
        cumulative = np.r_[0.0, noise.cumsum()]
        if self.sample:
            ratio = self.sample * counts.sum() / counts
            keep = np.minimum(1, np.sqrt(ratio) + ratio)

        rng = np.random.default_rng(self.seed)
        bound = 0.5 / self.vector_size
        inputs = rng.uniform(-bound, bound, (len(counts), self.vector_size)).astype(np.float32)
        outputs = np.zeros_like(inputs)
        offsets = np.r_[np.arange(-self.window, 0), np.arange(1, self.window + 1)]
        losses, examples = [], []
        rates = np.linspace(self.learning_rate, self.min_learning_rate, self.epochs).tolist()
        for rate in rates:
            if self.sample:
                retained = rng.random(len(tokens)) < keep[tokens]
                epoch_tokens, epoch_documents = tokens[retained], document_ids[retained]
            else:
                epoch_tokens, epoch_documents = tokens, document_ids
            order = rng.permutation(len(epoch_tokens))
            epoch_loss, epoch_examples = 0.0, 0
            for start in range(0, len(order), self.batch_size):
                centers = order[start : start + self.batch_size]
                radii = rng.integers(1, self.window + 1, size=len(centers))
                contexts = _contexts(epoch_tokens, epoch_documents, centers, radii, offsets)
                nonempty = (contexts >= 0).any(axis=1)
                targets = epoch_tokens[centers[nonempty]]
                if not len(targets):
                    continue
                negatives = _negative_samples(targets, cumulative, self.negative, rng)
                samples = np.column_stack((targets, negatives))
                epoch_loss += _sgd_step(inputs, outputs, contexts[nonempty], samples, rate)
                epoch_examples += len(targets)
            if not epoch_examples:
                raise ValueError("No training contexts after vocabulary filtering and subsampling")
            losses.append(epoch_loss / epoch_examples)
            examples.append(epoch_examples)

        if not (np.isfinite(inputs).all() and np.isfinite(outputs).all() and np.isfinite(losses).all()):
            raise FloatingPointError("Word2Vec generated non-finite vectors or training loss")
        self.vocabulary_ = vocabulary
        self.counts_ = counts
        self.noise_distribution_ = noise / cumulative[-1]
        self.input_embeddings_ = inputs
        self.output_embeddings_ = outputs
        self.loss_history_ = np.array(losses)
        self.examples_per_epoch_ = np.array(examples)
        return self

    def __contains__(self, word):
        return word in self.vocabulary_

    def __getitem__(self, word):
        return self.input_embeddings_[self.vocabulary_[word]]
