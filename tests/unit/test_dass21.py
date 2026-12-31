"""DASS21 severity thresholds."""
import unittest

from app.core.domain.entities import classify_severity


class ClassifySeverityTest(unittest.TestCase):
    def test_boundaries(self) -> None:
        for score, expected in [
            (20, "normal"), (21, "mild"), (40, "mild"), (41, "moderate"), (60, "moderate"),
            (61, "severe"), (80, "severe"), (81, "extremely severe"),
        ]:
            with self.subTest(score=score):
                self.assertEqual(classify_severity(score), expected)


if __name__ == "__main__":
    unittest.main()
