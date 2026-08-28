SELECT unit_price, quantity, line_total
FROM order_items
ORDER BY id DESC
LIMIT 1;
