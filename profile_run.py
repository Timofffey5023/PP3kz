"""Профилирование конвейера: время, память и вывод cProfile.

Примеры:
    python profile_run.py v2 housing_big.csv      # профиль одной версии
    python profile_run.py all housing_big.csv     # сравнение v1, v2, v3
"""

import cProfile
import importlib
import io
import pstats
import sys
import time
import tracemalloc

TOP_ROWS = 12


def load_version(name):
    """Импортировать модуль конвейера нужной версии."""
    return importlib.import_module(f"pipeline_{name}")


def measure_time(module, path, repeats=3):
    """Лучшее время выполнения конвейера (секунды)."""
    best = None
    for _ in range(repeats):
        start = time.perf_counter()
        module.run(path)
        elapsed = time.perf_counter() - start
        best = elapsed if best is None else min(best, elapsed)
    return best


def measure_memory(module, path):
    """Пиковое потребление памяти (МБ) по данным tracemalloc."""
    tracemalloc.start()
    module.run(path)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak / 1024 / 1024


def profile(module, path):
    """Профиль cProfile: функции, отсортированные по собственному времени."""
    profiler = cProfile.Profile()
    profiler.runcall(module.run, path)
    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.sort_stats("tottime").print_stats(TOP_ROWS)
    return stream.getvalue()


def compare(path):
    """Сравнительная таблица по версиям конвейера."""
    print(f"{'Версия':<8}{'Время, с':>12}{'Память, МБ':>14}")
    for name in ("v1", "v2", "v3"):
        module = load_version(name)
        print(f"{name:<8}{measure_time(module, path):>12.3f}"
              f"{measure_memory(module, path):>14.1f}")


def main():
    """Точка входа."""
    version = sys.argv[1] if len(sys.argv) > 1 else "all"
    path = sys.argv[2] if len(sys.argv) > 2 else "housing_big.csv"
    if version == "all":
        compare(path)
        return
    module = load_version(version)
    print(profile(module, path))
    print(f"Время: {measure_time(module, path):.3f} с, "
          f"пик памяти: {measure_memory(module, path):.1f} МБ")


if __name__ == "__main__":
    main()
