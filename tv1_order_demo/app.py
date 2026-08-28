from flask import Flask, redirect, render_template, request, url_for

from services.order_service import (
    MIN_WHOLESALE_QUANTITY,
    ORDER_STATUS_LABEL,
    OrderPersistenceError,
    OrderValidationError,
    create_order,
    get_active_variants,
    get_customer,
)


app = Flask(__name__)
DEMO_CUSTOMER_ID = 1


@app.template_filter("vnd")
def format_vnd(value) -> str:
    return f"{int(value):,}".replace(",", ".") + " ₫"


def render_order_form(error=None, status_code=200, form_data=None, selected=None):
    try:
        customer = get_customer(DEMO_CUSTOMER_ID)
        variants = get_active_variants()
    except OrderPersistenceError:
        return render_template("order_form.html", customer=None, variants=[], error="Không thể kết nối cơ sở dữ liệu. Vui lòng thử lại sau.", min_quantity=MIN_WHOLESALE_QUANTITY, status_label=ORDER_STATUS_LABEL, form_data=form_data or {}, selected=selected or {}), 500

    if customer is None or customer["status"] != "ACTIVE":
        return render_template("order_form.html", customer=None, variants=[], error="Khách sỉ mẫu không tồn tại hoặc đã ngừng hoạt động.", min_quantity=MIN_WHOLESALE_QUANTITY, status_label=ORDER_STATUS_LABEL, form_data=form_data or {}, selected=selected or {}), 400

    return render_template(
        "order_form.html",
        customer=customer,
        variants=variants,
        error=error,
        min_quantity=MIN_WHOLESALE_QUANTITY,
        status_label=ORDER_STATUS_LABEL,
        form_data=form_data or {},
        selected=selected or {},
    ), status_code


@app.get("/")
def index():
    return redirect(url_for("order_form"))


@app.get("/dat-hang")
def order_form():
    return render_order_form()


@app.post("/dat-hang")
def submit_order():
    selected_ids = request.form.getlist("selected_variants")
    raw_items = [
        {"variant_id": variant_id, "quantity": request.form.get(f"quantity_{variant_id}", "")}
        for variant_id in selected_ids
    ]
    receiver = {
        "receiver_name": request.form.get("receiver_name", ""),
        "receiver_phone": request.form.get("receiver_phone", ""),
        "shipping_address": request.form.get("shipping_address", ""),
        "note": request.form.get("note", ""),
    }
    selected = {item["variant_id"]: item["quantity"] for item in raw_items}

    try:
        order = create_order(DEMO_CUSTOMER_ID, raw_items, receiver)
    except OrderValidationError as exc:
        return render_order_form(str(exc), 400, receiver, selected)
    except OrderPersistenceError:
        app.logger.exception("Không thể lưu đơn đặt sỉ")
        return render_order_form("Có lỗi khi lưu đơn hàng. Vui lòng thử lại.", 500, receiver, selected)

    return render_template("order_success.html", order=order)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
