"""Layout a deterministic word cloud using actual Matplotlib text extents."""

import matplotlib as mpl
import numpy as np


def draw_word_cloud(ax, frequencies, *, max_words=150, seed=42, max_attempts=2400):
    """Draw positive-frequency entries and return (placed artists, unplaced words).

    Size the axes before calling this function so the measured aspect ratio is final.
    Entries beyond max_words are outside the requested layout, not failed placements.
    """
    if max_words < 0 or max_attempts < 1:
        raise ValueError("Word limit must be nonnegative and placement attempts positive")
    words = sorted(
        ((word, count) for word, count in frequencies.items() if count > 0),
        key=lambda item: (-item[1], item[0]),
    )[:max_words]
    ax.set_axis_off()
    if not words:
        return [], []

    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    width, height = ax.get_window_extent(renderer).size
    origin = np.tile(ax.transAxes.transform((0.5, 0.5)), 2)
    scale = np.array([width, height, width, height])
    padding = (1.7 * fig.dpi / 72) / scale * np.array([-1, -1, 1, 1])

    rng = np.random.default_rng(seed)
    # Golden-angle steps spread the candidates over the frame, starting at the center.
    angles = rng.uniform(0, 2 * np.pi) + np.arange(max_attempts) * np.pi * (3 - np.sqrt(5))
    radii = np.sqrt(np.linspace(0, 0.5, max_attempts))
    centers = 0.5 + radii[:, None] * np.column_stack((np.cos(angles), np.sin(angles)))
    positions = np.tile(centers, (1, 2))
    occupied = np.empty((len(words), 4))
    placed, unplaced = [], []

    # Estimate the packing density from rendered glyphs before fixing the font sizes.
    artists = []
    nominal_area = 0.0
    for word, count in words:
        weight = np.sqrt(count / words[0][1])
        artist = ax.text(
            0.5, 0.5, word, ha="center", va="center", transform=ax.transAxes,
            color=mpl.colormaps["viridis"](0.60 - 0.45 * weight), fontsize=11 + 58 * weight,
            weight="bold" if weight >= 0.4 else "normal", parse_math=False, usetex=False,
        )
        artists.append(artist)
        nominal_area += artist.get_window_extent(renderer).size.prod()

    fit_scale = min(1, np.sqrt(0.50 * width * height / max(nominal_area, 1)))
    for artist in artists:
        word = artist.get_text()
        size = max(10, fit_scale * artist.get_fontsize())
        for font_size in (size, max(10, 0.80 * size)):
            artist.set_fontsize(font_size)
            extent = np.asarray(artist.get_window_extent(renderer).extents)
            boxes = positions + (extent - origin) / scale + padding
            fits = (boxes[:, :2] >= 0).all(axis=1) & (boxes[:, 2:] <= 1).all(axis=1)
            choices = np.flatnonzero(fits)
            candidates = boxes[choices, None, :]
            used = occupied[None, : len(placed), :]
            overlaps = (candidates[:, :, :2] < used[:, :, 2:]).all(axis=2) & (
                candidates[:, :, 2:] > used[:, :, :2]
            ).all(axis=2)
            available = choices[~overlaps.any(axis=1)]
            if len(available):
                choice = available[0]
                occupied[len(placed)] = boxes[choice]
                artist.set_position(centers[choice])
                placed.append(artist)
                break
        else:
            artist.remove()
            unplaced.append(word)
    return placed, unplaced
