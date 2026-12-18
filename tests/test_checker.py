import unittest

from grounded_or_not import check_answer
from grounded_or_not.extraction import extract_claims


class CheckerTests(unittest.TestCase):
    def test_extracts_sentence_claims(self):
        self.assertEqual(extract_claims("First claim. Second claim!"), ["First claim.", "Second claim!"])

    def test_supported_claim_has_evidence(self):
        result = check_answer("Staff may take 15 days of annual leave.", "Staff may take 15 days of annual leave.")[0]
        self.assertEqual(result.verdict, "supported")
        self.assertTrue(result.evidence)

    def test_negation_conflict_is_not_supported(self):
        result = check_answer("Staff may take annual leave.", "Staff may not take annual leave.")[0]
        self.assertEqual(result.verdict, "unsupported")

    def test_manager_approval_paraphrase_is_supported(self):
        result = check_answer(
            "Employees must obtain manager approval before working remotely.",
            "Manager approval is required.",
        )[0]
        self.assertEqual(result.verdict, "supported")
        self.assertTrue(result.evidence)

    def test_missing_number_is_not_fully_supported(self):
        result = check_answer("Staff may take 15 days of annual leave.", "Staff may take 20 days of annual leave.")[0]
        self.assertNotEqual(result.verdict, "supported")

    def test_partial_claim_is_uncertain(self):
        result = check_answer(
            "Employees may work remotely up to two days each week.",
            "Employees may work remotely up to two days each week and receive a yearly travel allowance.",
        )[0]
        self.assertEqual(result.verdict, "uncertain")


if __name__ == "__main__":
    unittest.main()
