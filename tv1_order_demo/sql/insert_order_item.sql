INSERT INTO order_items (
    order_id, product_id, variant_id, product_name, sku,
    size, color, unit_price, quantity, line_total
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
