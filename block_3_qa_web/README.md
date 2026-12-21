# Блок 3. QA веб-магазина и БД

Объект: https://intern.demoshopping.ru/ (истории ID1–ID8) и MySQL `intern_shop` (185.244.48.201:3306, intern/intern).

## Что уже готово

| Файл | Содержимое |
|---|---|
| `otchet.docx` | Готовый отчёт: текст, таблицы, листинги, пометки `[СКРИНШОТ x.y: ...]` |
| `data/01_checklist.xlsx` | Чек-лист, 45 проверок, колонки ID, USER STORY ID, Проверка, Шаги, Ожидаемый результат, Статус, BUG ID + лист «Статистика» |
| `data/02_test_cases.xlsx` | 16 тест-кейсов (ID1–ID8), шаги + ожидаемый результат, статусы |
| `data/03_bug_reports.xlsx` | 8 баг-репортов (BUG-01…BUG-08) с шагами, ФР/ОР, Severity/Priority |
| `data/04_test_design.xlsx` | ЭК и ГЗ (25 строк), Pairwise (исходные + результат), PayPal (таблица решений + тест-данные) |
| `data/05_db_queries.xlsx` | 16 SQL-запросов, результаты на листах Q01…Q16 |
| `data/queries.sql` | Все запросы одним файлом для DBeaver / MySQL Workbench (совместимы с MySQL 8) |
| `data/intern_shop_mysql.sql` | Дамп демо-базы: структура `intern_shop` + тестовые данные |
| `data/intern_shop_demo.sqlite` | Локальная демо-база, на которой посчитаны результаты |
| `data/products_from_api.json` | 51 реальный товар из `GET /products` |
| `screens/` | Папка для скриншотов + `README.txt` со списком имён |
| `scripts/content.py` | Все тексты, проверки, тест-кейсы, баги, SQL |
| `scripts/make_tables.py` | Генерация всех xlsx, SQL и демо-базы |
| `scripts/build_report.py` | Сборка `otchet.docx`; `--embed` вставляет скриншоты |

## Команды

```bash
# пересобрать таблицы и SQL
python block_3_qa_web/scripts/make_tables.py

# пересобрать отчёт с пометками [СКРИНШОТ ...]
python block_3_qa_web/scripts/build_report.py

# вставить скриншоты из screens/ (1.1.png, 2.1.png, ...) в отчёт
python block_3_qa_web/scripts/build_report.py --embed
```

## Важно про БД

Порт 3306 на 185.244.48.201 при сборке был недоступен (таймаут). Результаты запросов
в отчёте и `05_db_queries.xlsx` посчитаны на демо-копии со структурой `intern_shop`.
Чтобы получить реальные данные: откройте DBeaver, подключитесь с данными выше,
выполните `data/queries.sql` и замените скриншоты 7.3–7.5 фактическими результатами.

## Скриншоты

Список имён и что снимать — в `screens/README.txt` (25 файлов: 1.1; 2.1–2.4; 3.1; 4.1; 5.1–5.9; 6.1–6.3; 7.1–7.6).
Форматы: `.png` (рекомендуется) или `.jpg`.
