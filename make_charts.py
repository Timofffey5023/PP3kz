"""Построение графиков «До/После»: сложность функций, время и память.

Сложность берётся из Radon (если установлен) или считается встроенной
функцией на основе модуля ast; время и память измеряются на housing_big.csv.
"""

import ast
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from profile_run import load_version, measure_memory, measure_time  # noqa: E402

LIMIT = 10


def complexity_ast(path):
    """Цикломатическая сложность функций верхнего уровня (по правилам Radon)."""
    with open(path, encoding="utf-8") as file:
        tree = ast.parse(file.read())
    result = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            value = 1
            for item in ast.walk(node):
                if isinstance(item, (ast.If, ast.IfExp, ast.Assert,
                                     ast.ExceptHandler)):
                    value += 1
                elif isinstance(item, (ast.For, ast.While)):
                    value += 1 + bool(item.orelse)
                elif isinstance(item, ast.BoolOp):
                    value += len(item.values) - 1
                elif isinstance(item, ast.comprehension):
                    value += len(item.ifs) + 1
            result[node.name] = value
    return result


def complexity(path):
    """Сложность по функциям: Radon, а при его отсутствии - модуль ast."""
    try:
        from radon.complexity import cc_visit
        with open(path, encoding="utf-8") as file:
            return {block.name: block.complexity
                    for block in cc_visit(file.read())}
    except ImportError:
        return complexity_ast(path)


def chart_complexity():
    """График сложности функций до и после рефакторинга."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharex=True)
    for axis, name, title in ((axes[0], "pipeline_v1.py", "До рефакторинга"),
                              (axes[1], "pipeline_v2.py", "После рефакторинга")):
        data = complexity(name)
        names, values = list(data), list(data.values())
        colors = ["#d9534f" if v > LIMIT else "#4a90d9" for v in values]
        axis.barh(names[::-1], values[::-1], color=colors[::-1])
        axis.axvline(LIMIT, color="gray", linestyle="--", linewidth=1)
        axis.set_title(f"{title} (средняя {sum(values) / len(values):.2f})")
        axis.set_xlabel("Цикломатическая сложность")
    fig.tight_layout()
    fig.savefig("chart_complexity.png", dpi=160)


def chart_performance(path):
    """График времени выполнения и пикового потребления памяти."""
    names = ("v1", "v2", "v3")
    times, memory = [], []
    for name in names:
        module = load_version(name)
        times.append(measure_time(module, path))
        memory.append(measure_memory(module, path))
    labels = ["v1 (исходная)", "v2 (рефакторинг)", "v3 (pandas)"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for axis, values, title, unit in ((axes[0], times, "Время выполнения", "с"),
                                      (axes[1], memory, "Пик памяти", "МБ")):
        bars = axis.bar(labels, values, color=["#d9534f", "#f0ad4e", "#5cb85c"])
        axis.set_title(title)
        axis.set_ylabel(unit)
        for bar, value in zip(bars, values):
            axis.text(bar.get_x() + bar.get_width() / 2, value,
                      f"{value:.2f}", ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig("chart_performance.png", dpi=160)
    print("время:", [round(v, 3) for v in times],
          "память:", [round(v, 1) for v in memory])


def main():
    """Точка входа."""
    path = sys.argv[1] if len(sys.argv) > 1 else "housing_big.csv"
    chart_complexity()
    chart_performance(path)
    print("Графики сохранены: chart_complexity.png, chart_performance.png")


if __name__ == "__main__":
    main()
