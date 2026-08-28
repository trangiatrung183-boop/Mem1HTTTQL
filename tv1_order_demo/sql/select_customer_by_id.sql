SELECT id, customer_code, full_name, phone, email, address, status, created_at
FROM customers
WHERE id = ?;
