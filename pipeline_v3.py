import sys

import pandas as pd

from pipeline_v2 import (ANOMALY_AREA, ANOMALY_PRICE, DEFAULT_PATH,
                         HIGH_QUALITY, TOP_COUNT, build_report)

COLUMNS = ["Neighborhood", "OverallQual", "LotFrontage", "GrLivArea",
           "SalePrice"]


def load_dataset(path):
    return pd.read_csv(path, usecols=COLUMNS)


def remove_anomalies(frame):
    mask = (frame["GrLivArea"] > ANOMALY_AREA) & \
           (frame["SalePrice"] < ANOMALY_PRICE)
    return frame[~mask].copy(), int(mask.sum())


def aggregate_neighborhoods(frame):
    grouped = frame.groupby("Neighborhood")
    summary = grouped["SalePrice"].agg(["count", "mean", "median", "sum"])
    summary["area"] = grouped["GrLivArea"].sum()
    return {
        name: {
            "count": int(row["count"]),
            "mean_price": float(row["mean"]),
            "median_price": float(row["median"]),
            "price_per_sqft": float(row["sum"] / row["area"]),
        }
        for name, row in summary.iterrows()
    }


def run(path=DEFAULT_PATH):
    frame = load_dataset(path)
    loaded = len(frame)
    frame, removed = remove_anomalies(frame)
    fill_value = float(frame["LotFrontage"].mean())
    frame["LotFrontage"] = frame["LotFrontage"].fillna(fill_value)
    hoods = aggregate_neighborhoods(frame)
    top5 = (frame.groupby("Neighborhood")["SalePrice"].mean()
            .nlargest(TOP_COUNT).index.tolist())
    return {
        "rows_loaded": loaded,
        "rows_clean": len(frame),
        "anomalies_removed": removed,
        "lotfrontage_fill": fill_value,
        "lotfrontage_mean_after": float(frame["LotFrontage"].mean()),
        "hoods": hoods,
        "top5": top5,
        "high_quality_share": float(
            (frame["OverallQual"] >= HIGH_QUALITY).mean() * 100),
    }


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH
    print("\n".join(build_report(run(path))))


if __name__ == "__main__":
    main()
