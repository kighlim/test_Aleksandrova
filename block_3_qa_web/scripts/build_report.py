# -*- coding: utf-8 -*-
"""Сборка отчёта otchet.docx для Блока 3 (QA веб-магазина и БД).

Запуск:
    python block_3_qa_web/scripts/build_report.py            # отчёт с пометками [СКРИНШОТ x.y: ...]
    python block_3_qa_web/scripts/build_report.py --embed    # то же + вставка картинок из screens/

При --embed скрипт ищет в screens/ файлы 1.1.png (или .jpg/.jpeg/.bmp/.webp),
заменяет пометку [СКРИНШОТ 1.1: ...] на рисунок с подписью «Рисунок 1.1 — ...».
Если файла нет — пометка остаётся, скрипт пишет предупреждение.
"""
import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SCRIPT_DIR = Path(__file__).resolve().parent
BLOCK = SCRIPT_DIR.parent
DATA = BLOCK / "data"
SCREENS = BLOCK / "screens"
OUT = BLOCK / "otchet.docx"

sys.path.insert(0, str(SCRIPT_DIR))
import content as C  # noqa: E402
from make_tables import generate_pairwise, run_queries  # noqa: E402

# Все скриншоты блока: код -> что скриншотить (для screens/README.txt и проверки)
SHOTS = [
    ("1.1", "Главная страница intern.demoshopping.ru: каталог товаров, шапка сайта, пагинация (адресная строка видна)"),
    ("2.1", "Лист «ЭК и ГЗ» файла data/04_test_design.xlsx (классы эквивалентности и граничные значения логина/пароля)"),
    ("2.2", "Лист «Pairwise исходные» файла data/04_test_design.xlsx (параметры и значения фильтров/сортировки)"),
    ("2.3", "Лист «Pairwise результат» файла data/04_test_design.xlsx (сгенерированные тестовые комбинации)"),
    ("2.4", "Лист «PayPal таблица решений» файла data/04_test_design.xlsx (статусы аккаунта, баланс, действие)"),
    ("3.1", "Чек-лист: файл data/01_checklist.xlsx (лист «Чек-лист», видно колонки USER STORY ID, Статус, BUG ID)"),
    ("4.1", "Файл data/02_test_cases.xlsx (лист «Тест-кейсы») или TMS с тест-кейсами"),
    ("5.1", "Баг-01: главная страница, сортировка «Цена: по возрастанию» — цены идут по убыванию (сначала 1477.00 USD)"),
    ("5.2", "Баг-02: форма /login, логин «ab» + пароль Test1234 — валидация пропускает (видно поле и уведомление/запрос)"),
    ("5.3", "Баг-03: /payment, в поле «Месяц» введено 13 — ошибки валидации нет"),
    ("5.4", "Баг-04: /payment, PayPal с пустым e-mail — сообщение «Укажите действующий emil аккаунта PayPal.»"),
    ("5.5", "Баг-05: /cart — «Цена за шт.: … руб.», «Общая сумма: … руб.» при валюте USD в каталоге"),
    ("5.6", "Баг-06: /history — заголовок «Исторя заказов»"),
    ("5.7", "Баг-07: последняя страница каталога — товар Example Product1881 / Example Manufacturer / Electronics"),
    ("5.8", "Баг-08: /payment, имя «Иван» проходит, фамилия «Иванов» — ошибка валидации"),
    ("5.9", "Список баг-репортов: лист «Дефекты» файла data/03_bug_reports.xlsx (или баг-трекер Jira/TestIT)"),
    ("6.1", "Chrome DevTools, вкладка Network: запросы корзины POST /cart, GET /getCart, PATCH /cart/{id}, DELETE /cart/{id} (виден статус-код)"),
    ("6.2", "Chrome DevTools, вкладка Console: ошибки/предупреждения при работе с корзиной (если есть)"),
    ("6.3", "Chrome DevTools, вкладка Elements: разметка позиции корзины (input.quantity-input, кнопка «Удалить») и счётчика #cart-count"),
    ("7.1", "DBeaver или MySQL Workbench: подключение к 185.244.48.201:3306, БД intern_shop, список таблиц (окно подключения)"),
    ("7.2", "Результат SHOW TABLES; в БД intern_shop (или дерево таблиц в DBeaver)"),
    ("7.3", "Результат запроса 1: SELECT user_id, login, email, phone, registered_at FROM users ORDER BY registered_at DESC;"),
    ("7.4", "Результат запроса 6 (JOIN): содержимое корзины test_user_01 (login, quantity, name, price, item_total)"),
    ("7.5", "Результат запроса 11 (GROUP BY): успешные платежи по card_type (количество и сумма)"),
    ("7.6", "Лист «Запросы» файла data/05_db_queries.xlsx (таблица со всеми 16 запросами и результатами)"),
]

