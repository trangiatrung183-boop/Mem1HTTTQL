INSERT OR IGNORE INTO customers (id, customer_code, full_name, phone, email, address, status)
VALUES (1, 'KH-SI-001', 'Nguyễn Minh Anh', '0901234567', 'minhanh@example.com', '125 Nguyễn Trãi, Quận 1, TP.HCM', 'ACTIVE');

INSERT OR IGNORE INTO products (id, product_code, product_name, description, status) VALUES
    (1, 'SP-AT01', 'Áo thun cotton', 'Áo thun cotton dành cho đơn hàng sỉ', 'ACTIVE'),
    (2, 'SP-SM01', 'Áo sơ mi nam', 'Áo sơ mi nam công sở', 'ACTIVE'),
    (3, 'SP-QJ01', 'Quần jean', 'Quần jean kiểu dáng cơ bản', 'ACTIVE'),
    (4, 'SP-AK01', 'Áo khoác', 'Áo khoác nhẹ unisex', 'ACTIVE'),
    (5, 'SP-VCS1', 'Váy công sở', 'Váy công sở nữ', 'ACTIVE');

INSERT OR IGNORE INTO product_variants (id, product_id, sku, size, color, unit_price, status) VALUES
    (1, 1, 'AT-COT-M-DEN', 'M', 'Đen', 95000, 'ACTIVE'),
    (2, 1, 'AT-COT-L-TRANG', 'L', 'Trắng', 95000, 'ACTIVE'),
    (3, 2, 'SM-NAM-M-XANH', 'M', 'Xanh nhạt', 185000, 'ACTIVE'),
    (4, 2, 'SM-NAM-L-TRANG', 'L', 'Trắng', 185000, 'ACTIVE'),
    (5, 3, 'QJ-30-XANH', '30', 'Xanh denim', 245000, 'ACTIVE'),
    (6, 3, 'QJ-32-DEN', '32', 'Đen', 255000, 'INACTIVE'),
    (7, 4, 'AK-M-BE', 'M', 'Be', 320000, 'ACTIVE'),
    (8, 4, 'AK-L-DEN', 'L', 'Đen', 320000, 'ACTIVE'),
    (9, 5, 'VCS-S-DEN', 'S', 'Đen', 275000, 'ACTIVE'),
    (10, 5, 'VCS-M-XANH', 'M', 'Xanh navy', 275000, 'ACTIVE');
