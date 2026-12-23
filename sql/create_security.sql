SET search_path TO furniture, public;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'furn_admin') THEN
        CREATE ROLE furn_admin LOGIN PASSWORD 'furn_admin_pass';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'furn_manager') THEN
        CREATE ROLE furn_manager LOGIN PASSWORD 'furn_manager_pass';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'furn_guest') THEN
        CREATE ROLE furn_guest LOGIN PASSWORD 'furn_guest_pass';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE furniture TO furn_admin, furn_manager, furn_guest;
GRANT USAGE ON SCHEMA furniture TO furn_admin, furn_manager, furn_guest;

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA furniture TO furn_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA furniture TO furn_admin;
GRANT EXECUTE ON ALL PROCEDURES IN SCHEMA furniture TO furn_admin;

GRANT SELECT, INSERT, UPDATE, DELETE ON
    unit, category, manufacturer, product, material,
    customer, customer_order, order_item,
    specification, specification_item, production, order_stats
TO furn_manager;
GRANT SELECT ON v_product_cost TO furn_manager;
GRANT EXECUTE ON PROCEDURE sp_order_stats(DATE, DATE) TO furn_manager;
GRANT EXECUTE ON PROCEDURE sp_archive_orders() TO furn_manager;

-- Гость видит номенклатуру и не видит ИНН, адрес и телефон заказчика.
GRANT SELECT ON product, unit, category, manufacturer, v_product_cost TO furn_guest;
GRANT SELECT (id, name, salesman, buyer) ON customer TO furn_guest;
REVOKE ALL ON app_user FROM furn_guest;
REVOKE ALL ON app_user FROM furn_manager;
