import unittest

from scan_coverage import calculate_scan_coverage


class ScanCoverageTests(unittest.TestCase):
    def test_returns_independent_percentages(self):
        result = calculate_scan_coverage(100, 80, 60, 30)
        self.assertEqual(result["cloud_agent_coverage_pct"], 80.0)
        self.assertEqual(result["authenticated_scan_coverage_pct"], 60.0)
        self.assertEqual(result["unauthenticated_scan_coverage_pct"], 30.0)

    def test_allows_overlapping_method_counts(self):
        result = calculate_scan_coverage(100, 80, 75, 50)
        self.assertEqual(result["cloud_agent_assets"], 80.0)
        self.assertEqual(result["authenticated_scan_assets"], 75.0)

    def test_rejects_zero_denominator(self):
        with self.assertRaises(ValueError):
            calculate_scan_coverage(0, 0, 0, 0)

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            calculate_scan_coverage(100, -1, 10, 10)

    def test_rejects_count_above_scope(self):
        with self.assertRaises(ValueError):
            calculate_scan_coverage(100, 101, 10, 10)


if __name__ == "__main__":
    unittest.main()
