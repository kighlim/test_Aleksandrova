-- Демо-база intern_shop (структура под MySQL 8, учебный дамп для сравнения с реальной БД)
-- Реальная БД: host 185.244.48.201, port 3306, user intern, database intern_shop
-- ВАЖНО: демо-дамп — модель. Реальные данные получайте запросами из queries.sql на сервере.
CREATE DATABASE IF NOT EXISTS intern_shop_demo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE intern_shop_demo;

DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS cart_items;
DROP TABLE IF EXISTS cart;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- users (12 строк)
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (1, 'test_user_01', 'test_user_01@example.com', '+79000000001', 'h$1$demo', '2026-09-02 10:15:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (2, 'ivan_petrov', 'ivan.petrov@example.com', '+79000000002', 'h$1$demo', '2026-09-10 12:40:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (3, 'anna_smirnova', 'anna.smirnova@example.com', '+79000000003', 'h$1$demo', '2026-09-18 09:05:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (4, 'dmitry_k', 'dmitry.k@example.com', '+79000000004', 'h$1$demo', '2026-10-01 14:22:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (5, 'olga_qa', 'olga.qa@example.com', '+79000000005', 'h$1$demo', '2026-10-07 16:30:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (6, 'serg_shop', 'serg.shop@example.com', '+79000000006', 'h$1$demo', '2026-10-14 11:11:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (7, 'maria_ivanova', 'maria.ivanova@example.com', '+79000000007', 'h$1$demo', '2026-10-21 18:45:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (8, 'alexey_n', 'alexey.n@example.com', '+79000000008', 'h$1$demo', '2026-11-03 08:20:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (9, 'ekaterina_v', 'ekaterina.v@example.com', '+79000000009', 'h$1$demo', '2026-11-12 13:05:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (10, 'pavel_test', 'pavel.test@example.com', '+79000000010', 'h$1$demo', '2026-11-25 19:50:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (11, 'new_user_11', 'new.user11@example.com', '+79000000011', 'h$1$demo', '2026-12-05 10:10:00');
INSERT INTO users (user_id, login, email, phone, password_hash, registered_at) VALUES (12, 'new_user_12', 'new.user12@example.com', '+79000000012', 'h$1$demo', '2026-12-15 15:35:00');

-- products (51 строк)
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (1, 'Huawei iPhone 19', 'Описание для Huawei iPhone 19', 50.0, 'Phones', 'Huawei', '/images/phone.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (2, 'Samsung Active 5', 'Описание для Samsung Active 5', 518.0, 'Watches', 'Samsung', '/images/watches.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (3, 'Samsung Air 12', 'Описание для Samsung Air 12', 1289.0, 'Laptops', 'Samsung', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (4, 'Apple Fit 20', 'Описание для Apple Fit 20', 149.0, 'Watches', 'Apple', '/images/watches.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (5, 'Samsung Book 2', 'Описание для Samsung Book 2', 454.0, 'Laptops', 'Samsung', '/images/laptop.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (6, 'Apple Gaming 10', 'Описание для Apple Gaming 10', 1010.0, 'Laptops', 'Apple', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (7, 'Samsung P30 19', 'Описание для Samsung P30 19', 306.0, 'Phones', 'Samsung', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (8, 'Huawei Book 2', 'Описание для Huawei Book 2', 659.0, 'Laptops', 'Huawei', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (9, 'Xiaomi Watch 8', 'Описание для Xiaomi Watch 8', 1080.0, 'Watches', 'Xiaomi', '/images/watches.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (10, 'Huawei Note 10', 'Описание для Huawei Note 10', 93.0, 'Phones', 'Huawei', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (11, 'Samsung Gear 18', 'Описание для Samsung Gear 18', 920.0, 'Watches', 'Samsung', '/images/watches.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (12, 'Samsung Band 5', 'Описание для Samsung Band 5', 878.0, 'Watches', 'Samsung', '/images/watches.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (13, 'Samsung Gear 3', 'Описание для Samsung Gear 3', 869.0, 'Watches', 'Samsung', '/images/watches.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (14, 'Samsung Band 18', 'Описание для Samsung Band 18', 212.0, 'Watches', 'Samsung', '/images/watches.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (15, 'Apple Ultra 20', 'Описание для Apple Ultra 20', 689.0, 'Laptops', 'Apple', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (16, 'Xiaomi Note 17', 'Описание для Xiaomi Note 17', 451.0, 'Phones', 'Xiaomi', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (17, 'Xiaomi Band 10', 'Описание для Xiaomi Band 10', 849.0, 'Watches', 'Xiaomi', '/images/watches.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (18, 'Apple Gaming 15', 'Описание для Apple Gaming 15', 150.0, 'Laptops', 'Apple', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (19, 'Huawei Fit 3', 'Описание для Huawei Fit 3', 780.0, 'Watches', 'Huawei', '/images/watches.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (20, 'Huawei Active 10', 'Описание для Huawei Active 10', 550.0, 'Watches', 'Huawei', '/images/watches.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (21, 'Huawei iPhone 8', 'Описание для Huawei iPhone 8', 631.0, 'Phones', 'Huawei', '/images/phone.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (22, 'Apple Studio 6', 'Описание для Apple Studio 6', 579.0, 'Laptops', 'Apple', '/images/laptop.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (23, 'Huawei Note 12', 'Описание для Huawei Note 12', 1038.0, 'Phones', 'Huawei', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (24, 'Samsung Mi 10', 'Описание для Samsung Mi 10', 1014.0, 'Phones', 'Samsung', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (25, 'Xiaomi iPhone 7', 'Описание для Xiaomi iPhone 7', 1167.0, 'Phones', 'Xiaomi', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (26, 'Samsung Ultra 3', 'Описание для Samsung Ultra 3', 1116.0, 'Laptops', 'Samsung', '/images/laptop.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (27, 'Apple Galaxy 12', 'Описание для Apple Galaxy 12', 403.0, 'Phones', 'Apple', '/images/phone.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (28, 'Xiaomi Galaxy 3', 'Описание для Xiaomi Galaxy 3', 1452.0, 'Phones', 'Xiaomi', '/images/phone.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (29, 'Xiaomi Note 19', 'Описание для Xiaomi Note 19', 339.0, 'Phones', 'Xiaomi', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (30, 'Huawei Mi 3', 'Описание для Huawei Mi 3', 849.0, 'Phones', 'Huawei', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (31, 'Apple Fit 12', 'Описание для Apple Fit 12', 1127.0, 'Watches', 'Apple', '/images/watches.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (32, 'Huawei Galaxy 5', 'Описание для Huawei Galaxy 5', 1382.0, 'Phones', 'Huawei', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (33, 'Huawei Air 16', 'Описание для Huawei Air 16', 1286.0, 'Laptops', 'Huawei', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (34, 'Huawei P30 9', 'Описание для Huawei P30 9', 1010.0, 'Phones', 'Huawei', '/images/phone.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (35, 'Xiaomi iPhone 6', 'Описание для Xiaomi iPhone 6', 902.0, 'Phones', 'Xiaomi', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (36, 'Samsung P30 2', 'Описание для Samsung P30 2', 65.0, 'Phones', 'Samsung', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (37, 'Huawei Mi 5', 'Описание для Huawei Mi 5', 1434.0, 'Phones', 'Huawei', '/images/phone.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (38, 'Huawei Active 8', 'Описание для Huawei Active 8', 90.0, 'Watches', 'Huawei', '/images/watches.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (39, 'Apple Studio 20', 'Описание для Apple Studio 20', 349.0, 'Laptops', 'Apple', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (40, 'Apple iPhone 11', 'Описание для Apple iPhone 11', 822.0, 'Phones', 'Apple', '/images/phone.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (41, 'Samsung Air 19', 'Описание для Samsung Air 19', 487.0, 'Laptops', 'Samsung', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (42, 'Apple Ultra 4', 'Описание для Apple Ultra 4', 675.0, 'Laptops', 'Apple', '/images/laptop.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (43, 'Xiaomi Pro 9', 'Описание для Xiaomi Pro 9', 977.0, 'Laptops', 'Xiaomi', '/images/laptop.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (44, 'Xiaomi Pro 4', 'Описание для Xiaomi Pro 4', 1284.0, 'Laptops', 'Xiaomi', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (45, 'Huawei Mi 1', 'Описание для Huawei Mi 1', 1313.0, 'Phones', 'Huawei', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (46, 'Apple iPhone 11', 'Описание для Apple iPhone 11', 312.0, 'Phones', 'Apple', '/images/phone.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (47, 'Huawei Book 3', 'Описание для Huawei Book 3', 393.0, 'Laptops', 'Huawei', '/images/laptop.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (48, 'Apple Watch 11', 'Описание для Apple Watch 11', 1196.0, 'Watches', 'Apple', '/images/watches.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (49, 'Apple Fit 10', 'Описание для Apple Fit 10', 1477.0, 'Watches', 'Apple', '/images/watches.webp', 1);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (50, 'Huawei Mi 3', 'Описание для Huawei Mi 3', 293.0, 'Phones', 'Huawei', '/images/phone.webp', 0);
INSERT INTO products (product_id, name, description, price, category, manufacturer, image_url, free_shipping) VALUES (1273, 'Example Product1881', 'This is an example product.', 100.0, 'Electronics', 'Example Manufacturer', 'http://example.com/image.jpg', 1);

-- cart (5 строк)
INSERT INTO cart (cart_id, user_id, created_at) VALUES (1, 1, '2026-12-10 10:00:00');
INSERT INTO cart (cart_id, user_id, created_at) VALUES (2, 2, '2026-12-11 11:00:00');
INSERT INTO cart (cart_id, user_id, created_at) VALUES (3, 3, '2026-12-12 12:00:00');
INSERT INTO cart (cart_id, user_id, created_at) VALUES (4, 5, '2026-12-13 13:00:00');
INSERT INTO cart (cart_id, user_id, created_at) VALUES (5, 8, '2026-12-14 14:00:00');

-- cart_items (11 строк)
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (1, 1, 1, 2);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (2, 1, 5, 1);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (3, 1, 20, 3);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (4, 2, 2, 1);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (5, 2, 12, 1);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (6, 3, 3, 1);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (7, 3, 7, 2);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (8, 4, 9, 1);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (9, 5, 11, 4);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (10, 5, 15, 1);
INSERT INTO cart_items (cart_item_id, cart_id, product_id, quantity) VALUES (11, 5, 33, 2);

-- orders (24 строк)
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (1, 1, '2026-10-05 10:12:00', 'paid', 504.0, 0.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (2, 1, '2026-10-11 12:30:00', 'paid', 1100.0, 0.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (3, 1, '2026-10-19 15:40:00', 'paid', 1601.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (4, 2, '2026-10-24 09:05:00', 'paid', 1402.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (5, 2, '2026-11-01 17:20:00', 'cancelled', 2166.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (6, 3, '2026-11-04 11:15:00', 'paid', 1537.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (7, 5, '2026-11-08 13:45:00', 'paid', 2304.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (8, 5, '2026-11-12 16:10:00', 'paid', 1675.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (9, 6, '2026-11-15 10:05:00', 'paid', 1087.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (10, 6, '2026-11-19 14:50:00', 'paid', 1359.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (11, 7, '2026-11-22 12:25:00', 'paid', 1005.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (12, 7, '2026-11-26 18:05:00', 'paid', 786.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (13, 8, '2026-11-29 09:35:00', 'paid', 1210.0, 0.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (14, 9, '2026-12-02 11:55:00', 'paid', 1044.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (15, 9, '2026-12-04 15:15:00', 'paid', 3354.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (16, 10, '2026-12-06 10:45:00', 'paid', 1116.0, 0.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (17, 1, '2026-12-08 13:05:00', 'paid', 1855.0, 0.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (18, 2, '2026-12-10 16:40:00', 'failed', 345.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (19, 3, '2026-12-12 12:10:00', 'paid', 1982.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (20, 5, '2026-12-14 14:30:00', 'paid', 1488.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (21, 6, '2026-12-15 17:50:00', 'paid', 1292.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (22, 7, '2026-12-16 09:25:00', 'paid', 1918.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (23, 8, '2026-12-18 11:35:00', 'paid', 1505.0, 6.0);
INSERT INTO orders (order_id, user_id, created_at, status, total, shipping_fee) VALUES (24, 9, '2026-12-20 15:55:00', 'paid', 445.0, 6.0);

-- order_items (41 строк)
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (1, 1, 1, 1, 50.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (2, 1, 5, 1, 454.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (3, 2, 20, 2, 550.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (4, 3, 3, 1, 1289.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (5, 3, 7, 1, 306.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (6, 4, 2, 1, 518.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (7, 4, 12, 1, 878.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (8, 5, 9, 2, 1080.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (9, 6, 3, 1, 1289.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (10, 6, 4, 1, 149.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (11, 6, 10, 1, 93.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (12, 7, 11, 1, 920.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (13, 7, 15, 2, 689.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (14, 8, 6, 1, 1010.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (15, 8, 8, 1, 659.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (16, 9, 13, 1, 869.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (17, 9, 14, 1, 212.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (18, 10, 16, 3, 451.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (19, 11, 17, 1, 849.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (20, 11, 18, 1, 150.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (21, 12, 19, 1, 780.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (22, 13, 21, 1, 631.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (23, 13, 22, 1, 579.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (24, 14, 23, 1, 1038.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (25, 15, 24, 1, 1014.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (26, 15, 25, 2, 1167.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (27, 16, 26, 1, 1116.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (28, 17, 27, 1, 403.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (29, 17, 28, 1, 1452.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (30, 18, 29, 1, 339.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (31, 19, 30, 1, 849.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (32, 19, 31, 1, 1127.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (33, 20, 32, 1, 1382.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (34, 20, 1, 2, 50.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (35, 21, 33, 1, 1286.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (36, 22, 34, 1, 1010.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (37, 22, 35, 1, 902.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (38, 23, 36, 1, 65.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (39, 23, 37, 1, 1434.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (40, 24, 38, 1, 90.0);
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, price) VALUES (41, 24, 39, 1, 349.0);

-- payments (23 строк)
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (1, 1, 1, 'Paypal', NULL, 504.0, 'success', '2026-10-05 10:12:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (2, 2, 1, 'VISA', '1409', 1100.0, 'success', '2026-10-11 12:30:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (3, 3, 1, 'Paypal', NULL, 1601.0, 'success', '2026-10-19 15:40:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (4, 4, 2, 'MasterCard', '5012', 1402.0, 'success', '2026-10-24 09:05:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (5, 6, 3, 'VISA', '3286', 1537.0, 'success', '2026-11-04 11:15:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (6, 7, 5, 'Paypal', NULL, 2304.0, 'success', '2026-11-08 13:45:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (7, 8, 5, 'VISA', '9935', 1675.0, 'success', '2026-11-12 16:10:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (8, 9, 6, 'VISA', '7912', 1087.0, 'success', '2026-11-15 10:05:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (9, 10, 6, 'VISA', '1488', 1359.0, 'success', '2026-11-19 14:50:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (10, 11, 7, 'VISA', '4582', 1005.0, 'success', '2026-11-22 12:25:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (11, 12, 7, 'VISA', '9279', 786.0, 'success', '2026-11-26 18:05:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (12, 13, 8, 'Paypal', NULL, 1210.0, 'success', '2026-11-29 09:35:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (13, 14, 9, 'VISA', '4257', 1044.0, 'success', '2026-12-02 11:55:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (14, 15, 9, 'Paypal', NULL, 3354.0, 'success', '2026-12-04 15:15:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (15, 16, 10, 'Paypal', NULL, 1116.0, 'success', '2026-12-06 10:45:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (16, 17, 1, 'Paypal', NULL, 1855.0, 'success', '2026-12-08 13:05:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (17, 18, 2, 'Paypal', NULL, 345.0, 'failed', NULL);
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (18, 19, 3, 'MasterCard', '4611', 1982.0, 'success', '2026-12-12 12:10:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (19, 20, 5, 'MasterCard', '5557', 1488.0, 'success', '2026-12-14 14:30:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (20, 21, 6, 'VISA', '3615', 1292.0, 'success', '2026-12-15 17:50:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (21, 22, 7, 'Paypal', NULL, 1918.0, 'success', '2026-12-16 09:25:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (22, 23, 8, 'MasterCard', '6574', 1505.0, 'success', '2026-12-18 11:35:00');
INSERT INTO payments (payment_id, order_id, user_id, card_type, card_last4, amount, status, paid_at) VALUES (23, 24, 9, 'MasterCard', '3547', 445.0, 'success', '2026-12-20 15:55:00');
