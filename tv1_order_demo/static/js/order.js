(() => {
    const rows = [...document.querySelectorAll(".product-row")];
    const countOutput = document.querySelector("#selected-count");
    const quantityOutput = document.querySelector("#total-quantity");
    const subtotalOutput = document.querySelector("#subtotal");
    if (!rows.length || !countOutput) return;

    const moneyFormatter = new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" });

    function updateSummary() {
        let selectedCount = 0;
        let totalQuantity = 0;
        let subtotal = 0;
        rows.forEach((row) => {
            const checkbox = row.querySelector(".item-check");
            const quantityInput = row.querySelector(".quantity-input");
            const selected = checkbox.checked;
            row.classList.toggle("selected", selected);
            quantityInput.required = selected;
            if (!selected) return;
            selectedCount += 1;
            const quantity = Number.parseInt(quantityInput.value, 10);
            if (Number.isInteger(quantity) && quantity > 0) {
                const unitPrice = Number(row.querySelector("[data-unit-price]").dataset.unitPrice);
                totalQuantity += quantity;
                subtotal += unitPrice * quantity;
            }
        });
        countOutput.textContent = selectedCount;
        quantityOutput.textContent = totalQuantity;
        subtotalOutput.textContent = moneyFormatter.format(subtotal);
    }

    rows.forEach((row) => {
        row.querySelector(".item-check").addEventListener("change", updateSummary);
        row.querySelector(".quantity-input").addEventListener("input", updateSummary);
    });
    updateSummary();
})();
