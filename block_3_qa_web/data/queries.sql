-- Запросы к БД intern_shop (T_LAB12). Совместимы с MySQL 8 и SQLite.
-- Подключение: host 185.244.48.201, port 3306, user intern, password intern, database intern_shop
-- Перед выполнением: USE intern_shop;

-- Запрос 1. Все пользователи магазина (логин, e-mail, телефон, дата регистрации)
-- Проверка: Список пользователей без дублей, отсортирован по дате регистрации.
SELECT user_id, login, email, phone, registered_at
FROM users
ORDER BY registered_at DESC;

-- Запрос 2. Сколько всего пользователей и период регистрации
-- Проверка: Одна строка: количество пользователей и границы периода.
SELECT COUNT(*) AS users_count,
       MIN(registered_at) AS first_registration,
       MAX(registered_at) AS last_registration
FROM users;

-- Запрос 3. Товары дороже 500 USD, от самых дорогих
-- Проверка: Все строки с price > 500, сортировка по убыванию цены.
SELECT product_id, name, category, manufacturer, price
FROM products
WHERE price > 500
ORDER BY price DESC;

-- Запрос 4. Сводка по категориям: количество товаров, средняя, минимальная и максимальная цена
-- Проверка: По одной строке на категорию; сумма products_count равна общему числу товаров.
SELECT category,
       COUNT(*) AS products_count,
       ROUND(AVG(price), 2) AS avg_price,
       MIN(price) AS min_price,
       MAX(price) AS max_price
FROM products
GROUP BY category
ORDER BY products_count DESC;

-- Запрос 5. Товары с бесплатной доставкой
-- Проверка: Только товары с free_shipping = 1, отсортированы по цене.
SELECT product_id, name, price, category, manufacturer
FROM products
WHERE free_shipping = 1
ORDER BY price;

-- Запрос 6. Содержимое корзины пользователя test_user_01
-- Проверка: Позиции корзины с ценой за штуку и суммой по позиции.
SELECT u.login, ci.quantity, p.name, p.price,
       ROUND(ci.quantity * p.price, 2) AS item_total
FROM users u
JOIN cart c ON c.user_id = u.user_id
JOIN cart_items ci ON ci.cart_id = c.cart_id
JOIN products p ON p.product_id = ci.product_id
WHERE u.login = 'test_user_01'
ORDER BY item_total DESC;

-- Запрос 7. Сумма корзины по каждому пользователю
-- Проверка: Пользователи с непустой корзиной; cart_total = сумме quantity * price.
SELECT u.login,
       SUM(ci.quantity) AS items_total,
       ROUND(SUM(ci.quantity * p.price), 2) AS cart_total
FROM users u
JOIN cart c ON c.user_id = u.user_id
JOIN cart_items ci ON ci.cart_id = c.cart_id
JOIN products p ON p.product_id = ci.product_id
GROUP BY u.login
ORDER BY cart_total DESC;

-- Запрос 8. Заказы пользователя test_user_01
-- Проверка: Заказы пользователя, от новых к старым.
SELECT o.order_id, o.created_at, o.status, o.total, o.shipping_fee
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE u.login = 'test_user_01'
ORDER BY o.created_at DESC;

-- Запрос 9. Состав последнего заказа
-- Проверка: Строки заказа с максимальным номером; сумма line_total равна total заказа.
SELECT o.order_id, p.name, oi.quantity, oi.price,
       ROUND(oi.quantity * oi.price, 2) AS line_total
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.order_id = (SELECT MAX(order_id) FROM orders)
ORDER BY line_total DESC;

-- Запрос 10. Неуспешные платежи
-- Проверка: Только платежи со статусом failed.
SELECT payment_id, order_id, card_type, amount, status, paid_at
FROM payments
WHERE status = 'failed'
ORDER BY amount DESC;

-- Запрос 11. Успешные платежи по типам карт: количество и сумма
-- Проверка: По одной строке на VISA / MasterCard / Paypal.
SELECT card_type,
       COUNT(*) AS payments_count,
       ROUND(SUM(amount), 2) AS total_amount
FROM payments
WHERE status = 'success'
GROUP BY card_type
ORDER BY total_amount DESC;

-- Запрос 12. Пользователи, у которых ещё нет заказов
-- Проверка: Пользователи без единого заказа.
SELECT u.user_id, u.login, u.registered_at
FROM users u
LEFT JOIN orders o ON o.user_id = u.user_id
WHERE o.order_id IS NULL
ORDER BY u.user_id;

-- Запрос 13. Товары, которые ни разу не заказывали
-- Проверка: Товары без продаж.
SELECT p.product_id, p.name, p.category, p.price
FROM products p
LEFT JOIN order_items oi ON oi.product_id = p.product_id
WHERE oi.order_item_id IS NULL
ORDER BY p.product_id;

-- Запрос 14. Выручка по оплаченным заказам, число заказов и средний чек
-- Проверка: Одна строка с агрегатами по paid-заказам.
SELECT COUNT(*) AS paid_orders,
       ROUND(SUM(total), 2) AS revenue_paid,
       ROUND(AVG(total), 2) AS avg_order
FROM orders
WHERE status = 'paid';

-- Запрос 15. Проверка дублей логинов
-- Проверка: Ожидается 0 строк (логин уникален).
SELECT login, COUNT(*) AS cnt
FROM users
GROUP BY login
HAVING COUNT(*) > 1;

-- Запрос 16. Количество и сумма заказов по месяцам
-- Проверка: Разбивка по месяцам, итоговая сумма равна сумме всех заказов.
SELECT SUBSTR(created_at, 1, 7) AS ym,
       COUNT(*) AS orders_count,
       ROUND(SUM(total), 2) AS total_amount
FROM orders
GROUP BY SUBSTR(created_at, 1, 7)
ORDER BY ym;
