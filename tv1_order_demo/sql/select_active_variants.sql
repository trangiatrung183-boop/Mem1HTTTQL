SELECT
    pv.id AS variant_id,
    p.id AS product_id,
    p.product_code,
    p.product_name,
    pv.sku,
    pv.size,
    pv.color,
    pv.unit_price
FROM product_variants AS pv
JOIN products AS p ON p.id = pv.product_id
WHERE p.status = 'ACTIVE' AND pv.status = 'ACTIVE'
ORDER BY p.product_name, pv.size, pv.color;
