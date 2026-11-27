"""Structure tests, not automated Chinese linguistic quality grading."""
import json
from pathlib import Path
import unittest

FIXTURE = Path(__file__).parent / "fixtures" / "chinese-writing-cases.json"


class ChineseWritingCasesTest(unittest.TestCase):
    def test_fixture_is_well_formed_and_contains_protection_examples(self):
        cases = json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]
        self.assertGreaterEqual(len(cases), 10)
        ids = [x["id"] for x in cases]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({"rewrite", "keep", "review"}.issubset({x["decision"] for x in cases}))
        for row in cases:
            self.assertIn(row["category"], {"sentence-logic", "readability", "fidelity", "math", "terminology", "latex"})
            self.assertIn(row["decision"], {"rewrite", "keep", "review"})
            for key in ("id", "input", "expectation"):
                self.assertTrue(row[key].strip())


if __name__ == "__main__":
    unittest.main()
