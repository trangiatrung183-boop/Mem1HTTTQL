from datetime import datetime
import secrets
import sqlite3

from database import get_connection, load_sql


MIN_WHOLESALE_QUANTITY = 10
ORDER_STATUS = "PENDING_APPROVAL"
ORDER_STATUS_LABEL = "Chờ duyệt"


class OrderValidationError(Exception):
    """Lỗi dữ liệu/nghiệp vụ có thể hiển thị an toàn cho người dùng."""


class OrderPersistenceError(Exception):
    """Lỗi hạ tầng khi đọc hoặc lưu dữ liệu."""


def _row_to_dict(row):
    return dict(row) if row is not None else None


def get_customer(customer_id: int) -> dict | None:
    connection = None
    try:
        connection = get_connection()
        row = connection.execute(
            load_sql("select_customer_by_id.sql"), (customer_id,)
        ).fetchone()
        return _row_to_dict(row)
    except (sqlite3.Error, OSError) as exc:
        raise OrderPersistenceError("Không thể tải thông tin khách sỉ.") from exc
    finally:
        if connection is not None:
            connection.close()


def get_active_variants() -> list[dict]:
    connection = None
    try:
        connection = get_connection()
        rows = connection.execute(load_sql("select_active_variants.sql")).fetchall()
        return [dict(row) for row in rows]
    except (sqlite3.Error, OSError) as exc:
        raise OrderPersistenceError("Không thể tải danh sách mặt hàng.") from exc
    finally:
        if connection is not None:
            connection.close()


def _validate_receiver(receiver: dict) -> dict:
    cleaned = {
        "receiver_name": receiver.get("receiver_name", "").strip(),
        "receiver_phone": receiver.get("receiver_phone", "").strip(),
        "shipping_address": receiver.get("shipping_address", "").strip(),
        "note": receiver.get("note", "").strip(),
    }
    if not cleaned["receiver_name"]:
        raise OrderValidationError("Vui lòng nhập tên người nhận.")
    if not cleaned["receiver_phone"]:
        raise OrderValidationError("Vui lòng nhập số điện thoại người nhận.")
    if not cleaned["shipping_address"]:
        raise OrderValidationError("Vui lòng nhập địa chỉ giao hàng.")
    return cleaned


def _parse_requested_items(raw_items: list[dict]) -> list[dict]:
    if not raw_items:
        raise OrderValidationError("Vui lòng chọn ít nhất một mặt hàng.")

    parsed_items = []
    seen_variant_ids = set()
    for raw_item in raw_items:
        try:
            variant_id = int(raw_item.get("variant_id", ""))
        except (TypeError, ValueError) as exc:
            raise OrderValidationError("ID biến thể không hợp lệ.") from exc

        if variant_id in seen_variant_ids:
            raise OrderValidationError("Danh sách mặt hàng có biến thể bị trùng.")
        seen_variant_ids.add(variant_id)

        quantity_text = str(raw_item.get("quantity", "")).strip()
        if not quantity_text:
            raise OrderValidationError("Vui lòng nhập số lượng cho mọi mặt hàng đã chọn.")
        try:
            quantity = int(quantity_text)
        except ValueError as exc:
            raise OrderValidationError("Số lượng phải là số nguyên.") from exc
        if quantity <= 0:
            raise OrderValidationError("Số lượng phải lớn hơn 0.")
        parsed_items.append({"variant_id": variant_id, "quantity": quantity})
    return parsed_items


def _generate_order_code() -> str:
    date_part = datetime.now().strftime("%Y%m%d")
    random_part = secrets.token_hex(3).upper()
    return f"WS-{date_part}-{random_part}"


def create_order(customer_id: int, raw_items: list[dict], receiver: dict) -> dict:
    receiver_data = _validate_receiver(receiver)
    requested_items = _parse_requested_items(raw_items)
    connection = None

    try:
        connection = get_connection()
        customer_row = connection.execute(
            load_sql("select_customer_by_id.sql"), (customer_id,)
        ).fetchone()
        if customer_row is None or customer_row["status"] != "ACTIVE":
            raise OrderValidationError("Khách sỉ không tồn tại hoặc đã ngừng hoạt động.")

        verified_items = []
        for requested in requested_items:
            variant = connection.execute(
                load_sql("select_variant_by_id.sql"),
                (requested["variant_id"],),
            ).fetchone()
            if variant is None:
                raise OrderValidationError(
                    f"Biến thể có ID {requested['variant_id']} không tồn tại."
                )
            if variant["product_status"] != "ACTIVE" or variant["variant_status"] != "ACTIVE":
                raise OrderValidationError(
                    f"Mặt hàng {variant['sku']} đã ngừng kinh doanh."
                )

            item = dict(variant)
            item["quantity"] = requested["quantity"]
            item["unit_price"] = int(item["unit_price"])
            item["line_total"] = item["unit_price"] * item["quantity"]
            verified_items.append(item)

        total_quantity = sum(item["quantity"] for item in verified_items)
        if total_quantity < MIN_WHOLESALE_QUANTITY:
            raise OrderValidationError(
                f"Tổng số lượng của đơn sỉ phải từ {MIN_WHOLESALE_QUANTITY} sản phẩm."
            )
        subtotal = sum(item["line_total"] for item in verified_items)

        # orders và toàn bộ order_items được ghi trong cùng một transaction.
        connection.execute(load_sql("begin_transaction.sql"))
        order_code = _generate_order_code()
        order_cursor = connection.execute(
            load_sql("insert_order.sql"),
            (
                order_code,
                customer_id,
                receiver_data["receiver_name"],
                receiver_data["receiver_phone"],
                receiver_data["shipping_address"],
                receiver_data["note"] or None,
                total_quantity,
                subtotal,
                ORDER_STATUS,
            ),
        )
        order_id = order_cursor.lastrowid

        item_sql = load_sql("insert_order_item.sql")
        for item in verified_items:
            connection.execute(
                item_sql,
                (
                    order_id,
                    item["product_id"],
                    item["variant_id"],
                    item["product_name"],
                    item["sku"],
                    item["size"],
                    item["color"],
                    item["unit_price"],
                    item["quantity"],
                    item["line_total"],
                ),
            )
        connection.commit()

        return {
            "order_id": order_id,
            "order_code": order_code,
            "customer": dict(customer_row),
            "items": verified_items,
            "total_quantity": total_quantity,
            "subtotal": subtotal,
            "status": ORDER_STATUS,
            "status_label": ORDER_STATUS_LABEL,
        }
    except OrderValidationError:
        if connection is not None and connection.in_transaction:
            connection.rollback()
        raise
    except sqlite3.IntegrityError as exc:
        if connection is not None and connection.in_transaction:
            connection.rollback()
        raise OrderPersistenceError("Không thể lưu đơn hàng do dữ liệu không hợp lệ.") from exc
    except (sqlite3.Error, OSError) as exc:
        if connection is not None and connection.in_transaction:
            connection.rollback()
        raise OrderPersistenceError("Có lỗi khi lưu đơn hàng. Vui lòng thử lại.") from exc
    finally:
        if connection is not None:
            connection.close()
