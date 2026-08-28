import sqlite3
import tempfile
import unittest
from pathlib import Path

import database
from app import app
from database import load_sql
from init_db import initialize_database


class OrderDemoTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        database.DATABASE_PATH = Path(cls.temp_dir.name) / "test_wholesale.db"
        initialize_database()
        app.config.update(TESTING=True)
        cls.client = app.test_client()

    @classmethod
    def tearDownClass(cls):
        cls.temp_dir.cleanup()

    def valid_receiver(self):
        return {"receiver_name":"Trần Thị B","receiver_phone":"0912345678","shipping_address":"12 Lê Lợi, TP.HCM","note":"Giao giờ hành chính"}

    def post_order(self, selected, quantities, extra=None):
        data = self.valid_receiver()
        data["selected_variants"] = selected
        for variant_id, quantity in quantities.items():
            data[f"quantity_{variant_id}"] = quantity
        if extra:
            data.update(extra)
        return self.client.post("/dat-hang", data=data)

    def test_page_opens_with_database_products(self):
        response = self.client.get("/dat-hang")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Áo thun cotton".encode(), response.data)
        self.assertNotIn(b"QJ-32-DEN", response.data)

    def test_create_one_item_and_server_price(self):
        response = self.post_order(["1"], {"1":"10"}, {"unit_price":"1", "subtotal":"1"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("Tạo đơn đặt sỉ thành công".encode(), response.data)
        with sqlite3.connect(database.DATABASE_PATH) as connection:
            order = connection.execute(load_sql("test_select_latest_order.sql")).fetchone()
            item = connection.execute(load_sql("test_select_latest_item.sql")).fetchone()
        self.assertEqual(order[1:], (10, 950000, "PENDING_APPROVAL"))
        self.assertEqual(item, (95000, 10, 950000))

    def test_create_multiple_items(self):
        response = self.post_order(["2", "3"], {"2":"4", "3":"6"})
        self.assertEqual(response.status_code, 200)
        with sqlite3.connect(database.DATABASE_PATH) as connection:
            order_id, total_quantity, subtotal, _ = connection.execute(load_sql("test_select_latest_order.sql")).fetchone()
            count = connection.execute(load_sql("test_count_order_items.sql"), (order_id,)).fetchone()[0]
        self.assertEqual((total_quantity, subtotal, count), (10, 1490000, 2))

    def test_reject_no_items(self):
        response = self.post_order([], {})
        self.assertEqual(response.status_code, 400)
        self.assertIn("chọn ít nhất một mặt hàng".encode(), response.data)

    def test_reject_blank_non_integer_zero_and_negative_quantity(self):
        cases = [("", "nhập số lượng"), ("abc", "số nguyên"), ("0", "lớn hơn 0"), ("-2", "lớn hơn 0")]
        for quantity, message in cases:
            with self.subTest(quantity=quantity):
                response = self.post_order(["1"], {"1":quantity})
                self.assertEqual(response.status_code, 400)
                self.assertIn(message.encode(), response.data)

    def test_reject_below_wholesale_minimum(self):
        response = self.post_order(["1"], {"1":"9"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("phải từ 10 sản phẩm".encode(), response.data)

    def test_reject_missing_and_inactive_variant(self):
        missing = self.post_order(["999"], {"999":"10"})
        inactive = self.post_order(["6"], {"6":"10"})
        self.assertEqual(missing.status_code, 400)
        self.assertIn("không tồn tại".encode(), missing.data)
        self.assertEqual(inactive.status_code, 400)
        self.assertIn("ngừng kinh doanh".encode(), inactive.data)

    def test_required_receiver_fields(self):
        for field, message in [("receiver_name","tên người nhận"), ("receiver_phone","số điện thoại"), ("shipping_address","địa chỉ giao hàng")]:
            with self.subTest(field=field):
                response = self.post_order(["1"], {"1":"10"}, {field:""})
                self.assertEqual(response.status_code, 400)
                self.assertIn(message.encode(), response.data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
