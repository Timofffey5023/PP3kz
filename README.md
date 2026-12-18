# Проект ПП: конвейер обработки данных (v1, v2, v3)

1. Окружение:  py -m venv .venv  →  .venv\Scripts\activate  →  pip install pandas numpy matplotlib radon coverage requests
2. Данные: положите train.csv (Kaggle House Prices, 1460 строк) в папку проекта.
   Для пробного запуска есть housing_sample.csv (искусственный, той же структуры).
3. Запуск версий:      python pipeline_v1.py train.csv   (v2, v3 - аналогично)
4. Тесты:              python test_pipeline.py v1 train.csv   (v2, v3)
5. Метрики:            radon cc -s -a pipeline_v1.py   |   radon mi -s pipeline_v1.py pipeline_v2.py
6. Большой файл:       python make_big_dataset.py train.csv 100
7. Профилирование:     python profile_run.py v2 housing_big.csv   |   python profile_run.py all housing_big.csv
8. Утечка памяти:      python leak_demo.py v1   |   python leak_demo.py v2
9. Графики:            python make_charts.py housing_big.csv
10. Покрытие:          coverage run test_pipeline.py v2 train.csv  →  coverage xml
11. Аудит:             pip-audit -r requirements.txt   (затем requirements.fixed.txt)
