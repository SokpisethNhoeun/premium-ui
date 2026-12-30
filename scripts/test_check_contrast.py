import unittest
from check_contrast import evaluate, rgb

class ContrastTest(unittest.TestCase):
    def pair(self, fg, bg, size=14, bold=False):
        return evaluate(dict(foreground=fg, background=bg, font_size_px=size, bold=bold))
    def test_equal_gray_fails(self):
        r=self.pair("#888", "#fff")
        self.assertFalse(r["pass"])
        self.assertAlmostEqual(r["ratio"], 3.544886, places=5)
    def test_safe_gray(self):
        self.assertTrue(self.pair("#606060", "#f7f7f7")["pass"])
    def test_large_text(self):
        self.assertTrue(self.pair("#888", "#fff", 24)["pass"])
        self.assertTrue(self.pair("#888", "#fff", 14*4/3, True)["pass"])
        self.assertFalse(self.pair("#888", "#fff", 18, True)["pass"])
    def test_no_rounding(self):
        self.assertFalse(self.pair("rgb(121,119,116)", "#fff")["pass"])
    def test_opaque_only(self):
        with self.assertRaises(ValueError):
            rgb("rgba(0,0,0,.5)")
        with self.assertRaises(ValueError):
            rgb("rgb(256,0,0)")
    def test_black_white(self):
        self.assertAlmostEqual(self.pair("#000", "#fff")["ratio"], 21)
    def test_bad_size(self):
        with self.assertRaises(ValueError):
            self.pair("#000", "#fff", float("nan"))

if __name__ == "__main__":
    unittest.main()
