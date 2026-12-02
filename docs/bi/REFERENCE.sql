-- SQLite read-only. Solo agregados de la simulacion; no regenerar el Warehouse.
SELECT 'orders' AS entity, COUNT(*) AS rows FROM analytics_orders
UNION ALL SELECT 'items', COUNT(*) FROM analytics_items
UNION ALL SELECT 'products', COUNT(*) FROM analytics_products
UNION ALL SELECT 'payments', COUNT(*) FROM analytics_payments
UNION ALL SELECT 'returns', COUNT(*) FROM analytics_returns
UNION ALL SELECT 'refunds', COUNT(*) FROM analytics_refunds;

SELECT order_status, COUNT(*) AS orders,
 SUM(expected_item_cents) AS expected_cents,
 SUM(original_captured_cents) AS captured_cents,
 SUM(posted_refund_cents) AS posted_cents,
 SUM(net_captured_cents) AS net_cents
FROM analytics_orders GROUP BY order_status ORDER BY order_status;

SELECT product_code, SUM(quantity) AS units,
 SUM(CASE WHEN order_status='PAID' THEN quantity ELSE 0 END) AS paid_units,
 SUM(CASE WHEN order_status='PAID' THEN line_amount_cents ELSE 0 END) AS paid_cents,
 COUNT(DISTINCT order_id) AS orders_with_product
FROM analytics_items GROUP BY product_code ORDER BY product_code;

SELECT r.return_status, COUNT(*) AS events, SUM(r.event_quantity) AS nominal_units,
 SUM(r.received_units) AS received_units, SUM(r.reserved_units) AS reserved_units
FROM analytics_returns r GROUP BY r.return_status ORDER BY r.return_status;

SELECT refund_status, COUNT(*) AS events,
 SUM(posted_refund_cents) AS posted_cents,
 SUM(committed_refund_cents) AS committed_cents,
 SUM(CASE WHEN refund_status='REQUESTED' THEN recorded_amount_cents ELSE 0 END) AS pending_cents
FROM analytics_refunds GROUP BY refund_status ORDER BY refund_status;

SELECT i.product_code, SUM(r.received_units) AS received_units
FROM analytics_returns r
JOIN analytics_items i ON i.order_id=r.order_id AND i.item_no=r.item_no
GROUP BY i.product_code ORDER BY i.product_code;

SELECT CASE WHEN order_date<='2025-01-15' THEN '01-15' ELSE '16-30' END AS order_cohort,
 COUNT(*) AS orders, SUM(original_captured_cents) AS captured_cents,
 SUM(posted_refund_cents) AS posted_cents, SUM(net_captured_cents) AS net_cents
FROM analytics_orders
WHERE order_date BETWEEN '2025-01-01' AND '2025-01-30'
GROUP BY order_cohort ORDER BY order_cohort;

SELECT (SELECT SUM(original_captured_cents) FROM analytics_payments) AS captured_cents,
 (SELECT SUM(posted_refund_cents) FROM analytics_refunds) AS posted_cents,
 (SELECT SUM(original_captured_cents) FROM analytics_payments)
 - (SELECT SUM(posted_refund_cents) FROM analytics_refunds) AS net_cents;
