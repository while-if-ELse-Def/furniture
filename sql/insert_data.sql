SET search_path TO furniture, public;

INSERT INTO unit (id, name, full_name) VALUES
(1, 'шт','штука'),
(2, 'м²','метр в квадрате'),
(3, 'м','метр'),
(4, 'компл','комплект');

INSERT INTO category (id, name) VALUES
(1, 'Плитные материалы'),
(2, 'Кромочные материалы'),
(3, 'Мебельная фурнитура');

INSERT INTO manufacturer (id, name) VALUES
(1, 'Югра-Плит'),
(2, 'Завод Металлист'),
(3, 'ООО Партнёр');

INSERT INTO material (id, code, name, unit_id, category_id, manufacturer_id, price) VALUES
(1, 'МФ-00000010', 'ЛДСП 16 мм', 2, 1, 1, 1200),
(2, 'МФ-00000011', 'Кромка ПВХ', 3, 2, 3, 45),
(3, 'МФ-00000012', 'Петли мебельные', 1, 3, 2, 180),
(4, 'МФ-00000013', 'Направляющие', 4, 3, 2, 950),
(5, 'МФ-00000014', 'Ручки мебельные', 1, 3, 2, 250);

INSERT INTO product(id, code, name, unit_id, price, discount, in_stock, photo_path) VALUES
(1, 'МФ-00000001', 'Шкаф-купе «Классик»', 1, 18500, 0, TRUE, NULL),
(2, 'МФ-00000002', 'Стол письменный «Офис»', 1, 7200, 20, TRUE, 'assets/desk.png'),
(3, 'МФ-00000003', 'Стул офисный «Комфорт»', 1, 2900, 0, FALSE, NULL);

INSERT INTO customer (id, name, inn, address, phone, salesman, buyer) VALUES
('0000000101', 'ООО Офис-Стиль', '6671234567', 'г. Екатеринбург, ул. Ленина, 10', '+79123456789', FALSE, TRUE),
('0000000102', 'ООО Дом-Комфорт', '5901234567', 'г. Пермь, ул. Мира, 25', '+79123456789', FALSE, TRUE),
('0000000103', 'ООО Мебель-Опт', '7412345678', 'г. Челябинск, ул. Кирова, 5', '+79323456789', TRUE, TRUE),
('0000000104', 'ИП Иванов И.И.', '590123456789', 'г. Соликамск, ул. Северная, 3', '+79423456789', FALSE, TRUE);

INSERT INTO specification (id, product_id) VALUES
(1, 1),
(2, 2),
(3, 3);

INSERT INTO specification_item (id, specification_id, material_id, quantity) VALUES
(1, 1, 1, 2.5),
(2, 1, 2, 8),
(3, 1, 3, 4),
(4, 1, 4, 2),
(5, 1, 5, 2),
(6, 2, 1, 1.2),
(7, 2, 2, 4),
(8, 2, 5, 2),
(9, 3, 1, 0.3),
(10, 3, 2, 2);

INSERT INTO customer_order(id, order_date, customer_id) VALUES
(7, '2025-09-12', '0000000101'),
(8, '2025-08-20', '0000000102'),
(9, '2025-09-20', '0000000103');

INSERT INTO order_item (id, order_id, product_id, quantity, unit_price) VALUES
(1, 7, 1, 2, 18500),
(2, 7, 2, 3, 7200),
(3, 7, 3, 6, 2900),
(4, 8, 2, 1, 7200),
(5, 9, 3, 2, 2900);

INSERT INTO production (id, production_date, order_item_id, product_id, specification_id, quantity) VALUES
(1, '2025-09-15', 1, 1, 1, 1),
(2, '2025-08-21', 4, 2, 2, 1),
(3, '2025-09-21', 5, 3, 3, 2);

INSERT INTO app_user (id, login, password_hash, full_name) VALUES
(1, 'admin', crypt('admin_pass', gen_salt('bf')), 'Слащева Александра Геннадьевна'),
(2, 'manager', crypt('manager_pass', gen_salt('bf')), 'Иванова Мария Петровна'),
(3, 'guest_login', crypt('guest_pass', gen_salt('bf')), 'Гость');
