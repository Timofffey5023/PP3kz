"""Загрузка набора данных по прямой ссылке (использует библиотеку requests).

Пример: python download_data.py <URL_CSV> train.csv
"""

import sys

import requests

TIMEOUT = 30


def main():
    """Скачать файл и сохранить на диск."""
    if len(sys.argv) < 2:
        sys.exit("Укажите URL: python download_data.py <URL> [файл]")
    target = sys.argv[2] if len(sys.argv) > 2 else "train.csv"
    response = requests.get(sys.argv[1], timeout=TIMEOUT)
    response.raise_for_status()
    with open(target, "wb") as file:
        file.write(response.content)
    print(f"Сохранено: {target} ({len(response.content)} байт)")


if __name__ == "__main__":
    main()
