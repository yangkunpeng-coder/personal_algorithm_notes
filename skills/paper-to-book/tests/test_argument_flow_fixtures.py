"""Schema-only tests for argument-flow editorial fixtures; not a prose grader."""
import json
from pathlib import Path
import unittest

FIXTURE = Path(__file__).parent / "fixtures" / "argument-flow-cases.json"


class ArgumentFlowFixturesTest(unittest.TestCase):
    def test_fixture_decisions_and_protected_cases(self):
        data = json.loads(FIXTURE.read_text(encoding="utf-8"))
        cases = data["cases"]
        self.assertGreaterEqual(len(cases), 10)
        self.assertEqual(len(cases), len({c["id"] for c in cases}))
        for c in cases:
            self.assertIn(c["category"], {"voice", "contrast", "argument", "selection", "fidelity"})
            self.assertIn(c["decision"], {"keep", "rewrite", "review", "omit"})
            for key in ("id", "input", "expectation"):
                self.assertTrue(c[key].strip())
        self.assertIn("omit", {c["decision"] for c in cases})
        self.assertIn("keep", {c["decision"] for c in cases})
        self.assertIn("rewrite", {c["decision"] for c in cases})


if __name__ == "__main__":
    unittest.main()
