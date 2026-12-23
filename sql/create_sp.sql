SET search_path TO furniture, public;

CREATE OR REPLACE PROCEDURE sp_order_stats(
    p_start_date DATE,
    p_end_date DATE
)
LANGUAGE plpgsql AS $$
BEGIN
    PERFORM set_config('search_path', 'furniture, public', true);
    DELETE FROM order_stats;
    INSERT INTO order_stats (
        customer_id,
        orders_count,
        total_sum
    )
    SELECT
        co.customer_id,
        COUNT(DISTINCT co.id),
        SUM(oi.quantity * oi.unit_price)
    FROM customer_order co
    JOIN order_item oi
        ON co.id = oi.order_id
    WHERE co.order_date BETWEEN p_start_date AND p_end_date
    GROUP BY co.customer_id;
END;
$$;
