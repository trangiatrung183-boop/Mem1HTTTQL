SELECT
    pv.id AS variant_id,
    p.id AS product_id,
    p.product_name,
    p.status AS product_status,
    pv.sku,
    pv.size,
    pv.color,
    pv.unit_price,
    pv.status AS variant_status
FROM product_variants AS pv
JOIN products AS p ON p.id = pv.product_id
WHERE pv.id = ?;
