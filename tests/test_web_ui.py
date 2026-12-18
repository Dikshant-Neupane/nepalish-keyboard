import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
HTML = (ROOT / "web/index.html").read_text()
JS = (ROOT / "web/app.js").read_text()


class CandidateKeys(unittest.TestCase):
    def test_equal_grid_tracks(self):
        self.assertIn("grid-template-columns: repeat(auto-fit, minmax(132px, 1fr))", HTML)
        self.assertIn("grid-template-columns: repeat(2, minmax(0, 1fr))", HTML)
        self.assertNotIn("flex: 1 1 132px", HTML)

    def test_in_use_is_a_label_row_not_inline_pseudo(self):
        self.assertNotIn('[aria-pressed="true"]::after', HTML)
        self.assertIn('" · in use"', JS)
        self.assertIn('grid-template-areas: "num word" "num src"', HTML)

    def test_no_stale_highlight_and_tab_returns_to_pressed(self):
        self.assertNotIn('classList.toggle("is-highlighted", i === 0)', JS)
        self.assertIn("clearCandidateHighlight", JS)
        self.assertIn('addEventListener("focusout"', JS)
        self.assertIn('addEventListener("mouseleave"', JS)
        self.assertIn("highlightCandidate(i, false, false)", JS)
        self.assertIn("pressedCandidateIndex", JS)


if __name__ == "__main__":
    unittest.main()
