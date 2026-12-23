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
    code VARCHAR(20),
    name VARCHAR(100) NOT NULL,
    unit_id INTEGER NOT NULL REFERENCES unit(id),
    price DECIMAL(8, 2) NOT NULL CHECK (price >= 0)
);
CREATE TABLE material (
    id INTEGER PRIMARY KEY,
    code VARCHAR(20),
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
    product_id INTEGER NOT NULL REFERENCES product(id)
);
CREATE TABLE specification_item (
    id INTEGER PRIMARY KEY,
    specification_id INTEGER NOT NULL REFERENCES specification(id),
    material_id INTEGER NOT NULL REFERENCES material(id),
    quantity DECIMAL(8, 3) NOT NULL CHECK (quantity > 0)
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
