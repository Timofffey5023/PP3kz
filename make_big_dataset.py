"""Увеличение набора данных для профилирования (по умолчанию в 100 раз)."""

import csv
import sys


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "train.csv"
    factor = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    with open(source, encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        rows = list(reader)
    with open("housing_big.csv", "w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(header)
        number = 0
        for _ in range(factor):
            for row in rows:
                number += 1
                writer.writerow([number] + row[1:])
    print(f"housing_big.csv: {number} строк")


if __name__ == "__main__":
    main()
