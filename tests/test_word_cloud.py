from itertools import combinations
import unittest

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from src.word_cloud import draw_word_cloud


class WordCloudTests(unittest.TestCase):
    def axes(self):
        figure = Figure(figsize=(8, 4), dpi=100)
        FigureCanvasAgg(figure)
        return figure.subplots()

    def test_reproducible_order_position_and_fonts(self):
        frequencies = dict(book=100, story=48, paper=48, pages=26, learn=12)
        first, unplaced_first = draw_word_cloud(self.axes(), frequencies, seed=42)
        second, unplaced_second = draw_word_cloud(self.axes(), dict(reversed(list(frequencies.items()))), seed=42)

        def placements(artists):
            return [(text.get_text(), tuple(text.get_position()), text.get_fontsize(), text.get_color()) for text in artists]

        self.assertEqual(placements(first), placements(second))
        self.assertEqual(unplaced_first, unplaced_second)
        self.assertEqual([text.get_text() for text in first], ['book', 'paper', 'story', 'pages', 'learn'])
        self.assertGreater(first[0].get_fontsize(), first[-1].get_fontsize())

    def test_real_text_bounds_fit_without_overlap(self):
        ax = self.axes()
        frequencies = {f'mô tả {i}': 100 / (i + 1) for i in range(35)}
        placed, unplaced = draw_word_cloud(ax, frequencies, seed=13)
        ax.figure.canvas.draw()
        renderer = ax.figure.canvas.get_renderer()
        frame = ax.get_window_extent(renderer)
        boxes = [text.get_window_extent(renderer) for text in placed]
        self.assertEqual(len(placed) + len(unplaced), len(frequencies))
        self.assertGreaterEqual(len(placed), 30)
        for box in boxes:
            self.assertTrue(frame.contains(*box.min) and frame.contains(*box.max))
        self.assertFalse(any(a.overlaps(b) for a, b in combinations(boxes, 2)))

    def test_empty_frequencies_and_exhausted_search(self):
        ax = self.axes()
        self.assertEqual(draw_word_cloud(ax, {}), ([], []))
        self.assertEqual(len(ax.texts), 0)
        placed, unplaced = draw_word_cloud(ax, {'large': 100, 'smaller': 40, 'unused': 20},
                                           max_words=2, max_attempts=1)
        self.assertEqual([text.get_text() for text in placed], ['large'])
        self.assertEqual(unplaced, ['smaller'])
        self.assertEqual(len(ax.texts), 1)
