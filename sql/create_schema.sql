CREATE SCHEMA IF NOT EXISTS furniture;
SET search_path TO furniture, public;

CREATE TABLE unit (
    id INTEGER PRIMARY KEY,
    name VARCHAR(10) NOT NULL,
    full_name VARCHAR(30) NOT NULL
);
CREATE TABLE category (
    id INTEGER PRIMARY KEY,
    name VARCHAR(150) NOT NULL
);
CREATE TABLE manufacturer (
    id INTEGER PRIMARY KEY,
    name VARCHAR(150) NOT NULL
);
CREATE TABLE product (
    id INTEGER PRIMARY KEY,
    code VARCHAR(20) UNIQUE,
    name VARCHAR(100) NOT NULL,
    unit_id INTEGER NOT NULL REFERENCES unit(id),
    price DECIMAL(8, 2) NOT NULL CHECK (price >= 0),
    discount NUMERIC(5, 2) NOT NULL DEFAULT 0
        CHECK (discount >= 0 AND discount <= 100),
    in_stock BOOLEAN NOT NULL DEFAULT TRUE,
    photo_path VARCHAR(255)
);
CREATE TABLE material (
    id INTEGER PRIMARY KEY,
    code VARCHAR(20) UNIQUE,
    name VARCHAR(100) NOT NULL,
    unit_id INTEGER NOT NULL REFERENCES unit(id),
    category_id INTEGER NOT NULL REFERENCES category(id),
    manufacturer_id INTEGER NOT NULL REFERENCES manufacturer(id),
    price DECIMAL(8, 2) NOT NULL CHECK (price >= 0)
);
CREATE TABLE customer (
    id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    inn VARCHAR(12),
    address VARCHAR(250),
    phone VARCHAR(20),
    salesman BOOLEAN DEFAULT FALSE,
    buyer BOOLEAN DEFAULT FALSE
);
CREATE TABLE customer_order (
    id INTEGER PRIMARY KEY,
    order_date DATE NOT NULL,
    customer_id VARCHAR(10) NOT NULL REFERENCES customer(id),
    total NUMERIC(8,2) NOT NULL DEFAULT 0,
    total_cost NUMERIC(8,2) NOT NULL DEFAULT 0
);
CREATE TABLE order_item (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES customer_order(id),
    product_id INTEGER NOT NULL REFERENCES product(id),
    quantity DECIMAL(8, 3) NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(8, 2) NOT NULL CHECK (unit_price >= 0)
);
CREATE TABLE specification (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL UNIQUE REFERENCES product(id)
);
CREATE TABLE specification_item (
    id INTEGER PRIMARY KEY,
    specification_id INTEGER NOT NULL REFERENCES specification(id),
    material_id INTEGER NOT NULL REFERENCES material(id),
    quantity DECIMAL(8, 3) NOT NULL CHECK (quantity > 0),
    UNIQUE (specification_id, material_id)
);
CREATE TABLE production (
    id INTEGER PRIMARY KEY,
    production_date DATE NOT NULL,
    order_item_id INTEGER NULL REFERENCES order_item(id),
    product_id INTEGER NOT NULL REFERENCES product(id),
    specification_id INTEGER NOT NULL REFERENCES specification(id),
    quantity DECIMAL(8, 3) NOT NULL CHECK (quantity > 0));

CREATE TABLE order_stats (
    customer_id VARCHAR(10) PRIMARY KEY
        REFERENCES customer(id) ON DELETE CASCADE,
    orders_count INTEGER NOT NULL DEFAULT 0,
    total_sum NUMERIC(14, 2) NOT NULL DEFAULT 0
);

CREATE TABLE app_user (
    id INTEGER PRIMARY KEY,
    login VARCHAR(50) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(150) NOT NULL
);

CREATE TABLE order_september (
    id INTEGER PRIMARY KEY,
    order_date DATE NOT NULL,
    customer_id VARCHAR(10) NOT NULL,
    total NUMERIC(8, 2) NOT NULL,
    total_cost NUMERIC(8, 2) NOT NULL,
    archived_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_september_item (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES order_september(id),
    product_id INTEGER NOT NULL,
    quantity DECIMAL(8, 3) NOT NULL,
    unit_price DECIMAL(8, 2) NOT NULL
);

CREATE INDEX idx_product_unit ON product(unit_id);
CREATE INDEX idx_material_unit ON material(unit_id);
CREATE INDEX idx_material_category ON material(category_id);
CREATE INDEX idx_material_manufacturer ON material(manufacturer_id);
CREATE INDEX idx_order_customer ON customer_order(customer_id);
CREATE INDEX idx_order_date ON customer_order(order_date);
CREATE INDEX idx_item_order ON order_item(order_id);
CREATE INDEX idx_item_product ON order_item(product_id);
CREATE INDEX idx_spec_item_material ON specification_item(material_id);
CREATE INDEX idx_production_product ON production(product_id);
CREATE INDEX idx_production_spec ON production(specification_id);
CREATE INDEX idx_production_item ON production(order_item_id);

CREATE VIEW v_product_cost AS
SELECT
    p.id,
    p.code,
    p.name,
    p.price AS sale_price,
    COALESCE(SUM(si.quantity * m.price), 0) AS cost_price,
    p.price - COALESCE(SUM(si.quantity * m.price), 0) AS margin
FROM product p
LEFT JOIN specification s ON s.product_id = p.id
LEFT JOIN specification_item si ON si.specification_id = s.id
LEFT JOIN material m ON m.id = si.material_id
GROUP BY p.id, p.code, p.name, p.price;
