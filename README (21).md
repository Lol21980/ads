# Анализ и прогнозирование численности населения

## Состав проекта

Курсовая запускается из корня. В src находятся итоговые расчёты и приложение.
Папки Lab1–Lab4 содержат этапы работы. Версии моделей в Lab3 и Lab4 исторические.
Для проверки прогноза по времени используйте корневой проект, а не ранний сервис Lab4.

| Папка | Содержание |
| --- | --- |
| [Lab1](Lab1) | Обработка трёх исходных CSV, SQLite и PostgreSQL |
| [Lab2](Lab2) | Описательная статистика и исследование аномалий |
| [Lab3](Lab3) | Временные ряды, признаки и модели |
| [Lab4](Lab4) | Первоначальный API, клиент и тесты |

Данные хранятся отдельно в [выпуске kr-v1](https://github.com/Lol21980/-/releases/tag/kr-v1).
Для основного расчёта нужен только population.csv. Для подготовки папок всех работ
поместите оба файла выпуска рядом с prepare_labs.py и выполните `py -3.12 prepare_labs.py`.
Потребуется около 1,5 ГБ для распаковки исходных данных.

## Запуск из корня проекта в PowerShell

Нужны Python 3.12 с Tkinter и Poetry. Для воспроизведения расчётов скачайте
[population.csv из выпуска kr-v1](https://github.com/Lol21980/-/releases/download/kr-v1/population.csv) в data/population.csv.
Команды ниже выполняют загрузку и проверяют версию файла.

~~~powershell
poetry env use 3.12
poetry install
New-Item -ItemType Directory -Force data | Out-Null
if (!(Test-Path data/population.csv)) {
    Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/Lol21980/-/releases/download/kr-v1/population.csv" -OutFile data/population.csv
}
if ((Get-FileHash data/population.csv).Hash -ne "beb3029554eddec7d8e5a1fb92c2e4f6ee8fabff5885e719ab7916a54303a6f0") { throw "Check dataset version" }
poetry run python -m src.analysis
poetry run python -m src.exploration
poetry run python -m src.database
poetry run pytest -q
poetry run python -m uvicorn src.service:app --host 127.0.0.1 --port 8000
~~~

Во втором терминале в том же каталоге выполните `poetry run python -m src.desktop`.
При повторном запуске пропустите создание базы, если results/population.sqlite уже существует.
RUN_WINDOWS.ps1 запускают после размещения CSV. Если файла нет, этот сценарий
запрашивает свежие данные World Bank, которые могут отличаться от контрольных.

## Подготовка данных

Выпуск содержит очищенный срез. Если доступен оригинальный CSV с русскими заголовками,
вместо загрузки среза выполните `poetry run python -m src.prepare "путь_к_первому_файлу.csv"`.
Команда отбирает SP.POP.TOTL, проверяет ключи и записывает data/population.csv.
Для независимой загрузки текущей версии используйте `poetry run python -m src.download_wdi`
в чистом каталоге проекта. Новые ревизии не обязаны совпадать с запиской.
Модуль src.analysis строит признаки, обучает модели и сохраняет результаты локально.
Дополнительные измерения запускают через `poetry run python -m src.benchmark` и
`poetry run python -m src.diagnostics`. Интерфейс Visual Studio описан в README_VISUAL_STUDIO.md.

## Результаты и структура


* src/analysis.py — временная проверка, классификация и сегментация.
* src/exploration.py — статистика, проверки гипотез, DBSCAN и PCA.
* src/database.py — создание нормализованной SQLite. Команда
  `python -m src.database` создаёт results/population.sqlite и отказывается
  перезаписывать существующий файл.
* src/service.py и src/desktop.py — HTTP-сервис и клиент.
* src/prepare.py и src/download_wdi.py — получение аналитического среза.
* Lab1/ — исходные модули обработки больших CSV и SQL-схемы.
* tests/ — проверки данных, временного разделения, API и SQLite.
* results/ — создаваемые метрики, прогнозы и промежуточные файлы.
* notebooks/analysis_colab.ipynb — запуск анализа в блокноте после
  загрузки ZIP проекта.
* tools/make_figures.py — построение иллюстраций после расчёта анализа.
* docs/figures/ — создаётся при запуске tools/make_figures.py.

Скачайте [RawData.zip](https://github.com/Lol21980/-/releases/download/kr-v1/RawData.zip). Распакуйте три CSV в
Lab1/data/raw с именами, указанными в Lab1/src/config.py.
Из каталога Lab1 выполните
`python -m src.pipeline --mode full`. Для этого установите
pandas, pyarrow, sqlalchemy, python-dotenv. Полный набор занимает около 1,5 ГБ
на диске и требует дополнительной оперативной памяти. Для PostgreSQL задайте
параметры подключения в .env по коду Lab1/src/db.py и используйте
собственную тестовую базу. Перед запуском старых сценариев загрузки проверьте
их поведение при наличии базы.


## Проверка результата

В results/metrics.json указаны 209 стран и территорий, 13 585 наблюдений.
Для SWE при исходном годе 2019 и горизонте 5 прогноз на 2024 год составляет
10 896 691 человек при наблюдении 10 569 709. Повторный запуск анализа обновляет результаты.
Для воспроизведения основного расчёта не нужны PostgreSQL и три больших исходных файла.
Они относятся только к отдельному эксперименту Lab1.

Для запуска через Colab откройте notebooks/analysis_colab.ipynb и при запросе
выберите ZIP, скачанный через Code → Download ZIP с этой страницы. Затем выберите population.csv из выпуска.

Источник показателя — https://data.worldbank.org/indicator/SP.POP.TOTL
Лицензия данных World Bank — CC BY 4.0 с учётом условий источника.
