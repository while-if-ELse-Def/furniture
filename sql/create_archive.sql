SET search_path TO furniture, public;

CREATE OR REPLACE PROCEDURE sp_archive_orders()
LANGUAGE plpgsql AS $$
DECLARE
    v_ids INTEGER[];
BEGIN
    PERFORM set_config('search_path', 'furniture, public', true);
    SELECT COALESCE(ARRAY_AGG(id), ARRAY[]::INTEGER[])
    INTO v_ids
    FROM customer_order
    WHERE order_date >= DATE '2025-09-01'
      AND order_date < DATE '2025-10-01';

    INSERT INTO order_september (id, order_date, customer_id, total, total_cost)
    SELECT id, order_date, customer_id, total, total_cost
    FROM customer_order
    WHERE id = ANY(v_ids);

    INSERT INTO order_september_item (id, order_id, product_id, quantity, unit_price)
    SELECT id, order_id, product_id, quantity, unit_price
    FROM order_item
    WHERE order_id = ANY(v_ids);

    UPDATE production
    SET order_item_id = NULL
    WHERE order_item_id IN (
        SELECT id FROM order_item WHERE order_id = ANY(v_ids)
    );

    DELETE FROM order_item WHERE order_id = ANY(v_ids);
    DELETE FROM customer_order WHERE id = ANY(v_ids);
END;
$$;
