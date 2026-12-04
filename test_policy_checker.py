import unittest
from pathlib import Path

from policy_checker import check_answer


EXAMPLES = Path(__file__).parent / "examples"
REFERENCE = (EXAMPLES / "reference.txt").read_text(encoding="utf-8")


class PolicyCheckerTests(unittest.TestCase):
    def verdicts_for(self, name: str) -> list[str]:
        answer = (EXAMPLES / name).read_text(encoding="utf-8")
        return [result.verdict for result in check_answer(REFERENCE, answer)]

    def test_supported_example_is_supported(self) -> None:
        self.assertEqual(self.verdicts_for("supported.txt"), ["SUPPORTED", "SUPPORTED"])

    def test_unsupported_example_finds_conflicts(self) -> None:
        self.assertEqual(self.verdicts_for("not_supported.txt"), ["CONTRADICTED", "CONTRADICTED"])

    def test_mixed_example_separates_supported_and_contradicted_claims(self) -> None:
        self.assertEqual(self.verdicts_for("mixed.txt"), ["SUPPORTED", "CONTRADICTED"])


if __name__ == "__main__":
    unittest.main()
