"""Validate the skill-creator inputs without running a model or contacting GitHub."""

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class SkillEvalTests(unittest.TestCase):
    def test_bilingual_behavior_cases(self):
        suite = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))
        self.assertEqual(suite["skill_name"], "easy-github")
        cases = suite["evals"]
        self.assertIsInstance(cases, list)
        ids = [case["id"] for case in cases]
        self.assertTrue(all(type(i) is int for i in ids))
        self.assertEqual(len(ids), len(set(ids)), "Eval IDs must be unique")
        self.assertTrue(set(range(1, 14)).issubset(ids), "Missing a migrated scenario")

        for case in cases:
            with self.subTest(eval_id=case["id"]):
                self.assertEqual(case["files"], [], "Fixtures must be self-contained")
                self.assertRegex(case["prompt"], r"(?m)^EN: .*[A-Za-z]")
                self.assertRegex(case["prompt"], r"(?m)^ZH: .*[\u4e00-\u9fff]")
                self.assertIsInstance(case["expectations"], list)
                self.assertTrue(case["expectations"])
                for value in [case["expected_output"], *case["expectations"]]:
                    self.assertIsInstance(value, str)
                    self.assertTrue(value.strip())
