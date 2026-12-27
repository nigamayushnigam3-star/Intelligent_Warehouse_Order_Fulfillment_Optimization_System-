"""Playwright tests for realtime and payment recovery cases PW-19 to PW-21."""

import os
import re

import pytest
from playwright.sync_api import Page, Playwright, expect, sync_playwright


FRONTEND_URL = os.getenv("TEST_FRONTEND_URL", "http://localhost:4200").rstrip("/")
API_URL = "http://localhost:8000"
ADMIN_EMAIL = (
    os.getenv("TEST_REALTIME_EMAIL")
    or os.getenv("TEST_ORDER_EMAIL")
    or os.getenv("TEST_AUTH_EMAIL")
)
ADMIN_PASSWORD = (
    os.getenv("TEST_REALTIME_PASSWORD")
    or os.getenv("TEST_ORDER_PASSWORD")
    or os.getenv("TEST_AUTH_PASSWORD")
)
ADMIN_ROLE = (
    os.getenv("TEST_REALTIME_ROLE")
    or os.getenv("TEST_ORDER_ROLE")
    or os.getenv("TEST_AUTH_ROLE", "Admin")
)


@pytest.fixture
def playwright_runtime():
    with sync_playwright() as runtime:
        yield runtime


@pytest.fixture
def page(playwright_runtime: Playwright):
    browser = playwright_runtime.chromium.launch(headless=True)
    context = browser.new_context()
    test_page = context.new_page()
    try:
        yield test_page
    finally:
        context.close()
        browser.close()


def _login_and_open_orders(page: Page) -> str:
    if not ADMIN_EMAIL or not ADMIN_PASSWORD:
        pytest.skip("Set an Admin account with TEST_REALTIME_EMAIL/PASSWORD.")
    if ADMIN_ROLE != "Admin":
        pytest.skip("Realtime/recovery tests need an Admin account.")

    page.goto(f"{FRONTEND_URL}/login")
    page.locator('input[name="email"]').fill(ADMIN_EMAIL)
    page.locator('input[name="password"]').fill(ADMIN_PASSWORD)
    with page.expect_response(
        lambda response: response.url.endswith("/auth/login")
        and response.request.method == "POST"
    ) as login_response:
        page.locator('button[type="submit"]').click()
    assert login_response.value.status == 200, (
        "Admin login failed; check the test account environment variables."
    )

    page.goto(f"{FRONTEND_URL}/dashboard/orders")
    expect(page.locator(".orders-page h1")).to_contain_text("Orders")
    token = page.evaluate("localStorage.getItem('token')")
    assert token
    return token


def _create_pending_order(page: Page) -> tuple[dict, int]:
    page.get_by_role("button", name=re.compile("Place New Order")).click()
    product_select = page.locator('select[name="product_0"]')
    expect(product_select).to_be_visible()
    product_values = [
        value
        for value in product_select.locator("option").evaluate_all(
            "options => options.map(option => option.value)"
        )
        if value
    ]
    if not product_values:
        pytest.skip("No in-stock products are available for this test.")

    product_id = int(product_values[0])
    product_select.select_option(str(product_id))
    expect(page.locator(".item-row .stock-hint")).to_be_visible()

    with page.expect_response(
        lambda response: response.url.endswith("/orders/")
        and response.request.method == "POST"
    ) as order_response:
        page.locator(".form-actions button.btn-primary").click()

    assert order_response.value.status == 201, order_response.value.text()
    order = order_response.value.json()
    assert order["status"] == "pending"
    return order, product_id


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _cancel_order(page: Page, token: str, order_id: int) -> None:
    response = page.request.post(
        f"{API_URL}/orders/{order_id}/cancel",
        headers=_auth_headers(token),
    )
    assert response.status == 200, f"Could not clean up order #{order_id}."


def _get_inventory_row(
    page: Page, token: str, product_id: int, warehouse_id: int
) -> dict:
    response = page.request.get(
        f"{API_URL}/inventory/",
        headers=_auth_headers(token),
    )
    assert response.status == 200, response.text()
    row = next(
        (
            item
            for item in response.json()
            if item["product_id"] == product_id
            and item["warehouse_id"] == warehouse_id
        ),
        None,
    )
    assert row is not None, (
        f"Inventory row for product {product_id} at warehouse {warehouse_id} not found."
    )
    return row


