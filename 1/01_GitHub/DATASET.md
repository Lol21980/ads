# Паспорт данных

Источник показателя — World Bank WDI, https://data.worldbank.org/indicator/SP.POP.TOTL .
Единица измерения — человек. Период среза — 1960–2024.
Файл передачи содержит 13 585 строк и 209 стран и территорий.
Ключ — country_code + year.

| Поле | Тип | Значение |
|---|---|---|
| country_name | str | Название |
| country_code | str | Код World Bank |
| region | str | Регион |
| income_group | str | Метка группы в срезе |
| indicator_code | str | SP.POP.TOTL |
| indicator_name | str | Название показателя |
| year | int | Год |
| value | float | Численность |
| decade | str | Десятилетие |

Метка дохода постоянна для каждой страны во всех 65 годах среза.
Она не является историческим рядом дохода. Срез загружается отдельно по инструкции в README.md.
