# Блок 5. GitHub и Docker: рабочее окружение Data Engineer

Учебный проект по практикам **PrIn_Lab_1** (Git/GitHub) и **PrIn_Lab_2** (Docker, Docker Compose, Docker Hub, pgAdmin).
Цель — собрать воспроизводимое рабочее место для задач обработки данных: контейнер с Python-приложением
и связка локальных СУБД PostgreSQL + ClickHouse, версионируемая в Git.

## Содержание

- [Структура проекта](#структура-проекта)
- [Стек и обоснование](#стек-и-обоснование)
- [Требования](#требования)
- [Быстрый старт](#быстрый-старт)
- [Подключение к базам данных](#подключение-к-базам-данных)
- [Публикация образа на Docker Hub](#публикация-образа-на-docker-hub)
- [Чек-лист готовности](#чек-лист-готовности)
- [Вывод](#вывод)

## Структура проекта

```text
block_5_git_docker/
├── docker_python_project/          # Одиночный контейнер с Python-приложением
│   ├── Dockerfile                  # Описание образа: python:3.11-slim, WORKDIR /app, VOLUME /app/result
│   ├── app/
│   │   └── hello.py                # Запрашивает имя и фамилию, пишет приветствие в /app/result/hello.txt
│   └── result/                     # Общая папка с хостом (том), сюда попадает hello.txt
├── pg_clickhouse/                  # Связка СУБД через Docker Compose
│   ├── docker-compose.yml          # Сервисы postgres (порт 5432) и clickhouse (порты 8123, 9000)
│   ├── postgres_data/              # Том данных PostgreSQL (не коммитится)
│   └── clickhouse_data/            # Том данных ClickHouse (не коммитится)
├── .gitignore                      # Исключает тома БД, результат hello.txt, кэш Python, IDE
├── README.md                       # Этот файл
└── защита.md                       # Шпаргалка для сдачи: команды и что показать на экране
```

## Стек и обоснование

| Технология | Версия | Зачем нужна в проекте |
|---|---|---|
| **Git + GitHub** | Git 2.56, ветка `main` | Версионирование конфигов и кода; SSH-ключ убирает ввод пароля; README фиксирует структуру и решения. |
| **Docker** | Docker Desktop 29.x | Запуск приложения в изолированном контейнере: одинаковое окружение на любом ПК, без установки Python на хост. |
| **Python** | 3.11 (`python:3.11-slim`) | Основной язык курса и обработки данных. `slim`-образ меньше по размеру и быстрее скачивается. |
| **Docker Compose** | v2 (`docker compose`) | Одна команда `up -d` поднимает несколько связанных контейнеров; конфигурация хранится в YAML и версионируется. |
| **PostgreSQL** | 15 | OLTP-СУБД: хранение нормализованных данных, транзакции. Порт 5432, пользователь `test`. |
| **ClickHouse** | latest (официальный образ) | Колоночная OLAP-СУБД: аналитика и агрегаты по большим таблицам; HTTP-порт 8123, нативный 9000. |
| **pgAdmin** | 4.x (устанавливается на хост) | Графический клиент PostgreSQL: подключение к контейнеру по localhost:5432 и проверка работы. |

Почему так:

- **PostgreSQL + ClickHouse вместе** — типичная связка для Data Engineer: PostgreSQL для операционных данных,
  ClickHouse для быстрой аналитики. Локальный запуск в контейнерах повторяет продуктовую схему.
- **Тома (`./postgres_data`, `./clickhouse_data`, `./result`)** — данные не пропадают при удалении контейнера:
  PostgreSQL и ClickHouse хранят файлы БД на хосте, а `hello.py` пишет результат в папку `result/`.
- **Порты 1:1 на хост (5432, 8123, 9000)** — клиенты (pgAdmin, curl, clickhouse-client) подключаются к `localhost`.
  Если порт уже занят локальной СУБД, в `docker-compose.yml` достаточно заменить левую часть: `"5433:5432"`.
- **`.gitignore`** — в репозиторий не попадают данные томов, результат запуска и служебные файлы IDE:
  репозиторий содержит только конфигурацию и код.
- **`container_name`** — фиксированные имена `postgres` и `clickhouse` упрощают команды `docker logs`, `docker exec`.

## Требования

- Git 2.50+
- Docker Desktop (Windows/macOS) или Docker Engine + Compose v2 (Linux)
- pgAdmin 4 (по желанию, для подключения к PostgreSQL)
- Свободные порты на хосте: 5432, 8123, 9000

## Быстрый старт

### 1. Одиночный контейнер Python

```bash
cd docker_python_project

# сборка образа (точка в конце обязательна)
docker buildx build -t my_python_image .
# или: docker build -t my_python_image .

# запуск контейнера с томом; приложение интерактивное (-it)
# Windows (PowerShell/CMD): путь до result указываем полностью
docker run --name my_1st_container -it -v ${PWD}/result:/app/result my_python_image
# Linux/macOS:
docker run --name my_1st_container -it -v ./result:/app/result my_python_image

# ввести имя и фамилию, затем проверить результат на хосте
cat result/hello.txt        # Windows: type result\hello.txt
```

Что происходит: Docker собирает образ из `Dockerfile`, копирует `app/hello.py` в `/app`, запускает `python hello.py`.
Приложение спрашивает имя и фамилию и дописывает строку в `/app/result/hello.txt`, которая через том видна в `result/hello.txt`.
После завершения скрипта контейнер останавливается.

Полезные команды: `docker ps`, `docker ps -a`, `docker image ls`, `docker logs my_1st_container`, `docker rm my_1st_container`, `docker rmi my_python_image`.

### 2. Связка PostgreSQL + ClickHouse

```bash
cd pg_clickhouse
docker compose up -d          # скачать образы и запустить контейнеры в фоне
docker compose ps             # статус контейнеров
docker compose logs --tail=20 postgres
docker compose logs --tail=20 clickhouse
# остановить: docker compose stop; остановить и удалить контейнеры: docker compose down
```

Проверка ClickHouse:

```bash
curl "http://localhost:8123/?user=default&password=1" --data-binary "SELECT version()"
docker exec -it clickhouse clickhouse-client --password 1 -q "SELECT 1 AS ok"
```

Проверка PostgreSQL:

```bash
docker exec -it postgres psql -U test -d postgres -c "SELECT version();"
```

## Подключение к базам данных

### PostgreSQL в pgAdmin

| Параметр | Значение |
|---|---|
| Host name / address | `localhost` |
| Port | `5432` |
| Maintenance database | `postgres` |
| Username | `test` |
| Password | `1` |

В pgAdmin: **Add New Server** → вкладка **General** → Name: `postgres_local` → вкладка **Connection** →
заполнить поля из таблицы → **Save**.

### Параметры сервисов

| Сервис | Образ | Контейнер | Порты на хосте | Пользователь / пароль | База |
|---|---|---|---|---|---|
| PostgreSQL | `postgres:15` | `postgres` | `5432` | `test` / `1` | `postgres` |
| ClickHouse | `clickhouse/clickhouse-server:latest` | `clickhouse` | `8123` (HTTP), `9000` (native) | `default` / `1` | `default` |

> Примечание: в методичке указан образ `yandex/clickhouse-server:latest`. Он устарел; в проекте используется
> официальный `clickhouse/clickhouse-server:latest` с теми же портами и томами. Пароль задан через переменные
> `CLICKHOUSE_USER` / `CLICKHOUSE_PASSWORD`.

## Публикация образа на Docker Hub

```bash
# пересобрать образ с именем репозитория Docker Hub
docker build -t <dockerhub-username>/test:1.0 .

# авторизация и отправка
docker login
docker push <dockerhub-username>/test:1.0
```

## Чек-лист готовности

- [x] Git настроен (`git config --global user.name`, `user.email`), SSH-ключ добавлен в GitHub
- [x] Репозиторий склонирован, ветка `main`, заполнены `README.md` и `.gitignore`
- [x] `Dockerfile` и `app/hello.py` созданы, образ `my_python_image` собирается
- [x] Контейнер `my_1st_container` запускается, файл `result/hello.txt` появляется на хосте
- [x] `docker-compose.yml` описывает `postgres` и `clickhouse`, `docker compose up -d` запускает оба контейнера
- [x] pgAdmin подключается к `localhost:5432` (`test` / `1`, БД `postgres`)
- [x] ClickHouse отвечает на `http://localhost:8123`
- [x] Данные томов и результат `hello.txt` исключены из Git через `.gitignore`
- [ ] (опционально) образ опубликован на Docker Hub

## Вывод

Настроено локальное окружение Data Engineer: Python-приложение запускается в одиночном контейнере и пишет результат
в общий том, PostgreSQL и ClickHouse поднимаются одной командой `docker compose up -d` и хранят данные на хосте,
pgAdmin подключается к PostgreSQL по `localhost:5432`. Все конфигурации хранятся в Git, служебные и генерируемые
файлы исключены через `.gitignore`. Окружение воспроизводится на другом компьютере командами из раздела «Быстрый старт».
