SET search_path TO furniture, public;

-- Триггер пересчитывает total и total_cost заказа.
-- Имя trg_order_total — имя из задания. Функция учитывает себестоимость по спецификации.
CREATE OR REPLACE FUNCTION fn_update_order_cost()
RETURNS TRIGGER AS $$
DECLARE
    v_order_id INTEGER;
BEGIN
    PERFORM set_config('search_path', 'furniture, public', true);
    -- CREATE для строкового триггера не существует.
    -- Создание строки обрабатывается операцией INSERT.
    IF TG_OP = 'INSERT' THEN
        v_order_id := NEW.order_id;
    ELSIF TG_OP = 'DELETE' THEN
        v_order_id := OLD.order_id;
    ELSIF TG_OP = 'UPDATE' THEN
        v_order_id := NEW.order_id;
    ELSE
        RAISE EXCEPTION 'Unsupported trigger operation: %', TG_OP;
    END IF;

    UPDATE customer_order
    SET
        total = COALESCE(
            (
                SELECT SUM(oi.quantity * oi.unit_price)
                FROM order_item oi
                WHERE oi.order_id = v_order_id
            ),
            0
        ),
        total_cost = COALESCE(
            (
                SELECT SUM(
                    oi.quantity * si.quantity * m.price
                )
                FROM order_item oi
                JOIN specification s
                    ON s.product_id = oi.product_id
                JOIN specification_item si
                    ON si.specification_id = s.id
                JOIN material m
                    ON m.id = si.material_id
                WHERE oi.order_id = v_order_id
            ),
            0
        )
    WHERE id = v_order_id;

    IF TG_OP = 'UPDATE'
       AND OLD.order_id IS DISTINCT FROM NEW.order_id THEN

        UPDATE customer_order
        SET
            total = COALESCE(
                (
                    SELECT SUM(oi.quantity * oi.unit_price)
                    FROM order_item oi
                    WHERE oi.order_id = OLD.order_id
                ),
                0
            ),
            total_cost = COALESCE(
                (
                    SELECT SUM(
                        oi.quantity * si.quantity * m.price
                    )
                    FROM order_item oi
                    JOIN specification s
                        ON s.product_id = oi.product_id
                    JOIN specification_item si
                        ON si.specification_id = s.id
                    JOIN material m
                        ON m.id = si.material_id
                    WHERE oi.order_id = OLD.order_id
                ),
                0
            )
        WHERE id = OLD.order_id;
    END IF;

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    ELSE
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- Делаем скрипт повторно запускаемым
DROP TRIGGER IF EXISTS trg_order_total ON order_item;

CREATE TRIGGER trg_order_total
AFTER INSERT OR UPDATE OR DELETE ON order_item
FOR EACH ROW
EXECUTE FUNCTION fn_update_order_cost();