SHOT_RE = re.compile(r"^\[СКРИНШОТ (\d+\.\d+):\s*(.*)\]\s*$")
IMG_EXTS = [".png", ".jpg", ".jpeg", ".bmp", ".webp"]

DARK = RGBColor(0x1F, 0x4E, 0x78)


# ----------------------------------------------------------------------------
# Низкоуровневые помощники python-docx
# ----------------------------------------------------------------------------
def shade(cell_or_p, hex_color):
    el = cell_or_p._tc if hasattr(cell_or_p, "_tc") else cell_or_p._p.get_or_add_pPr()
    pr = el.get_or_add_tcPr() if hasattr(cell_or_p, "_tc") else el
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    pr.append(shd)


def set_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)


def set_cell_margins(table, top=40, bottom=40, left=70, right=70):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for tag, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tblPr.append(mar)


class Report:
    def __init__(self):
        self.doc = Document()
        self.tbl_no = 0
        self.lst_no = 0
        self.fig_no = 0
        self._setup()

    def _setup(self):
        doc = self.doc
        sec = doc.sections[0]
        sec.page_height = Cm(29.7)
        sec.page_width = Cm(21.0)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(1.2)
        sec.top_margin = Cm(1.5)
        sec.bottom_margin = Cm(1.5)

        st = doc.styles["Normal"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        st.paragraph_format.line_spacing = 1.15
        st.paragraph_format.space_after = Pt(4)

        for name, size, color in (("Heading 1", 15, DARK), ("Heading 2", 13, DARK), ("Heading 3", 12, DARK)):
            h = doc.styles[name]
            h.font.name = "Times New Roman"
            h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            h.font.size = Pt(size)
            h.font.bold = True
            h.font.color.rgb = color
            h.paragraph_format.space_before = Pt(10)
            h.paragraph_format.space_after = Pt(4)
            h.paragraph_format.keep_with_next = True

    # --- блоки текста ---
    def h1(self, text, page_break=True):
        if page_break:
            self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        return self.doc.add_heading(text, level=1)

    def h2(self, text):
        return self.doc.add_heading(text, level=2)

    def h3(self, text):
        return self.doc.add_heading(text, level=3)

    def p(self, text="", bold=False, italic=False, size=None, align="justify",
          color=None, space_after=4):
        par = self.doc.add_paragraph()
        par.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
                         "left": WD_ALIGN_PARAGRAPH.LEFT, "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
        par.paragraph_format.space_after = Pt(space_after)
        run = par.add_run(text)
        run.bold = bold
        run.italic = italic
        if size:
            run.font.size = Pt(size)
        if color is not None:
            run.font.color.rgb = color
        return par

    def bullets(self, items):
        for it in items:
            par = self.doc.add_paragraph(style="List Bullet")
            par.paragraph_format.space_after = Pt(2)
            par.add_run(it)

    def caption(self, text):
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        par.paragraph_format.space_before = Pt(6)
        par.paragraph_format.space_after = Pt(2)
        par.paragraph_format.keep_with_next = True
        run = par.add_run(text)
        run.italic = True
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = DARK
        return par

    def table(self, headers, rows, widths=None, font_size=8.5, center_cols=(),
              caption_text=None, header_color="1F4E78", zebra=True, max_rows=None):
        if caption_text:
            self.tbl_no += 1
            self.caption(f"Таблица {self.tbl_no} — {caption_text}")
        doc = self.doc
        t = doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        set_cell_margins(t)
        hdr = t.rows[0]
        set_repeat_header(hdr)
        for j, h in enumerate(headers):
            cell = hdr.cells[j]
            cell.text = ""
            par = cell.paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_after = Pt(0)
            par.paragraph_format.line_spacing = 1.0
            r = par.add_run(str(h))
            r.bold = True
            r.font.size = Pt(font_size)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            shade(cell, header_color)
        use_rows = rows if max_rows is None else rows[:max_rows]
        for i, row in enumerate(use_rows):
            cells = t.add_row().cells
            for j, val in enumerate(row):
                cell = cells[j]
                cell.text = ""
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(0)
                par.paragraph_format.line_spacing = 1.0
                if j in center_cols:
                    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = par.add_run("" if val is None else str(val))
                r.font.size = Pt(font_size)
                if j in center_cols:
                    r.bold = False
                if zebra and i % 2 == 1:
                    shade(cell, "EEF3FA")
                if str(val).strip() in ("Не пройдено", "FAILED", "Failed"):
                    shade(cell, "FCE4D6")
                elif str(val).strip() in ("Пройдено", "PASSED", "Passed") and j in center_cols:
                    shade(cell, "E2EFDA")
        if max_rows is not None and len(rows) > max_rows:
            par = self.doc.add_paragraph()
            r = par.add_run(f"… показано {max_rows} строк из {len(rows)}. Полный результат — в файле data/05_db_queries.xlsx.")
            r.italic = True
            r.font.size = Pt(9)
        if widths:
            for row in t.rows:
                for j, w in enumerate(widths):
                    row.cells[j].width = Cm(w)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def code(self, text, lang="sql", title=None):
        self.lst_no += 1
        name = title or ("SQL-запрос" if lang == "sql" else "Листинг")
        self.caption(f"Листинг {self.lst_no} — {name}")
        par = self.doc.add_paragraph()
        par.paragraph_format.space_after = Pt(6)
        par.paragraph_format.line_spacing = 1.0
        par.paragraph_format.left_indent = Cm(0.3)
        par.paragraph_format.keep_together = True
        shade(par, "F2F2F2")
        lines = text.rstrip("\n").split("\n")
        for i, line in enumerate(lines):
            run = par.add_run(line)
            run.font.name = "Consolas"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            run.font.size = Pt(8)
            if i < len(lines) - 1:
                run.add_break()
        return par

    def shot(self, code, description):
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_before = Pt(4)
        par.paragraph_format.space_after = Pt(6)
        run = par.add_run(f"[СКРИНШОТ {code}: {description}]")
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
        return par

    def save(self, path):
        self.doc.save(path)


def add_table_named(rep, cap_text, headers, rows, **kw):
    """Таблица с подписью «Таблица N — cap_text»."""
    return rep.table(headers, rows, caption_text=cap_text, **kw)


# ----------------------------------------------------------------------------
# Содержимое отчёта
# ----------------------------------------------------------------------------
def build_report(embed=False, verbose=True):
    rep = Report()
    doc = rep.doc

    # ---------------- Титульный лист ----------------
    for _ in range(5):
        rep.p("", align="center")
    rep.p("ОТЧЁТ", bold=True, size=22, align="center")
    rep.p("по блоку 3", size=16, align="center")
    rep.p("«Тестирование веб-магазина и базы данных»", bold=True, size=17, align="center")
    rep.p("Объект тестирования: интернет-магазин https://intern.demoshopping.ru/", size=13, align="center")
    rep.p("База данных: MySQL intern_shop (185.244.48.201:3306)", size=13, align="center")
    for _ in range(6):
        rep.p("", align="center")
    rep.p("Выполнил(а): ____________________________", size=13, align="left")
    rep.p("Группа: ____________________________", size=13, align="left")
    rep.p("Проверил(а): ____________________________", size=13, align="left")
    for _ in range(4):
        rep.p("", align="center")
    rep.p("2026 г.", size=13, align="center")

    # ---------------- Содержание ----------------
    rep.h1("Содержание")
    for line in [
        "1. Объект тестирования и исходные данные",
        "2. Тест-дизайн: классы эквивалентности, граничные значения, Pairwise, таблица решений PayPal",
        "3. Чек-лист",
        "4. Тест-кейсы",
        "5. Дефекты",
        "6. Исследовательское тестирование корзины (Chrome DevTools)",
        "7. Работа с базой данных intern_shop",
        "8. Выводы",
        "Приложение. Состав файлов блока и скриншоты",
    ]:
        rep.p(line, size=12)

    # ---------------- 1. Объект ----------------
    rep.h1("1. Объект тестирования и исходные данные")
    rep.p("Объект тестирования — учебное веб-приложение «Интернет-магазин» (https://intern.demoshopping.ru/), "
          "а также его база данных MySQL intern_shop. Тестирование выполнялось по 8 пользовательским историям "
          "(ID1–ID8) из заданий T_LAB_8–T_LAB_12. Дополнительно по PrIn_Lab_7 выполнены задания по тест-дизайну.")
    add_table_named(rep, "Пользовательские истории (требования)", ["USER STORY ID", "История"],
                    [(k, v) for k, v in C.STORIES.items()], widths=[2.5, 15.5], center_cols=(0,), font_size=9)
    add_table_named(rep, "Параметры окружения и доступа",
                    ["Компонент", "Значение"],
                    [("Сайт", C.SITE + " (главная, /login, /cart, /payment, /history, /products, /products/filter)"),
                     ("Браузер", "Google Chrome 131, ОС Windows 11"),
                     ("Инструменты", "Chrome DevTools (Elements, Network, Console), Microsoft Excel/openpyxl"),
                     ("БД", f"MySQL, host {C.DB_HOST}, port {C.DB_PORT}, user {C.DB_USER}, database {C.DB_NAME}"),
                     ("Клиент БД", "DBeaver / MySQL Workbench"),
                     ("QMS/баг-трекер", "Excel-таблицы блока (могут быть перенесены в TestIT/Jira)")],
                    widths=[4.0, 14.0], font_size=9)
    rep.p("Исходные данные для тест-дизайна взяты из требований и кода клиентской части приложения: "
          "login.js (валидация логина и пароля), app.js (фильтрация и сортировка), cart.js (корзина), "
          "payment.js (валидация оплаты), orders.js и ordersHistory.js (заказы).")
    rep.shot("1.1", "Главная страница intern.demoshopping.ru: каталог товаров, шапка сайта, пагинация (адресная строка видна)")

    # ---------------- 2. Тест-дизайн ----------------
    rep.h1("2. Тест-дизайн")
    rep.h2("2.1 Классы эквивалентности и граничные значения (логин и пароль)")
    rep.p("Требование для полей «Логин» и «Пароль» на странице регистрации: только латиница. "
          "Логин: от 3 до 15 символов, допускаются буквы, цифры и «_». "
          "Пароль: не менее 8 символов, минимум одна буква и одна цифра. "
          "В таблице выделены позитивные и негативные классы, проверены границы 0/1/2/3/4/14/15/16/17/255 "
          "для логина и 0/7/8/9/20 для пароля.")
    rows = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in C.EQ_LOGIN_PASSWORD]
    add_table_named(rep, "Классы эквивалентности и граничные значения", 
                    ["№", "Поле", "Класс / граница", "Тип", "Тестовые данные", "Ожидаемый результат", "Примечание"],
                    rows, widths=[0.8, 1.5, 4.2, 1.7, 2.6, 4.6, 2.6], center_cols=(0, 1, 3), font_size=8)
    rep.p("Найдено расхождение: фактическая проверка логина в login.js — /^[a-zA-Z0-9_]{2,16}$/, "
          "то есть пропускаются 2 символа и 16 символов, хотя текст ошибки требует «от 3 до 15 символов». "
          "Оформлено как дефект BUG-02.")
    rep.shot("2.1", "Лист «ЭК и ГЗ» файла data/04_test_design.xlsx (классы эквивалентности и граничные значения логина/пароля)")

    rep.h2("2.2 Попарное тестирование фильтрации и сортировки (Pairwise)")
    rep.p(C.PAIRWISE_NOTE)
    add_table_named(rep, "Исходные данные для Pairwise (параметры и значения)",
                    ["Параметр", "Значения", "Кол-во"],
                    [(n, ", ".join(v), len(v)) for n, v in C.PAIRWISE_PARAMS],
                    widths=[4.0, 12.5, 1.5], center_cols=(2,), font_size=9)
    rep.shot("2.2", "Лист «Pairwise исходные» файла data/04_test_design.xlsx (параметры и значения фильтров/сортировки)")
    pw_rows = generate_pairwise(C.PAIRWISE_PARAMS)
    rep.p(f"В результате применения алгоритма Pairwise получено {len(pw_rows)} тестовых комбинаций "
          f"вместо {4*4*2*4} при полном переборе (сокращение на {round((1 - len(pw_rows)/128)*100)} %). "
          "Все пары значений параметров покрыты (проверка встроена в скрипт scripts/make_tables.py).")
    add_table_named(rep, "Тестовые комбинации после Pairwise", 
                    ["Тест"] + [p[0] for p in C.PAIRWISE_PARAMS],
                    [[f"PW-{i:02d}"] + list(r) for i, r in enumerate(pw_rows, start=1)],
                    widths=[1.8, 3.4, 3.8, 4.4, 3.6], center_cols=(0, 1, 2, 3, 4), font_size=8.5)
    rep.shot("2.3", "Лист «Pairwise результат» файла data/04_test_design.xlsx (сгенерированные тестовые комбинации)")

    rep.h2("2.3 Таблица решений для модуля оплаты PayPal")
    rep.p("Условия: статус аккаунта PayPal (valid, invalid, blocked) и доступный баланс (нулевой, положительный). "
          "Оплата проходит только при статусе valid и достаточном балансе; во всех остальных случаях транзакция отклоняется.")
    add_table_named(rep, "Таблица решений PayPal (6 правил)",
                    ["№", "Статус аккаунта", "Баланс", "Действие", "Ожидаемый результат"],
                    C.PAYPAL_RULES, widths=[1.0, 2.6, 4.2, 3.6, 6.6], center_cols=(0, 1), font_size=8.5)
    rep.p("Покрытие: 3 статуса × 2 состояния баланса = 6 правил; все комбинации уникальны и покрыты.")
    rep.shot("2.4", "Лист «PayPal таблица решений» файла data/04_test_design.xlsx (статусы аккаунта, баланс, действие)")

    # ---------------- 3. Чек-лист ----------------
    rep.h1("3. Чек-лист")
    total = len(C.CHECKLIST)
    passed = sum(1 for r in C.CHECKLIST if r[5] == "Пройдено")
    failed = total - passed
    rep.p(f"Чек-лист содержит {total} проверок по всем историям ID1–ID8 и атрибуты ID, USER STORY ID, Проверка, Шаги, "
          f"Ожидаемый результат, Статус, BUG ID. Результат прогона: пройдено {passed}, не пройдено {failed}. "
          f"Дефекты: {', '.join(b['id'] for b in C.BUGS)}. Полная версия — data/01_checklist.xlsx.")
    add_table_named(rep, "Статистика чек-листа по пользовательским историям",
                    ["USER STORY ID", "Всего", "Пройдено", "Не пройдено", "BUG ID"],
                    [(us, len([x for x in C.CHECKLIST if x[1] == us]),
                      sum(1 for x in C.CHECKLIST if x[1] == us and x[5] == "Пройдено"),
                      sum(1 for x in C.CHECKLIST if x[1] == us and x[5] == "Не пройдено"),
                      ", ".join(sorted({x[6] for x in C.CHECKLIST if x[1] == us and x[6]})) or "—")
                     for us in C.STORIES] + [("ИТОГО", total, passed, failed, f"{len(C.BUGS)}")],
                    widths=[2.2, 1.8, 2.2, 2.4, 9.0], center_cols=(0, 1, 2, 3, 4), font_size=8.5)
    add_table_named(rep, "Чек-лист (проверки по историям ID1–ID8)",
                    ["ID", "USER STORY ID", "Проверка", "Ожидаемый результат", "Статус", "BUG ID"],
                    [(r[0], r[1], r[2], r[4], r[5], r[6]) for r in C.CHECKLIST],
                    widths=[1.2, 1.3, 6.2, 5.4, 1.9, 1.3], center_cols=(0, 1, 4, 5), font_size=7.5)
    rep.p("Примеры проверок с шагами (полные шаги — в xlsx): «Валидация логина: граница 2 символа» — "
          "открыть /login, ввести логин ab и пароль Test1234, отправить форму; ожидается ошибка валидации. "
          "«Сортировка по цене: по возрастанию» — выбрать price-asc, ожидается порядок цен 50.00 → 1477.00.")
    rep.shot("3.1", "Чек-лист: файл data/01_checklist.xlsx (лист «Чек-лист», видно колонки USER STORY ID, Статус, BUG ID)")

    # ---------------- 4. Тест-кейсы ----------------
    rep.h1("4. Тест-кейсы")
    tc_passed = sum(1 for t in C.TESTCASES if t["status"] == "Пройдено")
    rep.p(f"Разработано {len(C.TESTCASES)} тест-кейсов (требование T_LAB_9 — не менее 10) для всех историй ID1–ID8. "
          f"Пройдено {tc_passed}, не пройдено {len(C.TESTCASES) - tc_passed} (TC-15, BUG-01). "
          "Каждый тест-кейс содержит предусловия, шаги, ожидаемый результат шага, тестовые данные и статус. "
          "Полная таблица — data/02_test_cases.xlsx.")
    for tc in C.TESTCASES:
        par = doc.add_paragraph()
        par.paragraph_format.space_before = Pt(6)
        par.paragraph_format.space_after = Pt(1)
        par.paragraph_format.keep_with_next = True
        r = par.add_run(f"{tc['id']} [{tc['us']}] {tc['title']}")
        r.bold = True
        r.font.size = Pt(10.5)
        r.font.color.rgb = DARK
        r2 = par.add_run(f"  — {tc['priority']}, {tc['status']}" + (f", {tc['bug']}" if tc["bug"] else ""))
        r2.font.size = Pt(9)
        r2.italic = True
        rep.p(f"Предусловия: {tc['precondition']}  |  Тестовые данные: {tc['data']}", size=9, space_after=1)
        add_table_named(rep, f"{tc['id']}: шаги и ожидаемые результаты", ["Шаг", "Действие", "Ожидаемый результат"],
                        [(i, a, e) for i, (a, e) in enumerate(tc["steps"], start=1)],
                        widths=[1.0, 8.0, 9.0], center_cols=(0,), font_size=8.5)
    rep.shot("4.1", "Файл data/02_test_cases.xlsx (лист «Тест-кейсы») или TMS с тест-кейсами")

    # ---------------- 5. Дефекты ----------------
    rep.h1("5. Дефекты")
    rep.p(f"В ходе тестирования заведено {len(C.BUGS)} отчётов о дефектах (требование T_LAB_10 — не менее 5). "
          "Дефекты найдены при прохождении чек-листа, тест-кейсов, по коду клиентской части и при "
          "исследовательском тестировании корзины и оплаты. Полные отчёты — data/03_bug_reports.xlsx.")
    add_table_named(rep, "Сводка дефектов", ["ID", "USER STORY ID", "Заголовок", "Severity", "Priority", "Статус"],
                    [(b["id"], b["us"], b["title"], b["severity"], b["priority"], "Открыт") for b in C.BUGS],
                    widths=[1.5, 2.3, 7.5, 1.7, 1.7, 1.7], center_cols=(0, 1, 3, 4, 5), font_size=8)
    shot_by_bug = {"BUG-01": "5.1", "BUG-02": "5.2", "BUG-03": "5.3", "BUG-04": "5.4",
                   "BUG-05": "5.5", "BUG-06": "5.6", "BUG-07": "5.7", "BUG-08": "5.8"}
    desc_by_code = {c: d for c, d in SHOTS}
    for b in C.BUGS:
        rep.h3(f"{b['id']}. {b['title']}")
        steps = "\n".join(f"{i}. {s}" for i, s in enumerate(b["steps"], start=1))
        add_table_named(rep, f"{b['id']} — описание дефекта", ["Поле", "Значение"],
                        [("USER STORY ID", b["us"]),
                         ("Severity / Priority", f"{b['severity']} / {b['priority']}"),
                         ("Предусловия", b["pre"]),
                         ("Шаги воспроизведения", steps),
                         ("Фактический результат", b["fact"]),
                         ("Ожидаемый результат", b["expected"]),
                         ("Окружение", b["env"]),
                         ("Вложение", b["screen"]),
                         ("Комментарий (код)", b["comment"])],
                        widths=[4.0, 13.8], font_size=8.5)
        code = shot_by_bug[b["id"]]
        rep.shot(code, desc_by_code[code])
    rep.shot("5.9", desc_by_code["5.9"])

    # ---------------- 6. Корзина / DevTools ----------------
    rep.h1("6. Исследовательское тестирование корзины (Chrome DevTools)")
    rep.p("Корзина тестировалась без требований, по исследовательской технике (T_LAB11). "
          "Использовались Chrome DevTools: Elements (разметка корзины, id элементов), "
          "Network (запросы корзины и оплаты), Console (ошибки JS). Дополнительно проанализирован код cart.js, app.js, payment.js.")
    add_table_named(rep, "Наблюдения по корзине и оплате",
                    ["Область", "Что проверено", "Результат"],
                    [("Добавление товара", "POST /cart с {productId, quantity}; ответ и обновление счётчика", "Работает; счётчик обновляется через /getCartCount"),
                     ("Повторное добавление", "Повторный POST /cart того же productId", "Количество суммируется, дубликат позиции не создаётся"),
                     ("Количество в корзине", "PATCH /cart/{id} с quantity; значения 0, -1, текст", "Клиент приводит значение к 1; запрос уходит с quantity ≥ 1"),
                     ("Удаление", "DELETE /cart/{id}", "Позиция удаляется, сумма и счётчик пересчитываются"),
                     ("Валюта", "Сравнение /cart с главной и /payment", "Дефект BUG-05: «руб.» вместо «USD»"),
                     ("Оплата картой", "Валидация номера (16 цифр), месяца, года, CVV, имени и фамилии", "Дефекты BUG-03 (месяц 13), BUG-08 (имя/фамилия)"),
                     ("Оплата PayPal", "Пустой/некорректный e-mail", "Дефект BUG-04 (опечатка «emil»); логика статусов — таблица решений в п. 2.3"),
                     ("Оформление заказа", "Оплата и переход на /history", "После успешной оплаты — редирект на /history; заказ отображается в истории (BUG-06 — опечатка заголовка)"),
                     ("Пустая корзина", "Кнопка «Оформить заказ» без товаров", "Переход на оплату блокируется, показывается сообщение")],
                    widths=[2.8, 6.2, 8.8], font_size=8)
    rep.p("Найденные дефекты: BUG-03, BUG-04, BUG-05, BUG-06, BUG-08 (описания — в разделе 5).")
    rep.shot("6.1", desc_by_code["6.1"])
    rep.shot("6.2", desc_by_code["6.2"])
    rep.shot("6.3", desc_by_code["6.3"])

    # ---------------- 7. БД ----------------
    rep.h1("7. Работа с базой данных intern_shop")
    rep.h2("7.1 Подключение и структура базы данных")
    rep.p("Параметры подключения из задания T_LAB_12:")
    rep.code(f"Hostname: {C.DB_HOST}\nPort:     {C.DB_PORT}\nUsername: {C.DB_USER}\nPassword: {C.DB_PASS}\nDatabase: {C.DB_NAME}\n"
             "Клиент:   DBeaver / MySQL Workbench\n"
             "Проверка подключения: SELECT VERSION(); USE intern_shop; SHOW TABLES;", title="Параметры подключения к MySQL")
    rep.p("Примечание о данных: на момент сборки отчёта порт 3306 сервера 185.244.48.201 был недоступен из внешней сети "
          "(таймаут соединения), поэтому таблицы результатов ниже рассчитаны на локальной демо-копии со структурой intern_shop "
          "(data/intern_shop_demo.sqlite; 51 товар взят из открытого API /products, пользователи/корзины/заказы/платежи — "
          "сгенерированные тестовые данные). SQL-файл data/queries.sql совместим с MySQL 8 и SQLite: его нужно выполнить "
          "на реальном сервере intern_shop и заменить скриншоты 7.3–7.5 фактическими результатами. "
          "MySQL-дамп демо-базы — data/intern_shop_mysql.sql.")
    add_table_named(rep, "Сущности и связи БД intern_shop (модель)",
                    ["Таблица", "Назначение", "Ключевые поля", "Связи"],
                    [("users", "Пользователи магазина", "user_id, login, email, phone, registered_at", "1 → N: cart, orders"),
                     ("products", "Каталог товаров", "product_id, name, price, category, manufacturer, free_shipping", "1 → N: cart_items, order_items"),
                     ("cart", "Корзина пользователя", "cart_id, user_id, created_at", "N → 1: users"),
                     ("cart_items", "Позиции корзины", "cart_item_id, cart_id, product_id, quantity", "N → 1: cart, products"),
                     ("orders", "Заказы", "order_id, user_id, status, total, shipping_fee, created_at", "N → 1: users"),
                     ("order_items", "Состав заказа", "order_item_id, order_id, product_id, quantity, price", "N → 1: orders, products"),
                     ("payments", "Платежи", "payment_id, order_id, user_id, card_type, amount, status", "N → 1: orders, users")],
                    widths=[2.3, 3.6, 6.6, 4.2], font_size=8)
    rep.shot("7.1", desc_by_code["7.1"])
    rep.shot("7.2", desc_by_code["7.2"])

    rep.h2("7.2 Запросы и результаты")
    rep.p("Выполнено 16 SQL-запросов: выборки, фильтрация, JOIN, агрегаты GROUP BY, HAVING, LEFT JOIN, подзапрос, "
          "агрегация по месяцам. Полные результаты и SQL — в data/05_db_queries.xlsx и data/queries.sql.")
    db_path = DATA / "intern_shop_demo.sqlite"
    results = run_queries(db_path) if db_path.exists() else []
    for res in results:
        q = res["q"]
        par = doc.add_paragraph()
        par.paragraph_format.space_before = Pt(6)
        par.paragraph_format.space_after = Pt(1)
        par.paragraph_format.keep_with_next = True
        r = par.add_run(f"Запрос {q['n']}. {q['task']}")
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = DARK
        rep.code(q["sql"], title=f"Запрос {q['n']}")
        rep.p(f"Проверка: {q['check']}. Получено строк: {len(res['rows'])}.", size=9, italic=True, space_after=1)
        headers = res["columns"]
        rows = []
        for row in res["rows"]:
            rows.append(["NULL" if v is None else str(v) for v in row])
        if rows:
            add_table_named(rep, f"Результат запроса {q['n']}", headers, rows,
                            font_size=7.5, max_rows=12)
        else:
            rep.p("Запрос вернул 0 строк (ожидаемо: дублей логинов нет).", size=9)
    for code in ("7.3", "7.4", "7.5", "7.6"):
        rep.shot(code, desc_by_code[code])

    # ---------------- 8. Выводы ----------------
    rep.h1("8. Выводы")
    rep.bullets([
        f"Разработан чек-лист из {total} проверок по 8 пользовательским историям (ID1–ID8); пройдено {passed}, не пройдено {failed}.",
        f"Разработано {len(C.TESTCASES)} тест-кейсов; не пройден TC-15 (сортировка по цене, BUG-01).",
        f"Заведено {len(C.BUGS)} дефектов: 2 Major/High в основном сценарии (сортировка по цене, валидация логина), "
        "1 Major/High в оплате (месяц 13), 5 Minor/Trivial (валюта корзины, опечатки, тестовый товар, имя/фамилия карты).",
        f"По PrIn_Lab_7: составлены таблицы классов эквивалентности и граничных значений (25 строк), "
        f"Pairwise дал {len(pw_rows)} комбинаций вместо 128 (покрытие всех пар достигнуто), "
        "таблица решений PayPal содержит 6 правил.",
        "По T_LAB_12: описана модель БД intern_shop (7 таблиц), выполнено 16 SQL-запросов, результаты сведены в таблицу; "
        "подготовлены data/queries.sql и data/intern_shop_mysql.sql для проверки на реальном сервере.",
        "Основные риски: ошибки в модуле оплаты и сортировке влияют на ключевые сценарии покупки; "
        "рекомендуется исправить BUG-01–BUG-03 в первую очередь и добавить автотесты на валидацию и сортировку.",
    ])

    # ---------------- Приложение ----------------
    rep.h1("Приложение. Состав файлов блока и скриншоты")
    rep.p("Структура папки block_3_qa_web:")
    rep.code(
        "block_3_qa_web/\n"
        "  otchet.docx                  — этот отчёт\n"
        "  README.md                    — краткая инструкция\n"
        "  data/01_checklist.xlsx      — чек-лист (T_LAB_8)\n"
        "  data/02_test_cases.xlsx     — тест-кейсы (T_LAB_9)\n"
        "  data/03_bug_reports.xlsx    — баг-репорты (T_LAB_10, T_LAB_11)\n"
        "  data/04_test_design.xlsx    — тест-дизайн: ЭК/ГЗ, Pairwise, PayPal (PrIn_Lab_7)\n"
        "  data/05_db_queries.xlsx     — 16 SQL-запросов и результаты (T_LAB_12)\n"
        "  data/queries.sql            — те же запросы одним файлом для DBeaver/Workbench\n"
        "  data/intern_shop_mysql.sql  — дамп демо-базы (структура intern_shop + данные)\n"
        "  data/intern_shop_demo.sqlite— локальная демо-база\n"
        "  data/products_from_api.json — 51 товар из GET /products\n"
        "  scripts/make_tables.py      — генерация xlsx, БД и SQL\n"
        "  scripts/build_report.py     — сборка otchet.docx (--embed — вставка скриншотов)\n"
        "  scripts/content.py          — все тексты, таблицы и запросы\n"
        "  screens/                    — скриншоты 1.1.png … 7.6.png",
        lang="text", title="Структура блока")
    add_table_named(rep, "Перечень скриншотов (файл → что снять)",
                    ["Файл", "Что скриншотить"],
                    [(f"screens/{c}.png", d) for c, d in SHOTS],
                    widths=[2.6, 15.2], font_size=8)
    rep.p("После сохранения скриншотов в block_3_qa_web/screens/ выполните: "
          "python block_3_qa_web/scripts/build_report.py --embed — скриншоты автоматически встанут "
          "вместо пометок [СКРИНШОТ x.y: ...] с подписями «Рисунок x.y — ...».", size=10)

    rep.save(OUT)
    if verbose:
        print(f"[OK] Первичная сборка: {OUT} (таблиц: {rep.tbl_no}, листингов: {rep.lst_no})")

    if embed:
        embed_screenshots(verbose=verbose)
    return rep


