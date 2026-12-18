"""Демонстрация утечки памяти: повторные запуски конвейера в одном процессе."""

import importlib
import sys
import tracemalloc

RUNS = 5


def main():
    """Показать рост памяти после каждого запуска."""
    version = sys.argv[1] if len(sys.argv) > 1 else "v1"
    path = sys.argv[2] if len(sys.argv) > 2 else "housing_sample.csv"
    module = importlib.import_module(f"pipeline_{version}")
    tracemalloc.start()
    for number in range(1, RUNS + 1):
        module.run(path)
        current = tracemalloc.get_traced_memory()[0] / 1024 / 1024
        print(f"Запуск {number}: удерживается {current:.2f} МБ")
    snapshot = tracemalloc.take_snapshot()
    print("Источники роста памяти:")
    for stat in snapshot.statistics("lineno")[:3]:
        print(" ", stat)


if __name__ == "__main__":
    main()
