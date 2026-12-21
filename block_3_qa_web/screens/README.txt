Скриншоты для отчёта Блока 3.
Сохраняйте файлы в эту папку с именами: 1.1.png, 2.1.png, 2.2.png и т.д. (формат PNG или JPG).
После сохранения запустите:  python scripts/build_report.py --embed

1.1.png — Главная страница intern.demoshopping.ru: каталог товаров, шапка сайта, пагинация (адресная строка видна)
2.1.png — Лист «ЭК и ГЗ» файла data/04_test_design.xlsx (классы эквивалентности и граничные значения логина/пароля)
2.2.png — Лист «Pairwise исходные» файла data/04_test_design.xlsx (параметры и значения фильтров/сортировки)
2.3.png — Лист «Pairwise результат» файла data/04_test_design.xlsx (сгенерированные тестовые комбинации)
2.4.png — Лист «PayPal таблица решений» файла data/04_test_design.xlsx (статусы аккаунта, баланс, действие)
3.1.png — Чек-лист: файл data/01_checklist.xlsx (лист «Чек-лист», видно колонки USER STORY ID, Статус, BUG ID)
4.1.png — Файл data/02_test_cases.xlsx (лист «Тест-кейсы») или TMS с тест-кейсами
5.1.png — Баг-01: главная страница, сортировка «Цена: по возрастанию» — цены идут по убыванию (сначала 1477.00 USD)
5.2.png — Баг-02: форма /login, логин «ab» + пароль Test1234 — валидация пропускает (видно поле и уведомление/запрос)
5.3.png — Баг-03: /payment, в поле «Месяц» введено 13 — ошибки валидации нет
5.4.png — Баг-04: /payment, PayPal с пустым e-mail — сообщение «Укажите действующий emil аккаунта PayPal.»
5.5.png — Баг-05: /cart — «Цена за шт.: … руб.», «Общая сумма: … руб.» при валюте USD в каталоге
5.6.png — Баг-06: /history — заголовок «Исторя заказов»
5.7.png — Баг-07: последняя страница каталога — товар Example Product1881 / Example Manufacturer / Electronics
5.8.png — Баг-08: /payment, имя «Иван» проходит, фамилия «Иванов» — ошибка валидации
5.9.png — Список баг-репортов: лист «Дефекты» файла data/03_bug_reports.xlsx (или баг-трекер Jira/TestIT)
6.1.png — Chrome DevTools, вкладка Network: запросы корзины POST /cart, GET /getCart, PATCH /cart/{id}, DELETE /cart/{id} (виден статус-код)
6.2.png — Chrome DevTools, вкладка Console: ошибки/предупреждения при работе с корзиной (если есть)
6.3.png — Chrome DevTools, вкладка Elements: разметка позиции корзины (input.quantity-input, кнопка «Удалить») и счётчика #cart-count
7.1.png — DBeaver или MySQL Workbench: подключение к 185.244.48.201:3306, БД intern_shop, список таблиц (окно подключения)
7.2.png — Результат SHOW TABLES; в БД intern_shop (или дерево таблиц в DBeaver)
7.3.png — Результат запроса 1: SELECT user_id, login, email, phone, registered_at FROM users ORDER BY registered_at DESC;
7.4.png — Результат запроса 6 (JOIN): содержимое корзины test_user_01 (login, quantity, name, price, item_total)
7.5.png — Результат запроса 11 (GROUP BY): успешные платежи по card_type (количество и сумма)
7.6.png — Лист «Запросы» файла data/05_db_queries.xlsx (таблица со всеми 16 запросами и результатами)
