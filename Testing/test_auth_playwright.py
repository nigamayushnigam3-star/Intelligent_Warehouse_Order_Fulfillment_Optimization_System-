"""Browser-level Playwright tests for the AUTH cases PW-01 through PW-04.

The Angular app and FastAPI backend must already be running. PW-01 and PW-03
need a valid test account supplied through environment variables.
"""

import os
from urllib.parse import urlparse

import pytest
from playwright.sync_api import Page, Playwright, expect, sync_playwright


FRONTEND_URL = os.getenv("TEST_FRONTEND_URL", "http://localhost:4200").rstrip("/")
AUTH_EMAIL = os.getenv("TEST_AUTH_EMAIL")
AUTH_PASSWORD = os.getenv("TEST_AUTH_PASSWORD")
AUTH_ROLE = os.getenv("TEST_AUTH_ROLE", "Admin")

ROLE_DASHBOARDS = {
    "Admin": "/dashboard/admin-home",
    "Warehouse Manager": "/dashboard/warehouse-home",
    "Inventory Staff": "/dashboard/inventory-home",
    "Order Fulfillment Staff": "/dashboard/fulfillment-home",
    "Customer": "/dashboard/customer-home",
}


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


def _login_with_valid_account(test_page: Page) -> None:
    if not AUTH_EMAIL or not AUTH_PASSWORD:
        pytest.skip("Set TEST_AUTH_EMAIL and TEST_AUTH_PASSWORD for valid-login cases.")

    test_page.goto(f"{FRONTEND_URL}/login")
    test_page.locator('input[name="email"]').fill(AUTH_EMAIL)
    test_page.locator('input[name="password"]').fill(AUTH_PASSWORD)
    with test_page.expect_response(
        lambda response: response.url.endswith("/auth/login")
    ) as login_response:
        test_page.locator('button[type="submit"]').click()
    assert login_response.value.status == 200


def test_pw01_valid_login_redirects_by_role(page: Page) -> None:
    """PW-01: valid credentials store a session and open the role dashboard."""
    expected_route = ROLE_DASHBOARDS.get(AUTH_ROLE)
    if not expected_route:
        pytest.fail(f"Unsupported TEST_AUTH_ROLE: {AUTH_ROLE!r}")

    _login_with_valid_account(page)

    expect(page).to_have_url(f"{FRONTEND_URL}{expected_route}")
    expect(page.locator(".logout-btn")).to_be_visible()
    assert page.evaluate("localStorage.getItem('token')")
    user = page.evaluate("JSON.parse(localStorage.getItem('user') || 'null')")
    assert user is not None
    assert AUTH_ROLE in user["roles"]


def test_pw02_invalid_credentials_show_generic_error(page: Page) -> None:
    """PW-02: invalid credentials are rejected without exposing account lookup."""
    page.goto(f"{FRONTEND_URL}/login")
    page.locator('input[name="email"]').fill("pw-invalid-user@example.com")
    page.locator('input[name="password"]').fill("definitely-not-a-valid-password")

    with page.expect_response(
        lambda response: response.url.endswith("/auth/login")
    ) as login_response:
        page.locator('button[type="submit"]').click()

    assert login_response.value.status == 401
    expect(page).to_have_url(f"{FRONTEND_URL}/login")
    expect(page.locator(".error-box")).to_contain_text("Invalid email or password.")
    assert page.evaluate("localStorage.getItem('token')") is None
    assert page.evaluate("localStorage.getItem('user')") is None


def test_pw03_logout_clears_session_and_blocks_dashboard(page: Page) -> None:
    """PW-03: logout clears browser session and protected navigation is denied."""
    _login_with_valid_account(page)
    expect(page.locator(".logout-btn")).to_be_visible()

    page.locator(".logout-btn").click()
    expect(page).to_have_url(f"{FRONTEND_URL}/login")
    assert page.evaluate("localStorage.getItem('token')") is None
    assert page.evaluate("localStorage.getItem('user')") is None

    page.goto(f"{FRONTEND_URL}/dashboard/orders")
    expect(page).to_have_url(f"{FRONTEND_URL}/login")


def test_pw04_unauthenticated_user_is_redirected_from_dashboard(page: Page) -> None:
    """PW-04: an unauthenticated browser cannot open a protected route."""
    page.goto(f"{FRONTEND_URL}/dashboard/orders")

    expect(page).to_have_url(f"{FRONTEND_URL}/login")
    expect(page.get_by_role("heading", name="Sign In")).to_be_visible()
    assert page.evaluate("localStorage.getItem('token')") is None


@pytest.fixture(autouse=True)
def check_frontend_url() -> None:
    parsed = urlparse(FRONTEND_URL)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        pytest.fail("TEST_FRONTEND_URL must be an absolute http(s) URL.")
