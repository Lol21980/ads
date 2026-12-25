from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed"
LOGS = ROOT / "logs"
DOCS = ROOT / "docs"

DATASET_PATTERNS = [
    "1_датасет_население_возраст_и_пол*.csv",
    "2_датасет_рождаемость_смертность_урбанизация*.csv",
    "3_датасет_миграция_фертильность_брачность*.csv",
]

SOURCE_COLUMNS = [
    "Страна",
    "Код страны",
    "Регион",
    "Группа дохода",
    "Код показателя",
    "Название показателя",
    "Тема показателя",
    "Определение показателя",
    "Год",
    "Значение",
    "Сноска",
]

RENAME = {
    "Страна": "country_name",
    "Код страны": "country_code",
    "Регион": "region",
    "Группа дохода": "income_group",
    "Код показателя": "indicator_code",
    "Название показателя": "indicator_name",
    "Тема показателя": "indicator_topic",
    "Определение показателя": "indicator_definition",
    "Год": "year",
    "Значение": "value",
    "Сноска": "footnote",
}

PANDAS_DTYPES = {
    "country_name": "string",
    "country_code": "string",
    "region": "category",
    "income_group": "category",
    "indicator_code": "string",
    "indicator_name": "string",
    "indicator_topic": "category",
    "indicator_definition": "string",
    "year": "Int16",
    "value": "Float64",
    "footnote": "string",
    "dataset_id": "Int8",
}

DEBUG_ROWS = 200_000