def test_pw19_dashboard_updates_after_order_status_change(page: Page) -> None:
    """PW-19: WebSocket status event updates the visible order row."""
    token = _login_and_open_orders(page)
    order, _ = _create_pending_order(page)
    order_id = order["order_id"]
    row = page.locator(".list-card tbody tr").filter(has_text=f"#{order_id}")
    try:
        expect(row.locator(".status-badge")).to_have_text("pending")
        expect(page.locator(".ws-status")).to_contain_text("Live", timeout=15000)

        response = page.request.patch(
            f"{API_URL}/orders/{order_id}/status",
            headers=_auth_headers(token),
            data={"status": "confirmed"},
        )
        assert response.status == 200, response.text()
        expect(row.locator(".status-badge")).to_have_text("confirmed", timeout=10000)
        expect(page.locator(".ws-notification")).to_contain_text(
            f"Order #{order_id}", timeout=10000
        )
        expect(page.locator(".ws-notification")).to_contain_text("confirmed")
    finally:
        _cancel_order(page, token, order_id)


def test_pw20_websocket_reconnect_does_not_duplicate_order_rows(page: Page) -> None:
    """PW-20: reconnecting the WebSocket leaves exactly one row per order."""
    websocket_urls: list[str] = []
    page.on("websocket", lambda websocket: websocket_urls.append(websocket.url))
    token = _login_and_open_orders(page)
    order, _ = _create_pending_order(page)
    order_id = order["order_id"]
    target_row = page.locator(".list-card tbody tr").filter(has_text=f"#{order_id}")
    try:
        expect(target_row).to_be_visible()
        expect(page.locator(".ws-status")).to_contain_text("Live", timeout=15000)
        row_count_before = page.locator(".list-card tbody tr").count()

        cdp = page.context.new_cdp_session(page)
        cdp.send("Network.enable")
        with page.expect_event("websocket", timeout=20000):
            cdp.send("Network.closeAllConnections")

        expect(page.locator(".ws-status")).to_contain_text("Live", timeout=15000)
        assert len(websocket_urls) >= 2, "WebSocket did not reconnect."
        assert page.locator(".list-card tbody tr").count() == row_count_before
        assert page.locator(".list-card tbody tr").filter(
            has_text=f"#{order_id}"
        ).count() == 1
    finally:
        _cancel_order(page, token, order_id)


def test_pw21_failed_payment_releases_active_reservation(page: Page) -> None:
    """PW-21: failed payment cancels the order and restores reserved inventory."""
    token = _login_and_open_orders(page)
    order, product_id = _create_pending_order(page)
    order_id = order["order_id"]
    warehouse_id = order["warehouse_id"]
    assert warehouse_id is not None

    before = _get_inventory_row(page, token, product_id, warehouse_id)
    reserve_response = page.request.post(
        f"{API_URL}/reservations/reserve",
        headers=_auth_headers(token),
        data={"order_id": order_id, "warehouse_id": warehouse_id},
    )
    assert reserve_response.status == 201, reserve_response.text()

    after_reserve = _get_inventory_row(page, token, product_id, warehouse_id)
    assert after_reserve["available_quantity"] == before["available_quantity"] - 1
    assert after_reserve["reserved_quantity"] == before["reserved_quantity"] + 1

    payment_response = page.request.post(
        f"{API_URL}/payments/simulate",
        headers=_auth_headers(token),
        data={"order_id": order_id, "result": "failure"},
    )
    assert payment_response.status == 200, payment_response.text()
    assert payment_response.json()["order_status"] == "cancelled"

    reservation_response = page.request.get(
        f"{API_URL}/reservations/{order_id}",
        headers=_auth_headers(token),
    )
    assert reservation_response.status == 200, reservation_response.text()
    reservation_state = reservation_response.json()
    assert reservation_state["status"] == "released"
    assert all(item["status"] == "released" for item in reservation_state["items"])

    after_failure = _get_inventory_row(page, token, product_id, warehouse_id)
    assert after_failure["available_quantity"] == before["available_quantity"]
    assert after_failure["reserved_quantity"] == before["reserved_quantity"]
