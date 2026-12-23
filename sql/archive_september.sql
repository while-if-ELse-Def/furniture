-- Явная транзакция архивации заказов за сентябрь 2025 года.
BEGIN;
CALL furniture.sp_archive_orders();
COMMIT;
