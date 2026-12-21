# Учебные блоки: QA, Python/Django, тестирование на C++ и Data Engineering

Репозиторий с готовыми учебными работами по курсу. Каждый блок лежит в своей папке и самодостаточен:
код, таблицы, отчёты и шпаргалки для защиты (`защита.md`) находятся внутри блока.

## Оглавление

- [Структура репозитория](#структура-репозитория)
- [Блок 1. Веб-разработка на Python и Django 5.1](#блок-1-веб-разработка-на-python-и-django-51)
- [Блок 2. Тестирование ПО на C++ (ЛР № 2–6)](#блок-2-тестирование-по-на-c-лр-2-6)
- [Блок 3. QA веб-магазина и БД](#блок-3-qa-веб-магазина-и-бд)
- [Блок 4. Мобильное тестирование](#блок-4-мобильное-тестирование)
- [Блок 5. GitHub и Docker: окружение Data Engineer](#блок-5-github-и-docker-окружение-data-engineer)
- [Требования](#требования)
- [Быстрый старт](#быстрый-старт)
- [Общие соглашения](#общие-соглашения)

## Структура репозитория

```text
.
├── README.md                 # Этот файл: описание всех блоков
├── .gitignore                # Исключает методички, скриншоты, кэш, .venv и тома БД
├── block_1_django/           # Django-сайт с объявлениями и REST API
├── block_2_cpp/              # 5 лабораторных работ по тестированию на C++
├── block_3_qa_web/           # QA веб-магазина, тест-дизайн, SQL
├── block_4_mobile/           # Чек-лист, тест-кейсы и баг-репорты для мобильного приложения
└── block_5_git_docker/       # Git, Docker, Docker Compose, PostgreSQL + ClickHouse
```

## Блок 1. Веб-разработка на Python и Django 5.1

Учебный сайт доски объявлений `bboard` (рубрики, объявления, формы, пагинация, админка) и REST API на Django REST Framework с JWT-авторизацией.

- **Стек:** Python, Django 5.1.15, DRF 3.16.1, Simple JWT 5.5.1, django-cors-headers, Pillow, SQLite.
- **Папка:** `block_1_django/`
- **Что внутри:**
  - `samplesite/` — проект Django: приложение `bboard`, миграции, шаблоны, `seed_demo` для тестовых данных;
  - `requirements.txt` — зависимости;
  - `защита.md` — команды запуска, список URL для показа и ответы на вопросы.
- **Запуск:** `cd block_1_django/samplesite && python manage.py runserver` (подробнее — в `block_1_django/защита.md`).
- **Доступ:** `admin / admin123`, главная страница — `/bboard/`, API — `/bboard/api/`.

## Блок 2. Тестирование ПО на C++ (ЛР № 2–6)

Пять лабораторных работ (вариант 1): от «белого ящика» и потокового графа до чёрного ящика, таблицы решений и нисходящего тестирования. Каждая работа — отдельный компилируемый `main.cpp` с автоматическим прогоном тестов и режимом `--interactive`.

- **Стек:** C++17, стандартная библиотека (MSVC или g++).
- **Папка:** `block_2_cpp/`
- **Что внутри:**
  - `lab2/` — ЛР 2 (белый ящик): функция `calcY`, наборы тестов C0, C1, C2;
  - `lab3/` — ЛР 3 (базовый путь): сумма элементов после минимального, узлы N1–N16, 5 путей;
  - `lab4/` — ЛР 4 (чёрный ящик): квадратное уравнение, классы эквивалентности L1–L6;
  - `lab5/` — ЛР 5 (причинно-следственная связь): биквадратное уравнение, 13 правил таблицы решений;
  - `lab6/` — ЛР 6 (нисходящее тестирование): модули M1–M3 и заглушки M1*–M3*;
  - `build_and_run.bat` — сборка и запуск всех работ через MSVC;
  - `защита.md` — код с нумерацией узлов, графы, цикломатическая сложность, дерево разбиения, таблица решений, схема заглушек, таблицы тестов и ответы на контрольные вопросы.
- **Запуск:** `build_and_run.bat` или `g++ -std=c++17 -o lab2.exe lab2/main.cpp && ./lab2.exe`.

## Блок 3. QA веб-магазина и БД

Тестирование учебного интернет-магазина: чек-лист, тест-кейсы, баг-репорты, техники тест-дизайна (эквивалентные классы, граничные значения, pairwise, таблица решений) и SQL-запросы к демо-базе `intern_shop`.

- **Стек:** Python (openpyxl, python-docx), SQLite, MySQL.
- **Папка:** `block_3_qa_web/`
- **Что внутри:**
  - `data/01_checklist.xlsx` — чек-лист (45 проверок) и статистика;
  - `data/02_test_cases.xlsx` — 16 тест-кейсов (ID1–ID8);
  - `data/03_bug_reports.xlsx` — 8 баг-репортов;
  - `data/04_test_design.xlsx` — эквивалентные классы, граничные значения, pairwise, PayPal;
  - `data/05_db_queries.xlsx`, `data/queries.sql` — 16 SQL-запросов и результаты;
  - `data/intern_shop_mysql.sql`, `data/intern_shop_demo.sqlite` — дамп и демо-база;
  - `data/products_from_api.json` — данные из API магазина;
  - `otchet.docx` — готовый отчёт;
  - `scripts/` — генерация таблиц, SQL, демо-базы и отчёта;
  - `README.md` — подробное описание файлов и команд.

## Блок 4. Мобильное тестирование

QA-артефакты для мобильного приложения (работы 13–15): чек-лист, тест-кейсы, баг-репорты и инструкция по установке APK.

- **Стек:** Excel (openpyxl), adb, Android Studio.
- **Папка:** `block_4_mobile/`
- **Что внутри:**
  - `mobile_qa.xlsx` — 3 листа: «Чек-лист» (50 проверок), «Тест-кейсы» (12 кейсов, 46 шагов), «Баг-репорты» (5 дефектов);
  - `scripts/make_mobile_qa.py` — скрипт генерации таблицы;
  - `защита.md` — установка APK на эмулятор и телефон, команды adb, что показывать на защите.

## Блок 5. GitHub и Docker: окружение Data Engineer

Воспроизводимое рабочее окружение: Python-приложение в контейнере Docker и локальные СУБД PostgreSQL + ClickHouse через Docker Compose.

- **Стек:** Git, GitHub, Docker, Docker Compose, PostgreSQL 15, ClickHouse, pgAdmin.
- **Папка:** `block_5_git_docker/`
- **Что внутри:**
  - `docker_python_project/` — `Dockerfile` и `app/hello.py` (интерактивное приветствие, запись в том `result/`);
  - `pg_clickhouse/docker-compose.yml` — сервисы `postgres` (5432) и `clickhouse` (8123, 9000);
  - `README.md` — структура, стек, быстрый старт, подключение pgAdmin, публикация на Docker Hub;
  - `защита.md` — команды и порядок показа.

## Требования

| Блок | Что нужно для запуска |
|---|---|
| 1 | Python 3.13, зависимости из `block_1_django/requirements.txt` |
| 2 | MSVC (Visual Studio 2022) или g++ с поддержкой C++17 |
| 3 | Python 3 с `openpyxl`, `python-docx`; для SQL — DBeaver / MySQL Workbench (не обязательно) |
| 4 | Python 3 с `openpyxl`; для проверки на устройстве — adb / Android Studio |
| 5 | Docker Desktop (или Docker Engine + Compose v2); pgAdmin — по желанию |

## Быстрый старт

```bash
# Блок 1: Django-сайт
cd block_1_django/samplesite
python manage.py migrate
python manage.py runserver

# Блок 2: все лабораторные на C++ (MSVC)
cd block_2_cpp
build_and_run.bat
# или через g++:
# g++ -std=c++17 -o lab2.exe lab2/main.cpp && ./lab2.exe

# Блок 3: пересобрать таблицы и отчёт
python block_3_qa_web/scripts/make_tables.py
python block_3_qa_web/scripts/build_report.py

# Блок 4: пересобрать mobile_qa.xlsx
python block_4_mobile/scripts/make_mobile_qa.py

# Блок 5: PostgreSQL + ClickHouse
cd block_5_git_docker/pg_clickhouse
docker compose up -d
```

## Общие соглашения

- В каждом блоке есть `защита.md` или `README.md` с командами запуска и краткими ответами на контрольные вопросы.
- Исходные методички (PDF/DOCX), скриншоты заданий, виртуальные окружения, кэш Python и тома БД в репозиторий не входят и перечислены в `.gitignore`.
- Скриншоты для отчёта блока 3 кладутся локально в `block_3_qa_web/screens/` (см. `screens/README.txt`) и не коммитятся.
