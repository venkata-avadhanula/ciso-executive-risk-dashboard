import unittest
import pandas as pd
from executive_scorecard import calculate_scorecard, load_scorecard

class ExecutiveScorecardTests(unittest.TestCase):
    def setUp(self):
        self.row = {"period":"2026-04","assets_total":100,"business_critical_assets":20,"open_critical":10,"kev_open":5,"overdue_findings":4,"business_critical_open":6,"sla_met":80,"sla_total":100}

    def test_calculates_kpis_and_index(self):
        result = calculate_scorecard(self.row)
        self.assertEqual(result["sla_compliance_pct"], 80.0)
        self.assertEqual(result["kev_per_100_assets"], 5.0)
        self.assertEqual(result["business_critical_exposure_pct"], 30.0)
        self.assertAlmostEqual(result["exposure_pressure_index"], 100*(.30*.05+.25*.04+.25*.30+.20*.20))

    def test_zero_critical_assets_is_safe(self):
        row = dict(self.row, business_critical_assets=0, business_critical_open=0)
        self.assertEqual(calculate_scorecard(row)["business_critical_exposure_pct"], 0.0)

    def test_rejects_invalid_population_relationships(self):
        for change in ({"kev_open":11},{"sla_met":101},{"business_critical_open":21}):
            row = dict(self.row, **change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self._validate(row)

    def test_sample_data_loads_and_sorts(self):
        frame = load_scorecard("sample_data/executive_scorecard.csv")
        self.assertEqual(frame.iloc[0]["period"], "2026-01")
        self.assertEqual(len(frame), 4)

    @staticmethod
    def _validate(row):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.csv"
            pd.DataFrame([row]).to_csv(path, index=False)
            return load_scorecard(path)

if __name__ == "__main__":
    unittest.main()
