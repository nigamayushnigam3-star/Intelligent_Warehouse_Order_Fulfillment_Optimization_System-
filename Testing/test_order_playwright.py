"""Playwright browser tests for ORDER cases PW-11 through PW-14.

FastAPI and Angular must be running. The tests use an existing Admin account
for the full workflow; PW-11 through PW-13 also accept a Customer account.
"""

import os
import re

import pytest
from playwright.sync_api import Page, Playwright, expect, sync_playwright


FRONTEND_URL = os.getenv("TEST_FRONTEND_URL", "http://localhost:4200").rstrip("/")
API_URL = "http://localhost:8000"
ORDER_EMAIL = os.getenv("TEST_ORDER_EMAIL") or os.getenv("TEST_AUTH_EMAIL")
ORDER_PASSWORD = os.getenv("TEST_ORDER_PASSWORD") or os.getenv("TEST_AUTH_PASSWORD")
ORDER_ROLE = os.getenv("TEST_ORDER_ROLE") or os.getenv("TEST_AUTH_ROLE", "Admin")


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


def _login(page: Page, *, admin_required: bool = False) -> None:
    if not ORDER_EMAIL or not ORDER_PASSWORD:
        pytest.skip("Set TEST_ORDER_EMAIL and TEST_ORDER_PASSWORD for order tests.")

    if admin_required and ORDER_ROLE != "Admin":
        pytest.skip("PW-14 needs an Admin account to create and progress an order.")
    if not admin_required and ORDER_ROLE not in {"Admin", "Customer"}:
        pytest.skip("Order placement needs an Admin or Customer account.")

    page.goto(f"{FRONTEND_URL}/login")
    page.locator('input[name="email"]').fill(ORDER_EMAIL)
    page.locator('input[name="password"]').fill(ORDER_PASSWORD)
    with page.expect_response(
        lambda response: response.url.endswith("/auth/login")
        and response.request.method == "POST"
    ) as login_response:
        page.locator('button[type="submit"]').click()
    assert login_response.value.status == 200, (
        "Order test account login failed. Check TEST_ORDER_EMAIL/PASSWORD "
        "and that the account is active."
    )

    page.goto(f"{FRONTEND_URL}/dashboard/orders")
    expect(page.locator(".orders-page h1")).to_contain_text("Orders")
    expect(page.locator(".orders-page h1")).to_contain_text("Orders")


def _open_order_form_and_select_product(page: Page) -> tuple[int, int]:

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
        pytest.skip("No in-stock products are available for order tests.")

    product_select.select_option(product_values[0])
    stock_hint = page.locator(".item-row .stock-hint")
    expect(stock_hint).to_be_visible()
    match = re.search(r"Available:\s*(\d+)", stock_hint.inner_text())
    assert match, f"Could not read available stock from {stock_hint.inner_text()!r}"
    available = int(match.group(1))
    if available < 1:
        pytest.skip("The selected product has no available stock.")
    product_id = int(product_values[0])
    return product_id, available


def _submit_order(page: Page):
    submit = page.locator(".form-actions button.btn-primary")
    with page.expect_response(
        lambda response: response.url.endswith("/orders/")
        and response.request.method == "POST"
    ) as order_response:
        submit.click()
    return order_response.value


def _cancel_order(page: Page, order_id: int) -> None:
    token = page.evaluate("localStorage.getItem('token')")
    assert token, "Expected an authenticated browser session for cleanup."
    response = page.request.post(
        f"{API_URL}/orders/{order_id}/cancel",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status == 200, f"Could not clean up test order #{order_id}."


def test_pw11_create_valid_order(page: Page) -> None:
    """PW-11: a valid in-stock order is accepted and shown as pending."""
    _login(page)
    _open_order_form_and_select_product(page)

    response = _submit_order(page)
    assert response.status == 201
    order = response.json()
    order_id = order["order_id"]
    try:
        assert order["status"] == "pending"
        expect(page.locator(".success-box")).to_contain_text(f"Order #{order_id} placed!")
        expect(page.locator("tbody tr").filter(has_text=f"#{order_id}")).to_be_visible()
    finally:
        _cancel_order(page, order_id)


def test_pw12_reject_order_quantity_over_available_stock(page: Page) -> None:
    """PW-12: the order form rejects a quantity greater than available stock."""
    _login(page)
    _, available = _open_order_form_and_select_product(page)
    page.locator('input[name="qty_0"]').fill(str(available + 1))

    order_posts: list[str] = []
    page.on(
        "request",
        lambda request: order_posts.append(request.url)
        if request.url.endswith("/orders/") and request.method == "POST"
        else None,
    )
    page.locator(".form-actions button.btn-primary").click()

    expect(page.locator(".form-card .error-box")).to_contain_text(
        f"Only {available} units available"
    )
    assert order_posts == [], "Client should reject insufficient quantity before POSTing."


def test_pw13_double_click_does_not_create_duplicate_order(page: Page) -> None:
    """PW-13: rapid double-click sends only one create-order request."""
    _login(page)
    _open_order_form_and_select_product(page)
    order_posts: list[str] = []
    page.on(
        "request",
        lambda request: order_posts.append(request.url)
        if request.url.endswith("/orders/") and request.method == "POST"
        else None,
    )

    submit = page.locator(".form-actions button.btn-primary")
    with page.expect_response(
        lambda response: response.url.endswith("/orders/")
        and response.request.method == "POST"
    ) as order_response:
        submit.dblclick()
    assert order_response.value.status == 201
    order_id = order_response.value.json()["order_id"]
    try:
        expect(page.locator(".success-box")).to_contain_text(f"Order #{order_id} placed!")
        assert len(order_posts) == 1, f"Expected one POST, got {len(order_posts)}."
    finally:
        _cancel_order(page, order_id)


def test_pw14_order_status_progresses_through_valid_states(page: Page) -> None:
    """PW-14: an Admin can progress an order through each valid next status."""
    _login(page, admin_required=True)
    _open_order_form_and_select_product(page)
    response = _submit_order(page)
    assert response.status == 201
    order_id = response.json()["order_id"]
    assert response.json()["status"] == "pending"

    token = page.evaluate("localStorage.getItem('token')")
    assert token
    headers = {"Authorization": f"Bearer {token}"}

    for expected_status in ("confirmed", "processing", "shipped", "delivered"):
        status_response = page.request.patch(
            f"{API_URL}/orders/{order_id}/status",
            headers=headers,
            data={"status": expected_status},
        )
        assert status_response.status == 200, (
            f"Could not move order #{order_id} to {expected_status}: "
            f"{status_response.text()}"
        )
        assert status_response.json()["status"] == expected_status