# ----------------------------------------------------------------------------
# Вставка скриншотов вместо пометок
# ----------------------------------------------------------------------------
def find_image(code):
    for ext in IMG_EXTS:
        p = SCREENS / f"{code}{ext}"
        if p.exists() and p.stat().st_size > 0:
            return p
    return None


def embed_screenshots(verbose=True):
    from docx.text.paragraph import Paragraph
    if not OUT.exists():
        build_report(embed=False, verbose=False)
    doc = Document(OUT)
    inserted, missing = [], []
    for par in list(doc.paragraphs):
        m = SHOT_RE.match(par.text.strip())
        if not m:
            continue
        code, desc = m.group(1), m.group(2).strip()
        img = find_image(code)
        if img is None:
            missing.append(code)
            continue
        # очищаем пометку и вставляем рисунок
        for run in list(par.runs):
            run._element.getparent().remove(run._element)
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_before = Pt(6)
        par.paragraph_format.space_after = Pt(2)
        par.paragraph_format.keep_with_next = True
        run = par.add_run()
        run.add_picture(str(img), width=Cm(16.0))
        cap_par = OxmlElement("w:p")
        par._p.addnext(cap_par)
        caption = Paragraph(cap_par, par._parent)
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption.paragraph_format.space_after = Pt(8)
        r = caption.add_run(f"Рисунок {code} — {desc}")
        r.italic = True
        r.font.size = Pt(9.5)
        inserted.append(code)
    doc.save(OUT)
    if verbose:
        print(f"[OK] Вставлено скриншотов: {len(inserted)} {sorted(inserted, key=lambda s: [int(x) for x in s.split('.')])}")
        if missing:
            print(f"[!] Нет файлов для скриншотов ({len(missing)}): {', '.join(missing)}")
            print(f"    Положите их в {SCREENS} с именами <код>.png (например, 1.1.png) и запустите скрипт снова.")
    return inserted, missing


def write_screens_readme():
    lines = ["Скриншоты для отчёта Блока 3.",
             "Сохраняйте файлы в эту папку с именами: 1.1.png, 2.1.png, 2.2.png и т.д. (формат PNG или JPG).",
             "После сохранения запустите:  python scripts/build_report.py --embed",
             ""]
    for code, desc in SHOTS:
        lines.append(f"{code}.png — {desc}")
    (SCREENS / "README.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Сборка otchet.docx Блока 3")
    ap.add_argument("--embed", action="store_true", help="вставить скриншоты из screens/ вместо пометок")
    args = ap.parse_args()
    write_screens_readme()
    if args.embed:
        # всегда пересобираем шаблон, затем вставляем скриншоты
        build_report(embed=False, verbose=False)
        embed_screenshots(verbose=True)
    else:
        build_report(embed=False, verbose=True)


if __name__ == "__main__":
    main()
