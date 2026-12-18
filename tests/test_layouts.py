import unittest
from types import SimpleNamespace
from src.layouts import layouts, bounds


class LayoutTest(unittest.TestCase):
    def test_coverage(self):
        for w, h in [(1366, 768), (1919, 1057), (2560, 1440)]:
            area = SimpleNamespace(x=-w, y=37, width=w, height=h)
            for name, slots in layouts:
                with self.subTest(name=name, width=w):
                    rects = [bounds(area, r) for r in slots]
                    self.assertEqual(sum(a * b for _, _, a, b in rects), w * h)
                    for n, (x, y, a, b) in enumerate(rects):
                        self.assertTrue(
                            -w <= x < x + a <= 0 and 37 <= y < y + b <= 37 + h
                        )
                        for i, j, c, d in rects[:n]:
                            self.assertTrue(
                                i + c <= x or x + a <= i or j + d <= y or y + b <= j
                            )
