# -*- coding: utf-8 -*-
"""Генерация всех таблиц (.xlsx), SQL-файлов и демо-базы для Блока 3.

Запуск:  python block_3_qa_web/scripts/make_tables.py
"""
import json
import os
import random
import shutil
import sqlite3
import sys
from itertools import combinations
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

SCRIPT_DIR = Path(__file__).resolve().parent
BLOCK = SCRIPT_DIR.parent
DATA = BLOCK / "data"
SCREENS = BLOCK / "screens"
ROOT = BLOCK.parent

sys.path.insert(0, str(SCRIPT_DIR))
import content as C  # noqa: E402

HDR_FILL = PatternFill("solid", fgColor="1F4E78")
HDR_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=10)
TITLE_FONT = Font(name="Calibri", size=13, bold=True, color="1F4E78")
BAD_FILL = PatternFill("solid", fgColor="FCE4D6")
OK_FILL = PatternFill("solid", fgColor="E2EFDA")
THIN = Side(style="thin", color="B4C6E7")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def style_sheet(ws, widths, header_row=1, title=None, center_cols=()):
    """Заголовок, ширины, границы, автофильтр."""
    if title:
        ws.insert_rows(1)
        ws.cell(row=1, column=1, value=title).font = TITLE_FONT
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(widths))
        ws.row_dimensions[1].height = 22
        header_row = 2
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for cell in ws[header_row]:
        if cell.value is not None:
            cell.fill = HDR_FILL
            cell.font = HDR_FONT
            cell.alignment = CENTER
            cell.border = BORDER
    ws.row_dimensions[header_row].height = 30
    for row in ws.iter_rows(min_row=header_row + 1, max_row=ws.max_row, max_col=len(widths)):
        for cell in row:
            cell.font = BODY_FONT
            cell.border = BORDER
            cell.alignment = WRAP if cell.column not in center_cols else CENTER
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    ws.auto_filter.ref = f"A{header_row}:{get_column_letter(len(widths))}{ws.max_row}"
    return header_row


def color_status(ws, col_idx, first_row):
    for r in range(first_row, ws.max_row + 1):
        cell = ws.cell(row=r, column=col_idx)
        v = str(cell.value or "")
        if v in ("Не пройдено", "FAILED", "Failed", "Отклонено"):
            cell.fill = BAD_FILL
        elif v in ("Пройдено", "PASSED", "Passed"):
            cell.fill = OK_FILL


# ----------------------------------------------------------------------------
# Pairwise (жадный AETG-подобный алгоритм, детерминированный)
# ----------------------------------------------------------------------------
def generate_pairwise(params, seed=7, candidates=80):
    names = [p[0] for p in params]
    values = [p[1] for p in params]
    uncovered = set()
    for i, j in combinations(range(len(names)), 2):
        for a in values[i]:
            for b in values[j]:
                uncovered.add(((i, a), (j, b)))

    rng = random.Random(seed)
    rows = []
    while uncovered:
        best_row, best_score = None, -1
        for _ in range(candidates):
            row = []
            for i, vals in enumerate(values):
                scores = []
                for v in vals:
                    sc = sum(1 for j, prev in enumerate(row) if ((j, prev), (i, v)) in uncovered)
                    scores.append((sc, rng.random(), v))
                max_sc = max(s for s, _, _ in scores)
                top = [v for s, _, v in scores if s == max_sc]
                row.append(rng.choice(top))
            score = 0
            seen = set()
            for i, j in combinations(range(len(row)), 2):
                pair = ((i, row[i]), (j, row[j]))
                if pair in uncovered and pair not in seen:
                    seen.add(pair)
                    score += 1
            if score > best_score:
                best_score, best_row = score, row
        rows.append(best_row)
        for i, j in combinations(range(len(best_row)), 2):
            uncovered.discard(((i, best_row[i]), (j, best_row[j])))

    # проверка полноты покрытия всех пар
    covered = set()
    for row in rows:
        for i, j in combinations(range(len(row)), 2):
            covered.add(((i, row[i]), (j, row[j])))
    all_pairs = set()
    for i, j in combinations(range(len(names)), 2):
        for a in values[i]:
            for b in values[j]:
                all_pairs.add(((i, a), (j, b)))
    assert covered == all_pairs, "Pairwise: покрыты не все пары"
    return rows


