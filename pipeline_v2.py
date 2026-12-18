import csv
import statistics
import sys
from collections import defaultdict

DEFAULT_PATH = "housing_sample.csv"
MISSING = {"", "NA", "nan", "NaN"}
FLOAT_COLUMNS = ("LotFrontage", "LotArea", "GrLivArea", "TotalBsmtSF",
                 "GarageArea", "SalePrice")
INT_COLUMNS = ("OverallQual", "OverallCond", "YearBuilt", "YearRemodAdd",
               "YrSold", "GarageCars", "FullBath", "BedroomAbvGr")
ANOMALY_AREA = 4000
ANOMALY_PRICE = 300000
HIGH_QUALITY = 8
TOP_COUNT = 5


def parse_float(text):
    if text in MISSING:
        return None
    return float(text)


def convert_row(raw):
    row = dict(raw)
    for column in FLOAT_COLUMNS:
        row[column] = parse_float(raw[column])
    for column in INT_COLUMNS:
        row[column] = int(raw[column])
    return row


def load_dataset(path):
    with open(path, encoding="utf-8", newline="") as file:
        return [convert_row(raw) for raw in csv.DictReader(file)]


def is_anomaly(row):
    return row["GrLivArea"] > ANOMALY_AREA and row["SalePrice"] < ANOMALY_PRICE


def remove_anomalies(rows):
    clean = [row for row in rows if not is_anomaly(row)]
    return clean, len(rows) - len(clean)


def mean_of_present(rows, column):
    values = [row[column] for row in rows if row[column] is not None]
    return sum(values) / len(values)


def fill_missing(rows, column, value):
    for row in rows:
        if row[column] is None:
            row[column] = value


def group_values(rows, key, column):
    groups = defaultdict(list)
    for row in rows:
        groups[row[key]].append(row[column])
    return groups


def aggregate_neighborhoods(rows):
    prices = group_values(rows, "Neighborhood", "SalePrice")
    areas = group_values(rows, "Neighborhood", "GrLivArea")
    return {
        name: {
            "count": len(values),
            "mean_price": statistics.fmean(values),
            "median_price": statistics.median(values),
            "price_per_sqft": sum(values) / sum(areas[name]),
        }
        for name, values in prices.items()
    }


def top_neighborhoods(hoods, count=TOP_COUNT):
    ranked = sorted(hoods, key=lambda name: hoods[name]["mean_price"],
                    reverse=True)
    return ranked[:count]


def high_quality_share(rows):
    high = sum(1 for row in rows if row["OverallQual"] >= HIGH_QUALITY)
    return high / len(rows) * 100


def run(path=DEFAULT_PATH):
    rows = load_dataset(path)
    loaded = len(rows)
    rows, removed = remove_anomalies(rows)
    fill_value = mean_of_present(rows, "LotFrontage")
    fill_missing(rows, "LotFrontage", fill_value)
    hoods = aggregate_neighborhoods(rows)
    return {
        "rows_loaded": loaded,
        "rows_clean": len(rows),
        "anomalies_removed": removed,
        "lotfrontage_fill": fill_value,
        "lotfrontage_mean_after": mean_of_present(rows, "LotFrontage"),
        "hoods": hoods,
        "top5": top_neighborhoods(hoods),
        "high_quality_share": high_quality_share(rows),
    }


def format_hood(name, stats):
    return (f"{name:<10}{stats['count']:>5}{stats['mean_price']:>12.2f}"
            f"{stats['median_price']:>12.1f}{stats['price_per_sqft']:>8.2f}")


def build_report(result):
    lines = [
        f"Строк загружено: {result['rows_loaded']}",
        f"Строк после очистки: {result['rows_clean']}",
        f"Удалено аномалий: {result['anomalies_removed']}",
        f"Значение для заполнения LotFrontage: "
        f"{result['lotfrontage_fill']:.2f}",
        f"Доля домов с качеством {HIGH_QUALITY}+ (%): "
        f"{result['high_quality_share']:.2f}",
        "Топ-5 районов по средней цене:",
    ]
    lines += [format_hood(name, result["hoods"][name])
              for name in result["top5"]]
    lines.append("Сводка по районам:")
    lines += [format_hood(name, stats)
              for name, stats in result["hoods"].items()]
    return lines


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH
    print("\n".join(build_report(run(path))))


if __name__ == "__main__":
    main()
