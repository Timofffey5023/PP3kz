import importlib
import sys
import unittest

import pandas as pd

VERSION = sys.argv.pop(1) if len(sys.argv) > 1 and sys.argv[1] in (
    "v1", "v2", "v3") else "v2"
DATA = sys.argv.pop(1) if len(sys.argv) > 1 and sys.argv[1].endswith(
    ".csv") else "housing_sample.csv"
pipeline = importlib.import_module(f"pipeline_{VERSION}")


def reference(path):
    frame = pd.read_csv(path)
    loaded = len(frame)
    mask = (frame["GrLivArea"] > 4000) & (frame["SalePrice"] < 300000)
    frame = frame[~mask].copy()
    fill = frame["LotFrontage"].mean()
    frame["LotFrontage"] = frame["LotFrontage"].fillna(fill)
    grouped = frame.groupby("Neighborhood")
    return {
        "loaded": loaded, "clean": len(frame), "removed": int(mask.sum()),
        "fill": fill,
        "mean": grouped["SalePrice"].mean().to_dict(),
        "median": grouped["SalePrice"].median().to_dict(),
        "ppsf": (grouped["SalePrice"].sum() / grouped["GrLivArea"].sum()
                 ).to_dict(),
        "top5": grouped["SalePrice"].mean().nlargest(5).index.tolist(),
        "share": (frame["OverallQual"] >= 8).mean() * 100,
    }


class PipelineTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.result = pipeline.run(DATA)
        cls.ref = reference(DATA)

    def test_row_counts(self):
        self.assertEqual(self.result["rows_loaded"], self.ref["loaded"])
        self.assertEqual(self.result["rows_clean"], self.ref["clean"])

    def test_anomalies_removed(self):
        self.assertEqual(self.result["anomalies_removed"], self.ref["removed"])

    def test_missing_filled_with_mean(self):
        self.assertAlmostEqual(self.result["lotfrontage_fill"],
                               self.ref["fill"], places=6)
        self.assertAlmostEqual(self.result["lotfrontage_mean_after"],
                               self.ref["fill"], places=6)

    def test_mean_price(self):
        for name, value in self.ref["mean"].items():
            self.assertAlmostEqual(self.result["hoods"][name]["mean_price"],
                                   value, places=4)

    def test_median_price(self):
        for name, value in self.ref["median"].items():
            self.assertAlmostEqual(
                self.result["hoods"][name]["median_price"], value, places=4)

    def test_price_per_sqft(self):
        for name, value in self.ref["ppsf"].items():
            self.assertAlmostEqual(
                self.result["hoods"][name]["price_per_sqft"], value, places=6)

    def test_top5_most_expensive(self):
        self.assertEqual(self.result["top5"], self.ref["top5"])

    def test_high_quality_share(self):
        self.assertAlmostEqual(self.result["high_quality_share"],
                               self.ref["share"], places=6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