# ----------------------------------------------------------------------------
# XLSX
# ----------------------------------------------------------------------------
def make_checklist(path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Чек-лист"
    headers = ["ID", "USER STORY ID", "Проверка", "Шаги", "Ожидаемый результат", "Статус", "BUG ID"]
    ws.append(headers)
    for row in C.CHECKLIST:
        ws.append(list(row))
    hr = style_sheet(ws, [8, 14, 46, 52, 46, 14, 15], center_cols=(1, 2, 6, 7))
    color_status(ws, 6, hr + 1)

    ws2 = wb.create_sheet("Статистика")
    ws2.append(["USER STORY ID", "История", "Всего проверок", "Пройдено", "Не пройдено", "Дефекты"])
    for us, name in C.STORIES.items():
        rows = [r for r in C.CHECKLIST if r[1] == us]
        passed = sum(1 for r in rows if r[5] == "Пройдено")
        failed = sum(1 for r in rows if r[5] == "Не пройдено")
        bugs = ", ".join(sorted({r[6] for r in rows if r[6]})) or "—"
        ws2.append([us, name, len(rows), passed, failed, bugs])
    total = len(C.CHECKLIST)
    passed = sum(1 for r in C.CHECKLIST if r[5] == "Пройдено")
    ws2.append(["ИТОГО", "", total, passed, total - passed, f"{len(C.BUGS)} дефектов"])
    hr2 = style_sheet(ws2, [14, 60, 16, 13, 13, 18], center_cols=(1, 3, 4, 5, 6))
    for cell in ws2[hr2 + total + 1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="D9E1F2")
    wb.save(path)


def make_testcases(path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Тест-кейсы"
    ws.append(["ID", "USER STORY ID", "Заголовок", "Приоритет", "Предусловия",
               "Шаг №", "Шаг", "Ожидаемый результат", "Тестовые данные", "Статус", "BUG ID"])
    for tc in C.TESTCASES:
        for i, (action, expected) in enumerate(tc["steps"], start=1):
            ws.append([tc["id"], tc["us"], tc["title"], tc["priority"], tc["precondition"],
                       i, action, expected, tc["data"], tc["status"], tc["bug"]])
    hr = style_sheet(ws, [9, 10, 38, 9, 38, 7, 42, 46, 26, 13, 11], center_cols=(1, 2, 4, 6, 10, 11))
    color_status(ws, 10, hr + 1)

    ws2 = wb.create_sheet("Сводка")
    ws2.append(["Статус", "Количество тест-кейсов"])
    total = len(C.TESTCASES)
    passed = sum(1 for t in C.TESTCASES if t["status"] == "Пройдено")
    ws2.append(["Пройдено", passed])
    ws2.append(["Не пройдено", total - passed])
    ws2.append(["ИТОГО", total])
    style_sheet(ws2, [24, 26], center_cols=(2,))
    wb.save(path)


def make_bugs(path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Дефекты"
    ws.append(["ID", "USER STORY ID", "Заголовок", "Severity", "Priority",
               "Предусловия", "Шаги воспроизведения", "Фактический результат",
               "Ожидаемый результат", "Окружение", "Вложение", "Комментарий"])
    for b in C.BUGS:
        steps = "\n".join(f"{i}. {s}" for i, s in enumerate(b["steps"], start=1))
        ws.append([b["id"], b["us"], b["title"], b["severity"], b["priority"], b["pre"],
                   steps, b["fact"], b["expected"], b["env"], b["screen"], b["comment"]])
    style_sheet(ws, [9, 12, 40, 10, 10, 36, 44, 44, 42, 34, 11, 44], center_cols=(1, 2, 4, 5, 11))
    wb.save(path)


def make_test_design(path):
    wb = Workbook()
    # Лист 1 — ЭК и ГЗ
    ws = wb.active
    ws.title = "ЭК и ГЗ"
    ws.append(["№", "Поле", "Класс эквивалентности / граница", "Тип", "Тестовые данные",
               "Ожидаемый результат", "Примечание"])
    for row in C.EQ_LOGIN_PASSWORD:
        ws.append(list(row))
    style_sheet(ws, [6, 10, 46, 12, 24, 48, 38], center_cols=(1, 2, 4))

    # Лист 2 — Pairwise исходные данные
    ws2 = wb.create_sheet("Pairwise исходные")
    ws2.append(["Параметр", "Значения", "Количество значений"])
    for name, vals in C.PAIRWISE_PARAMS:
        ws2.append([name, ", ".join(vals), len(vals)])
    ws2.append(["Примечание", C.PAIRWISE_NOTE, ""])
    style_sheet(ws2, [26, 70, 18], center_cols=(3,))

    # Лист 3 — Pairwise результат
    rows = generate_pairwise(C.PAIRWISE_PARAMS)
    ws3 = wb.create_sheet("Pairwise результат")
    ws3.append(["Тест №"] + [p[0] for p in C.PAIRWISE_PARAMS])
    for i, row in enumerate(rows, start=1):
        ws3.append([f"PW-{i:02d}"] + list(row))
    hr = style_sheet(ws3, [10, 16, 18, 20, 16], center_cols=(1, 2, 3, 4, 5))
    ws3.cell(row=ws3.max_row + 2, column=1,
             value=("Покрыты все пары значений. Полный перебор: 128 комбинаций, "
                    f"Pairwise: {len(rows)} тестов. Инструмент: scripts/make_tables.py (функция generate_pairwise).")).font = Font(italic=True, size=10)

    # Лист 4 — PayPal
    ws4 = wb.create_sheet("PayPal таблица решений")
    ws4.append(["№ правила", "Статус аккаунта PayPal", "Доступный баланс",
                "Действие", "Ожидаемый результат"])
    for row in C.PAYPAL_RULES:
        ws4.append(list(row))
    hr = style_sheet(ws4, [11, 24, 38, 20, 52], center_cols=(1, 2))

    # Лист 5 — PayPal тестовые данные
    ws5 = wb.create_sheet("PayPal тест-данные")
    ws5.append(["Тест", "Статус", "Баланс", "Ожидаемый результат"])
    for i, (_, st, bal, act, exp) in enumerate(C.PAYPAL_RULES, start=1):
        ws5.append([f"PPT-{i:02d}", st, bal, exp])
    style_sheet(ws5, [10, 18, 36, 56], center_cols=(1, 2))
    wb.save(path)


# ----------------------------------------------------------------------------
# Демо-база SQLite (структура повторяет intern_shop) + данные
# ----------------------------------------------------------------------------
def load_products():
    candidates = [DATA / "products_from_api.json", ROOT / "products_from_api.json",
                  Path("C:/tmp/products.json")]
    for p in candidates:
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    raise FileNotFoundError("Не найден products_from_api.json")


def seed_products():
    """Реальные 51 товар из API магазина (названия, цены, категории, производители)."""
    raw = load_products()
    out = []
    for p in raw:
        out.append(dict(product_id=int(p["product_id"]), name=p["name"], description=p.get("description", ""),
                        price=float(p["price"]), category=p["category"], manufacturer=p["manufacturer"],
                        image_url=p.get("imageUrl", ""), free_shipping=int(p["freeShipping"])))
    return out


def make_demo_db():
    db_path = DATA / "intern_shop_demo.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.executescript(C.SQLITE_SCHEMA)
    cur = conn.cursor()
    rng = random.Random(42)

    products = seed_products()
    cur.executemany(
        "INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) "
        "VALUES (?,?,?,?,?,?,?,?)",
        [(p["product_id"], p["name"], p["description"], p["price"], p["category"],
          p["manufacturer"], p["image_url"], p["free_shipping"]) for p in products])

    users = [
        (1, "test_user_01", "test_user_01@example.com", "+79000000001", "h$1$demo", "2026-09-02 10:15:00"),
        (2, "ivan_petrov", "ivan.petrov@example.com", "+79000000002", "h$1$demo", "2026-09-10 12:40:00"),
        (3, "anna_smirnova", "anna.smirnova@example.com", "+79000000003", "h$1$demo", "2026-09-18 09:05:00"),
        (4, "dmitry_k", "dmitry.k@example.com", "+79000000004", "h$1$demo", "2026-10-01 14:22:00"),
        (5, "olga_qa", "olga.qa@example.com", "+79000000005", "h$1$demo", "2026-10-07 16:30:00"),
        (6, "serg_shop", "serg.shop@example.com", "+79000000006", "h$1$demo", "2026-10-14 11:11:00"),
        (7, "maria_ivanova", "maria.ivanova@example.com", "+79000000007", "h$1$demo", "2026-10-21 18:45:00"),
        (8, "alexey_n", "alexey.n@example.com", "+79000000008", "h$1$demo", "2026-11-03 08:20:00"),
        (9, "ekaterina_v", "ekaterina.v@example.com", "+79000000009", "h$1$demo", "2026-11-12 13:05:00"),
        (10, "pavel_test", "pavel.test@example.com", "+79000000010", "h$1$demo", "2026-11-25 19:50:00"),
        (11, "new_user_11", "new.user11@example.com", "+79000000011", "h$1$demo", "2026-12-05 10:10:00"),
        (12, "new_user_12", "new.user12@example.com", "+79000000012", "h$1$demo", "2026-12-15 15:35:00"),
    ]
    cur.executemany("INSERT INTO users VALUES (?,?,?,?,?,?)", users)

    # Корзины: у пользователей 1, 2, 3, 5, 8
    carts = [(1, 1, "2026-12-10 10:00:00"), (2, 2, "2026-12-11 11:00:00"),
             (3, 3, "2026-12-12 12:00:00"), (4, 5, "2026-12-13 13:00:00"),
             (5, 8, "2026-12-14 14:00:00")]
    cur.executemany("INSERT INTO cart VALUES (?,?,?)", carts)
    cart_items = [
        (1, 1, 1, 2), (2, 1, 5, 1), (3, 1, 20, 3),
        (4, 2, 2, 1), (5, 2, 12, 1),
        (6, 3, 3, 1), (7, 3, 7, 2),
        (8, 4, 9, 1),
        (9, 5, 11, 4), (10, 5, 15, 1), (11, 5, 33, 2),
    ]
    cur.executemany("INSERT INTO cart_items VALUES (?,?,?,?)",
                    [(a, b, c, d) for a, b, c, d in cart_items])

    by_id = {p["product_id"]: p for p in products}
    # Заказы: пользователи 1..10, кроме 4 и 12 (у 4 и 12 заказов нет)
    order_users = [1, 1, 1, 2, 2, 3, 5, 5, 6, 6, 7, 7, 8, 9, 9, 10, 1, 2, 3, 5, 6, 7, 8, 9]
    statuses = ["paid", "paid", "paid", "paid", "cancelled", "paid", "paid", "paid", "paid", "paid",
                "paid", "paid", "paid", "paid", "paid", "paid", "paid", "failed", "paid", "paid",
                "paid", "paid", "paid", "paid"]
    dates = ["2026-10-05 10:12:00", "2026-10-11 12:30:00", "2026-10-19 15:40:00", "2026-10-24 09:05:00",
             "2026-11-01 17:20:00", "2026-11-04 11:15:00", "2026-11-08 13:45:00", "2026-11-12 16:10:00",
             "2026-11-15 10:05:00", "2026-11-19 14:50:00", "2026-11-22 12:25:00", "2026-11-26 18:05:00",
             "2026-11-29 09:35:00", "2026-12-02 11:55:00", "2026-12-04 15:15:00", "2026-12-06 10:45:00",
             "2026-12-08 13:05:00", "2026-12-10 16:40:00", "2026-12-12 12:10:00", "2026-12-14 14:30:00",
             "2026-12-15 17:50:00", "2026-12-16 09:25:00", "2026-12-18 11:35:00", "2026-12-20 15:55:00"]
    # наборы товаров для заказов (часть товаров не заказывают никогда: id 40..51 и др.)
    order_item_plan = [
        [(1, 1), (5, 1)], [(20, 2)], [(3, 1), (7, 1)],
        [(2, 1), (12, 1)], [(9, 2)],
        [(3, 1), (4, 1), (10, 1)],
        [(11, 1), (15, 2)], [(6, 1), (8, 1)],
        [(13, 1), (14, 1)], [(16, 3)],
        [(17, 1), (18, 1)], [(19, 1)],
        [(21, 1), (22, 1)], [(23, 1)],
        [(24, 1), (25, 2)], [(26, 1)],
        [(27, 1), (28, 1)], [(29, 1)],
        [(30, 1), (31, 1)], [(32, 1), (1, 2)],
        [(33, 1)], [(34, 1), (35, 1)],
        [(36, 1), (37, 1)], [(38, 1), (39, 1)],
    ]
    order_items_rows = []
    orders_rows = []
    payments_rows = []
    order_item_id = 1
    card_types = ["VISA", "MasterCard", "Paypal"]
    for oid, (uid, st, dt, plan) in enumerate(zip(order_users, statuses, dates, order_item_plan), start=1):
        total = 0.0
        paid_ship = False
        for pid, qty in plan:
            p = by_id[pid]
            price = p["price"]
            total += price * qty
            if not p["free_shipping"]:
                paid_ship = True
            order_items_rows.append((order_item_id, oid, pid, qty, price))
            order_item_id += 1
        shipping = 6.0 if paid_ship else 0.0
        total_round = round(total + shipping, 2)
        orders_rows.append((oid, uid, dt, st, total_round, shipping))
        if st in ("paid", "failed"):
            ctype = rng.choice(card_types)
            last4 = None if ctype == "Paypal" else f"{rng.randint(1000, 9999)}"
            pstatus = "success" if st == "paid" else "failed"
            payments_rows.append((len(payments_rows) + 1, oid, uid, ctype, last4, total_round,
                                  pstatus, dt if pstatus == "success" else None))

    cur.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?)", orders_rows)
    cur.executemany("INSERT INTO order_items VALUES (?,?,?,?,?)", order_items_rows)
    cur.executemany("INSERT INTO payments VALUES (?,?,?,?,?,?,?,?)", payments_rows)

    conn.commit()
    conn.close()
    return db_path, products, users, carts, cart_items, orders_rows, order_items_rows, payments_rows


def run_queries(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    results = []
    for q in C.QUERIES:
        cur = conn.execute(q["sql"])
        cols = [d[0] for d in cur.description]
        rows = [tuple(r) for r in cur.fetchall()]
        results.append(dict(q=q, columns=cols, rows=rows))
    conn.close()
    return results


def make_db_queries_xlsx(path, results):
    wb = Workbook()
    ws = wb.active
    ws.title = "Запросы"
    ws.append(["№", "Задание", "SQL-запрос", "Кол-во строк", "Результат (кратко)", "Проверка"])
    for res in results:
        q = res["q"]
        preview = "; ".join(
            ", ".join(f"{c}={v}" for c, v in zip(res["columns"], r)) for r in res["rows"][:3])
        if len(res["rows"]) > 3:
            preview += f" … (всего {len(res['rows'])} строк)"
        if not res["rows"]:
            preview = "0 строк"
        ws.append([q["n"], q["task"], q["sql"], len(res["rows"]), preview, q["check"]])
    style_sheet(ws, [5, 40, 62, 10, 58, 44], center_cols=(1, 4))

    for res in results:
        q = res["q"]
        sheet = wb.create_sheet(f"Q{q['n']:02d}")
        sheet.cell(row=1, column=1, value=f"Запрос {q['n']}: {q['task']}").font = TITLE_FONT
        sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(2, len(res["columns"])))
        sheet.cell(row=2, column=1, value=q["sql"]).alignment = Alignment(wrap_text=True, vertical="top")
        sheet.cell(row=2, column=1).font = Font(name="Consolas", size=9)
        sheet.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max(2, len(res["columns"])))
        table_start = 4
        for j, col in enumerate(res["columns"], start=1):
            cell = sheet.cell(row=table_start, column=j, value=col)
            cell.fill = HDR_FILL
            cell.font = HDR_FONT
            cell.border = BORDER
            cell.alignment = CENTER
            sheet.column_dimensions[get_column_letter(j)].width = max(12, min(38, len(col) + 6))
        for i, row in enumerate(res["rows"], start=table_start + 1):
            for j, val in enumerate(row, start=1):
                cell = sheet.cell(row=i, column=j, value=val)
                cell.border = BORDER
                cell.font = BODY_FONT
        if not res["rows"]:
            sheet.cell(row=table_start + 1, column=1, value="0 строк (запрос не вернул данных)")
    wb.save(path)


# ----------------------------------------------------------------------------
# SQL-файлы (MySQL dump демо-базы + queries.sql)
# ----------------------------------------------------------------------------
def sql_literal(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("\\", "\\\\").replace("'", "''") + "'"


def make_sql_files(products, users, carts, cart_items, orders_rows, order_items_rows, payments_rows):
    lines = [
        "-- Демо-база intern_shop (структура под MySQL 8, учебный дамп для сравнения с реальной БД)",
        "-- Реальная БД: host 185.244.48.201, port 3306, user intern, database intern_shop",
        "-- ВАЖНО: демо-дамп — модель. Реальные данные получайте запросами из queries.sql на сервере.",
        "CREATE DATABASE IF NOT EXISTS intern_shop_demo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
        "USE intern_shop_demo;",
        "",
        "DROP TABLE IF EXISTS payments;",
        "DROP TABLE IF EXISTS order_items;",
        "DROP TABLE IF EXISTS orders;",
        "DROP TABLE IF EXISTS cart_items;",
        "DROP TABLE IF EXISTS cart;",
        "DROP TABLE IF EXISTS products;",
        "DROP TABLE IF EXISTS users;",
        "",
        """CREATE TABLE users (
  user_id INT PRIMARY KEY,
  login VARCHAR(50) NOT NULL UNIQUE,
  email VARCHAR(100) NOT NULL,
  phone VARCHAR(20),
  password_hash VARCHAR(255) NOT NULL,
  registered_at DATETIME NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE products (
  product_id INT PRIMARY KEY,
  name VARCHAR(150) NOT NULL,
  description TEXT,
  price DECIMAL(10,2) NOT NULL,
  category VARCHAR(50) NOT NULL,
  manufacturer VARCHAR(50) NOT NULL,
  image_url VARCHAR(255),
  free_shipping TINYINT(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE cart (
  cart_id INT PRIMARY KEY,
  user_id INT NOT NULL,
  created_at DATETIME NOT NULL,
  CONSTRAINT fk_cart_user FOREIGN KEY (user_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE cart_items (
  cart_item_id INT PRIMARY KEY,
  cart_id INT NOT NULL,
  product_id INT NOT NULL,
  quantity INT NOT NULL,
  CONSTRAINT fk_ci_cart FOREIGN KEY (cart_id) REFERENCES cart(cart_id),
  CONSTRAINT fk_ci_product FOREIGN KEY (product_id) REFERENCES products(product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE orders (
  order_id INT PRIMARY KEY,
  user_id INT NOT NULL,
  created_at DATETIME NOT NULL,
  status VARCHAR(20) NOT NULL,
  total DECIMAL(10,2) NOT NULL,
  shipping_fee DECIMAL(10,2) NOT NULL DEFAULT 0,
  CONSTRAINT fk_orders_user FOREIGN KEY (user_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE order_items (
  order_item_id INT PRIMARY KEY,
  order_id INT NOT NULL,
  product_id INT NOT NULL,
  quantity INT NOT NULL,
  price DECIMAL(10,2) NOT NULL,
  CONSTRAINT fk_oi_order FOREIGN KEY (order_id) REFERENCES orders(order_id),
  CONSTRAINT fk_oi_product FOREIGN KEY (product_id) REFERENCES products(product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE payments (
  payment_id INT PRIMARY KEY,
  order_id INT NOT NULL,
  user_id INT NOT NULL,
  card_type VARCHAR(20) NOT NULL,
  card_last4 VARCHAR(4),
  amount DECIMAL(10,2) NOT NULL,
  status VARCHAR(20) NOT NULL,
  paid_at DATETIME,
  CONSTRAINT fk_pay_order FOREIGN KEY (order_id) REFERENCES orders(order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;""",
    ]

    def dump(table, cols, rows):
        lines.append("")
        lines.append(f"-- {table} ({len(rows)} строк)")
        for r in rows:
            vals = ", ".join(sql_literal(v) for v in r)
            lines.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({vals});")

    dump("users", ["user_id", "login", "email", "phone", "password_hash", "registered_at"], users)
    dump("products", ["product_id", "name", "description", "price", "category", "manufacturer",
                      "image_url", "free_shipping"],
         [(p["product_id"], p["name"], p["description"], p["price"], p["category"],
           p["manufacturer"], p["image_url"], p["free_shipping"]) for p in products])
    dump("cart", ["cart_id", "user_id", "created_at"], carts)
    dump("cart_items", ["cart_item_id", "cart_id", "product_id", "quantity"], cart_items)
    dump("orders", ["order_id", "user_id", "created_at", "status", "total", "shipping_fee"], orders_rows)
    dump("order_items", ["order_item_id", "order_id", "product_id", "quantity", "price"], order_items_rows)
    dump("payments", ["payment_id", "order_id", "user_id", "card_type", "card_last4", "amount",
                      "status", "paid_at"], payments_rows)
    (DATA / "intern_shop_mysql.sql").write_text("\n".join(lines) + "\n", encoding="utf-8")

    q = ["-- Запросы к БД intern_shop (T_LAB12). Совместимы с MySQL 8 и SQLite.",
         "-- Подключение: host 185.244.48.201, port 3306, user intern, password intern, database intern_shop",
         "-- Перед выполнением: USE intern_shop;"]
    for item in C.QUERIES:
        q.append("")
        q.append(f"-- Запрос {item['n']}. {item['task']}")
        q.append(f"-- Проверка: {item['check']}")
        q.append(item["sql"])
    (DATA / "queries.sql").write_text("\n".join(q) + "\n", encoding="utf-8")


def main():
    DATA.mkdir(exist_ok=True)
    SCREENS.mkdir(exist_ok=True)
    # копия реального списка товаров из API
    src = Path("C:/tmp/products.json")
    dst = DATA / "products_from_api.json"
    if src.exists() and not dst.exists():
        shutil.copy(src, dst)

    make_checklist(DATA / "01_checklist.xlsx")
    make_testcases(DATA / "02_test_cases.xlsx")
    make_bugs(DATA / "03_bug_reports.xlsx")
    make_test_design(DATA / "04_test_design.xlsx")

    db_path, products, users, carts, cart_items, orders_rows, order_items, payments = make_demo_db()
    results = run_queries(db_path)
    make_db_queries_xlsx(DATA / "05_db_queries.xlsx", results)
    make_sql_files(products, users, carts, cart_items, orders_rows, order_items, payments)

    pw = generate_pairwise(C.PAIRWISE_PARAMS)
    print(f"[OK] Чек-лист: {len(C.CHECKLIST)} проверок")
    print(f"[OK] Тест-кейсы: {len(C.TESTCASES)}")
    print(f"[OK] Дефекты: {len(C.BUGS)}")
    print(f"[OK] Pairwise: {len(pw)} тестов (полный перебор 128)")
    print(f"[OK] БД: {len(products)} товаров, {len(users)} пользователей, {len(orders_rows)} заказов, "
          f"{len(payments)} платежей; запросов: {len(results)}")
    print(f"[OK] Файлы в: {DATA}")


if __name__ == "__main__":
    main()
