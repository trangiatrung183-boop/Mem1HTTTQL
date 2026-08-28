INSERT INTO orders (
    order_code, customer_id, receiver_name, receiver_phone,
    shipping_address, note, total_quantity, subtotal, status
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
